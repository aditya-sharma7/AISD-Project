from __future__ import annotations

from pathlib import Path

import pandas as pd

from training.augment import create_hinglish_variants
from training.preprocess import detect_script_mix, normalize_text


def load_dataset(path: str | Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    frame["text"] = frame["text"].astype(str).map(normalize_text)
    if "language" not in frame.columns:
        frame["language"] = frame["text"].map(detect_script_mix)
    return frame


def expand_with_hinglish_augmentation(frame: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict] = []
    for row in frame.to_dict(orient="records"):
        for variant in create_hinglish_variants(row["text"]):
            copied = dict(row)
            copied["text"] = variant
            copied["augmentation"] = variant != row["text"]
            rows.append(copied)
    return pd.DataFrame(rows)
