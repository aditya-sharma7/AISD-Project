from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from datasets import Dataset
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)

from training.dataset import expand_with_hinglish_augmentation, load_dataset


def build_hf_dataset(frame: pd.DataFrame) -> Dataset:
    working = frame.copy()
    working["labels"] = (working["label"] == "phishing").astype(int)
    return Dataset.from_pandas(working[["text", "labels"]], preserve_index=False)


def train_transformer(dataset_path: Path, output_dir: Path, model_name: str) -> None:
    frame = load_dataset(dataset_path)
    frame = expand_with_hinglish_augmentation(frame)
    dataset = build_hf_dataset(frame)
    split = dataset.train_test_split(test_size=0.2, seed=42)

    tokenizer = AutoTokenizer.from_pretrained(model_name)

    def tokenize(batch: dict) -> dict:
        return tokenizer(batch["text"], truncation=True, max_length=256)

    tokenized = split.map(tokenize, batched=True)
    model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)
    collator = DataCollatorWithPadding(tokenizer=tokenizer)

    args = TrainingArguments(
        output_dir=str(output_dir),
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8,
        learning_rate=3e-5,
        num_train_epochs=2,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_steps=10,
        load_best_model_at_end=True,
        report_to=[],
    )

    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["test"],
        tokenizer=tokenizer,
        data_collator=collator,
    )
    trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))


def main() -> None:
    parser = argparse.ArgumentParser(description="Fine-tune a cloud transformer phishing detector.")
    parser.add_argument("--dataset", default="data/samples/messages.csv")
    parser.add_argument("--output-dir", default="artifacts/cloud_transformer")
    parser.add_argument("--model-name", default="distilbert-base-multilingual-cased")
    args = parser.parse_args()

    train_transformer(Path(args.dataset), Path(args.output_dir), args.model_name)


if __name__ == "__main__":
    main()
