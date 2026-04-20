from __future__ import annotations

import json
from pathlib import Path

from backend.app.config import Settings
from backend.app.schemas import FeedbackRequest


class FeedbackRepository:
    def __init__(self, settings: Settings) -> None:
        self.path = settings.feedback_store_path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("", encoding="utf-8")

    def save_feedback(self, request: FeedbackRequest) -> bool:
        if not request.consent_to_store:
            return False
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(request.model_dump(), ensure_ascii=False) + "\n")
        return True

    def count(self) -> int:
        if not self.path.exists():
            return 0
        return sum(1 for _ in self.path.open("r", encoding="utf-8"))

    def export_for_retraining(self) -> list[dict]:
        if not self.path.exists():
            return []
        rows = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rows.append(json.loads(line))
        return rows
