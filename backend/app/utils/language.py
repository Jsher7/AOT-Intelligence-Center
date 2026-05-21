"""Lightweight language detection for English / Hindi / Bengali.

Script-based: faster and more reliable than langdetect on short queries.
Unicode ranges:
  Bengali (Bangla):    U+0980 .. U+09FF
  Devanagari (Hindi):  U+0900 .. U+097F
Anything else falls back to English.
"""
from typing import Literal

Lang = Literal["en", "hi", "bn"]


def detect_language(text: str) -> Lang:
    if not text:
        return "en"
    bn = hi = 0
    for ch in text:
        cp = ord(ch)
        if 0x0980 <= cp <= 0x09FF:
            bn += 1
        elif 0x0900 <= cp <= 0x097F:
            hi += 1
    if bn > hi and bn > 0:
        return "bn"
    if hi > 0:
        return "hi"
    return "en"


def language_label(lang: Lang) -> str:
    return {"en": "English", "hi": "Hindi", "bn": "Bengali"}.get(lang, "English")
