from __future__ import annotations

from training.preprocess import normalize_text


HINGLISH_SUBSTITUTIONS = {
    "urgent": ["jaldi", "turant", "abhi"],
    "bank": ["bank", "baink"],
    "click": ["click", "klik", "dabaye"],
    "verify": ["verify", "satyapit", "confirm"],
    "otp": ["otp", "one time password"],
}


def create_hinglish_variants(text: str) -> list[str]:
    normalized = normalize_text(text)
    variants = {normalized}
    for source, replacements in HINGLISH_SUBSTITUTIONS.items():
        if source in normalized:
            for replacement in replacements:
                variants.add(normalized.replace(source, replacement))
    return list(variants)
