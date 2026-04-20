from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

from training.dataset import expand_with_hinglish_augmentation, load_dataset
from training.preprocess import tokenize_for_classic_model


PAD = "<pad>"
UNK = "<unk>"


class TextDataset(Dataset):
    def __init__(self, frame: pd.DataFrame, vocab: dict[str, int], max_len: int = 40) -> None:
        self.frame = frame.reset_index(drop=True)
        self.vocab = vocab
        self.max_len = max_len

    def __len__(self) -> int:
        return len(self.frame)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, torch.Tensor]:
        row = self.frame.iloc[index]
        tokens = tokenize_for_classic_model(row["text"])[: self.max_len]
        ids = [self.vocab.get(token, self.vocab[UNK]) for token in tokens]
        ids += [self.vocab[PAD]] * (self.max_len - len(ids))
        label = 1 if row["label"] == "phishing" else 0
        return torch.tensor(ids, dtype=torch.long), torch.tensor(label, dtype=torch.float32)


class EdgeLSTM(nn.Module):
    def __init__(self, vocab_size: int, embedding_dim: int = 64, hidden_dim: int = 64) -> None:
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embedding_dim, padding_idx=0)
        self.encoder = nn.LSTM(
            input_size=embedding_dim,
            hidden_size=hidden_dim,
            batch_first=True,
            bidirectional=True,
        )
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim * 2, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 1),
        )

    def forward(self, inputs: torch.Tensor) -> torch.Tensor:
        embedded = self.embedding(inputs)
        _, (hidden, _) = self.encoder(embedded)
        pooled = torch.cat((hidden[-2], hidden[-1]), dim=1)
        return self.classifier(pooled).squeeze(1)


def build_vocab(texts: list[str], min_freq: int = 1) -> dict[str, int]:
    counter: Counter[str] = Counter()
    for text in texts:
        counter.update(tokenize_for_classic_model(text))
    vocab = {PAD: 0, UNK: 1}
    for token, count in counter.items():
        if count >= min_freq:
            vocab[token] = len(vocab)
    return vocab


def train_lstm(dataset_path: Path, output_dir: Path, epochs: int = 8) -> None:
    frame = load_dataset(dataset_path)
    frame = expand_with_hinglish_augmentation(frame)
    vocab = build_vocab(frame["text"].tolist())

    shuffled = frame.sample(frac=1.0, random_state=42).reset_index(drop=True)
    split_index = int(len(shuffled) * 0.8)
    train_frame = shuffled.iloc[:split_index]
    test_frame = shuffled.iloc[split_index:]

    train_loader = DataLoader(TextDataset(train_frame, vocab), batch_size=16, shuffle=True)
    test_loader = DataLoader(TextDataset(test_frame, vocab), batch_size=32)

    model = EdgeLSTM(vocab_size=len(vocab))
    optimizer = torch.optim.Adam(model.parameters(), lr=2e-3)
    loss_fn = nn.BCEWithLogitsLoss()

    for _ in range(epochs):
        model.train()
        for inputs, labels in train_loader:
            optimizer.zero_grad()
            logits = model(inputs)
            loss = loss_fn(logits, labels)
            loss.backward()
            optimizer.step()

    model.eval()
    correct = 0
    total = 0
    with torch.no_grad():
        for inputs, labels in test_loader:
            predictions = (torch.sigmoid(model(inputs)) >= 0.5).float()
            correct += int((predictions == labels).sum().item())
            total += len(labels)

    accuracy = correct / max(total, 1)
    output_dir.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), output_dir / "edge_lstm.pt")
    (output_dir / "edge_vocab.json").write_text(json.dumps(vocab, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"accuracy": round(accuracy, 4), "vocab_size": len(vocab)}))


def main() -> None:
    parser = argparse.ArgumentParser(description="Train a compact LSTM edge phishing detector.")
    parser.add_argument("--dataset", default="data/samples/messages.csv")
    parser.add_argument("--output-dir", default="artifacts/edge_lstm")
    parser.add_argument("--epochs", type=int, default=8)
    args = parser.parse_args()

    train_lstm(Path(args.dataset), Path(args.output_dir), epochs=args.epochs)


if __name__ == "__main__":
    main()
