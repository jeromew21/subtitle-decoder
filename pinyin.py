import re
import jieba
from pypinyin import lazy_pinyin, Style

# punctuation that attaches to the preceding word (no space before)
_CLOSING = "，。！？；：、）】》」』…—,.!?;:)]}\"'"
# punctuation that attaches to the following word (no space after)
_OPENING = "（【《「『([{"

def pinyin(text):
    """text -> segment -> pinyin, with punctuation attached sanely"""
    out = []
    for word in jieba.lcut(text):
        syllables = lazy_pinyin(word, style=Style.TONE)
        token = "".join(syllables)

        if not out:
            out.append(token)
        elif word and word[0] in _CLOSING:
            out[-1] += token              # glue to previous word
        elif out[-1] and out[-1][-1] in _OPENING:
            out[-1] += token              # glue to opening bracket/quote
        else:
            out.append(token)
    return " ".join(out)
