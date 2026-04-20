from __future__ import annotations

import re
import unicodedata


def normalize_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\n", " ").replace("\t", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text.lower()


def detect_script_mix(text: str) -> str:
    has_devanagari = any("\u0900" <= char <= "\u097f" for char in text)
    has_latin = any("a" <= char.lower() <= "z" for char in text)
    if has_devanagari and has_latin:
        return "hinglish"
    if has_devanagari:
        return "hindi"
    return "english"


def tokenize_for_classic_model(text: str) -> list[str]:
    clean = normalize_text(text)
    return re.findall(r"[\w']+", clean)
