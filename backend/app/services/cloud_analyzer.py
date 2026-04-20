from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np

from backend.app.config import Settings
from backend.app.schemas import AnalyzeRequest, CloudAnalysisResponse, EdgeDetectionResponse
from backend.app.services.explainer import FraudExplainer
from backend.app.services.ocr_service import OCRService
from backend.app.services.url_reputation import URLReputationService


class CloudAnalyzer:
    """Server-side ensemble for stronger detection, OCR, and URL intelligence."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.explainer = FraudExplainer(settings)
        self.ocr = OCRService()
        self.url_service = URLReputationService()
        self.model = self._load_model(settings.cloud_model_path)

    def analyze(self, request: AnalyzeRequest, edge_result: EdgeDetectionResponse) -> CloudAnalysisResponse:
        text = " ".join(filter(None, [request.subject, request.text])).strip()
        urls = request.urls or self.explainer.detect_urls(text)
        ocr_text = self.ocr.extract_text(request.image_path)
        combined_text = " ".join(filter(None, [text, ocr_text])).strip()

        url_findings, url_score = self.url_service.check_urls(urls)
        transformer_score = self._predict_model_score(combined_text) if combined_text and self.model is not None else None

        if transformer_score is None:
            score = float(np.clip((0.75 * edge_result.risk_score) + (0.25 * url_score), 0.0, 1.0))
        else:
            score = float(
                np.clip(
                    (0.40 * edge_result.risk_score) + (0.40 * transformer_score) + (0.20 * url_score),
                    0.0,
                    1.0,
                )
            )
        verdict = self._label(score)

        reasons = list(edge_result.reasons)
        if transformer_score is not None and transformer_score >= 0.55:
            reasons.append("the cloud model found strong phishing language")
        if transformer_score is None:
            reasons.append("no trained cloud model is loaded, so the cloud result preserved edge evidence")
        if ocr_text:
            reasons.append("the screenshot text was also checked for scam patterns")
        reasons.extend(url_findings)

        highlights = self.explainer.highlight_terms(combined_text)
        return CloudAnalysisResponse(
            risk_score=round(score, 3),
            verdict=verdict,
            confidence=round(max(score, 1.0 - score), 3),
            simple_explanation=self.explainer.simple_explanation(reasons, verdict),
            highlights=highlights,
            reasons=self._dedupe(reasons),
            url_findings=url_findings,
            ocr_text=ocr_text or None,
        )

    def _predict_model_score(self, text: str) -> float:
        if not text or self.model is None:
            return 0.0
        if hasattr(self.model, "predict_proba"):
            return float(self.model.predict_proba([text])[0][1])
        prediction = self.model.predict([text])[0]
        return float(prediction)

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
    def _dedupe(values: list[str]) -> list[str]:
        seen: set[str] = set()
        items: list[str] = []
        for value in values:
            key = value.lower()
            if key not in seen:
                seen.add(key)
                items.append(value)
        return items
