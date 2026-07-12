import re
import sys
import mss, cv2, numpy as np
from pynput import keyboard
from PySide6.QtWidgets import QApplication, QLabel
from PySide6.QtCore import Qt, QTimer, Signal, QObject

from ocr import extract_text
from pinyin import pinyin
from translate import translate

CJK = re.compile(r'[\u4e00-\u9fff]')


class Bridge(QObject):
    hotkey = Signal()      # emitted from pynput thread, handled on Qt main thread
    quit = Signal()


class Popup(QLabel):
    def __init__(self, text):
        # super().__init__(f"{text}\n\n{pinyin(text)}\n\n{translate(text)}")
        super().__init__(f"{text}\n\n{pinyin(text)}")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                            | Qt.Tool)
        # self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet("""
            QLabel {
                color: white; background-color: rgba(34,34,34,235);
                font-size: 32px; padding: 14px 18px;
                border-radius: 10px;
            }""")
        self.setWordWrap(True)
        self.setMaximumWidth(1200)


        self.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.setCursor(Qt.IBeamCursor)

        self.adjustSize()
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - self.width()) // 2, 120)

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(e)   # pass through so ⌘C etc. still work


def grab_fullscreen():
    with mss.mss() as sct:
        shot = sct.grab(sct.monitors[1])          # primary monitor
        return cv2.cvtColor(np.array(shot), cv2.COLOR_BGRA2BGR)


popups = []   # hold references or Qt popups get garbage-collected mid-display

def on_trigger():             # runs on the Qt main thread via the signal
    img = grab_fullscreen()
    ocr = [i for i in extract_text(img) if CJK.search(i)]
    if not ocr:
        return
    print(ocr)
    p = Popup("\n".join(ocr))
    p.show()
    p.raise_()
    p.activateWindow()        # so <Escape> gets focus
    popups.clear()
    popups.append(p)
    p.destroyed.connect(lambda: popups.remove(p) if p in popups else None)

def shutdown(*_):
    listener.stop()
    app.quit()

# signal.signal(signal.SIGINT, shutdown)          # instead of SIG_DFL
# signal.signal(signal.SIGTERM, shutdown)

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)   # popup closing must not quit the app

bridge = Bridge()
bridge.hotkey.connect(on_trigger)
bridge.quit.connect(shutdown)

listener = keyboard.GlobalHotKeys({
    "<cmd>+<ctrl>+k": bridge.hotkey.emit,
    "<cmd>+<ctrl>+j": bridge.quit.emit,       # add quit = Signal() to Bridge
})
listener.start()

sys.exit(app.exec())
