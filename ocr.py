# We would like paddleocr, but installing that made me want to kill myself, so here we are.

from rapidocr_onnxruntime import RapidOCR
import cv2


# Initialize the engine
engine = RapidOCR()

# Run inference on your image file

def extract_text(img):
    img = cv2.copyMakeBorder(img, 40, 40, 40, 40,
                            cv2.BORDER_CONSTANT, value=(255, 255, 255))

    text = []

    result, elapse = engine(img)

    # Print the extracted text results
    # print(result)
    if result:
        for line in result:
            # print(f"Text: {line[1]} | Confidence: {line[2]}")
            text.append(line[1])
    
    return text
