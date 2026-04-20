from __future__ import annotations

import json
import re
import time
from pathlib import Path

import joblib
import numpy as np

from backend.app.config import Settings
from backend.app.schemas import AnalyzeRequest, EdgeDetectionResponse
from backend.app.services.explainer import FraudExplainer
from training.preprocess import tokenize_for_classic_model

try:
    import onnxruntime as ort
except Exception:  # pragma: no cover - safe fallback when runtime is unavailable
    ort = None


class EdgeDetector:
    """Low-latency detector designed to run on-device with a quantized model fallback."""

    urgency_patterns = [
        r"\botp\b",
        r"\burgent\b",
        r"\bverify\b",
        r"\bclick now\b",
        r"\bupdate account\b",
        r"\bkyc\b",
        r"\bbank\b",
        r"\bpassword\b",
        r"तुरंत",
        r"जरूरी",
        r"ओटीपी",
        r"बैंक",
        r"क्लिक करें",
        r"सत्यापित",
    ]

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.explainer = FraudExplainer(settings)
        self.model = self._load_model(settings.edge_model_path)
        self.onnx_session = self._load_onnx_session(settings.edge_onnx_path)
        self.vocab = self._load_vocab(settings.edge_vocab_path)

    def analyze(self, request: AnalyzeRequest) -> EdgeDetectionResponse:
        start = time.perf_counter()
        text = self._compose_text(request)
        urls = request.urls or self.explainer.detect_urls(text)
        score, reasons = self._heuristic_score(text, request.sender, urls)

        model_score = None
        if self.onnx_session is not None and self.vocab is not None:
            model_score = self._predict_onnx_score(text)
        elif self.model is not None:
            model_score = self._predict_model_score(text)

        if model_score is not None:
            score = float(np.clip((0.55 * score) + (0.45 * model_score), 0.0, 1.0))
            reasons.append("the local language model also found suspicious patterns")

        verdict = self._label(score)
        highlights = self.explainer.highlight_terms(text)
        latency_ms = (time.perf_counter() - start) * 1000
        return EdgeDetectionResponse(
            risk_score=round(score, 3),
            verdict=verdict,
            alert_text=self.explainer.simple_alert(verdict),
            simple_explanation=self.explainer.simple_explanation(reasons, verdict),
            highlights=highlights,
            reasons=self._dedupe(reasons),
            latency_ms=round(latency_ms, 2),
        )

    def _compose_text(self, request: AnalyzeRequest) -> str:
        parts = [request.subject or "", request.text]
        return " ".join(part.strip() for part in parts if part.strip())

    def _heuristic_score(self, text: str, sender: str | None, urls: list[str]) -> tuple[float, list[str]]:
        lowered = text.lower()
        score = 0.0
        reasons: list[str] = []

        urgency_hits = sum(1 for pattern in self.urgency_patterns if re.search(pattern, lowered))
        if urgency_hits:
            score += min(0.15 * urgency_hits, 0.45)
            reasons.append("it uses urgency or sensitive-account language")

        if urls:
            score += min(0.12 * len(urls), 0.30)
            reasons.append("it asks you to open a link")

        if sender:
            sender_lower = sender.lower()
            if any(char.isdigit() for char in sender_lower) and "bank" in lowered:
                score += 0.15
                reasons.append("the sender looks unusual for a banking message")
            if "@" in sender_lower:
                domain = sender_lower.split("@")[-1]
                if any(risky in domain for risky in ["secure", "verify", "alert", "login"]) and "." not in domain.split(".")[0]:
                    score += 0.12
                    reasons.append("the sender domain looks misleading")

        if any(token in lowered for token in ["gift", "reward", "winner", "loan approved", "free"]):
            score += 0.12
            reasons.append("it offers a reward or prize to push quick action")

        if any(token in lowered for token in ["otp", "password", "cvv", "pin", "aadhaar"]):
            score += 0.18
            reasons.append("it mentions sensitive credentials")

        return min(score, 1.0), reasons or ["it did not match enough trusted patterns for a clean pass"]

    def _predict_model_score(self, text: str) -> float:
        if self.model is None:
            return 0.0
        if hasattr(self.model, "predict_proba"):
            return float(self.model.predict_proba([text])[0][1])
        prediction = self.model.predict([text])[0]
        return float(prediction)

    def _predict_onnx_score(self, text: str) -> float:
        if self.onnx_session is None or self.vocab is None:
            return 0.0
        tokens = tokenize_for_classic_model(text)[:40]
        ids = [self.vocab.get(token, self.vocab.get("<unk>", 1)) for token in tokens]
        ids += [self.vocab.get("<pad>", 0)] * (40 - len(ids))
        logits = self.onnx_session.run(None, {"token_ids": np.asarray([ids], dtype=np.int64)})[0]
        score = 1.0 / (1.0 + np.exp(-float(logits[0])))
        return float(score)

    def _label(self, score: float) -> str:
        if score >= self.settings.phishing_threshold:
            return "phishing"
        if score >= self.settings.suspicious_threshold:
            return "suspicious"
        return "safe"

    @staticmethod
    def _load_model(path: Path):
        if not path.exists():
            return None
        return joblib.load(path)

    @staticmethod
    def _load_onnx_session(path: Path):
        if ort is None or not path.exists():
            return None
        return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])

    @staticmethod
    def _load_vocab(path: Path):
        if not path.exists():
            return None
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _dedupe(values: list[str]) -> list[str]:
        seen: set[str] = set()
        items: list[str] = []
        for value in values:
            key = value.lower()
            if key not in seen:
                seen.add(key)
                items.append(value)
        return items
