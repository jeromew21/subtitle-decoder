import argostranslate.translate

def translate_argo(text):
    return argostranslate.translate.translate(text, "zh", "en")

import ollama
import re

CJK = re.compile(r'[\u4e00-\u9fff]')

PROMPT = """Translate the Chinese text into English.
Rules:
- Output English only. Do not include any Chinese characters in the output.
- Translate every word; if unsure, give your best guess rather than leaving it untranslated.
- Output only the translation, no explanations.

Chinese: {text}
English:"""

def translate_local_llm(text, retries=2):
    for _ in range(retries + 1):
        r = ollama.chat(model="qwen2.5:3b",
                        messages=[{"role": "user", "content": PROMPT.format(text=text)}],
                        options={"temperature": 0.3, "num_ctx": 512})
        out = r["message"]["content"].strip()
        if not CJK.search(out):
            return out
    return out          # give up, return last attempt


import ctranslate2, transformers

# TODO: this slows down startup; only do once when called?
_tok = transformers.AutoTokenizer.from_pretrained(
    "facebook/nllb-200-distilled-1.3B", src_lang="zho_Hans")
_tr = ctranslate2.Translator("nllb-1.3b-ct2", device="cpu",
                             inter_threads=1, intra_threads=4)

def translate_nllb(text):
    src = _tok.convert_ids_to_tokens(_tok.encode(text))
    out = _tr.translate_batch([src], target_prefix=[["eng_Latn"]],
                              beam_size=4)
    ids = _tok.convert_tokens_to_ids(out[0].hypotheses[0][1:])
    return _tok.decode(ids, skip_special_tokens=True)

# translate = translate_argo
# translate = translate_local_llm
translate = translate_nllb
