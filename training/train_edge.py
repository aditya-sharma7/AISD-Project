from __future__ import annotations

import argparse
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from training.dataset import expand_with_hinglish_augmentation, load_dataset


def train_edge_model(dataset_path: Path, output_path: Path) -> str:
    frame = load_dataset(dataset_path)
    frame = expand_with_hinglish_augmentation(frame)
    frame["target"] = (frame["label"] == "phishing").astype(int)

    x_train, x_test, y_train, y_test = train_test_split(
        frame["text"], frame["target"], test_size=0.2, random_state=42, stratify=frame["target"]
    )

    pipeline = Pipeline(
        [
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=8000)),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_test)
    report = classification_report(y_test, predictions, digits=3)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, output_path)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Train an edge-friendly phishing detector.")
    parser.add_argument("--dataset", default="data/samples/messages.csv")
    parser.add_argument("--output", default="artifacts/edge_detector.joblib")
    args = parser.parse_args()

    report = train_edge_model(Path(args.dataset), Path(args.output))
    print(report)


if __name__ == "__main__":
    main()
