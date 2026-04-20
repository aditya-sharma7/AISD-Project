from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch

from training.train_edge_lstm import EdgeLSTM


def export_onnx(model_dir: Path, output_path: Path) -> None:
    vocab = json.loads((model_dir / "edge_vocab.json").read_text(encoding="utf-8"))
    model = EdgeLSTM(vocab_size=len(vocab))
    state = torch.load(model_dir / "edge_lstm.pt", map_location="cpu")
    model.load_state_dict(state)
    model.eval()

    dummy = torch.zeros((1, 40), dtype=torch.long)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.onnx.export(
        model,
        dummy,
        str(output_path),
        input_names=["token_ids"],
        output_names=["logits"],
        dynamic_axes={"token_ids": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=14,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Export trained LSTM edge model to ONNX.")
    parser.add_argument("--model-dir", default="artifacts/edge_lstm")
    parser.add_argument("--output", default="artifacts/edge_lstm.onnx")
    args = parser.parse_args()

    export_onnx(Path(args.model_dir), Path(args.output))


if __name__ == "__main__":
    main()
