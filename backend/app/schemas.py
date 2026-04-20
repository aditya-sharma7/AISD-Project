from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


Channel = Literal["sms", "email", "whatsapp", "chat", "other"]
Verdict = Literal["safe", "suspicious", "phishing"]
FeedbackLabel = Literal["safe", "phishing"]


class AnalyzeRequest(BaseModel):
    message_id: str | None = None
    channel: Channel = "sms"
    sender: str | None = None
    subject: str | None = None
    text: str = Field(min_length=1)
    urls: list[str] = Field(default_factory=list)
    language_hint: str | None = None
    image_path: str | None = None
    consent_to_store: bool = False


class Highlight(BaseModel):
    token: str
    reason: str
    severity: Literal["low", "medium", "high"]


class EdgeDetectionResponse(BaseModel):
    risk_score: float
    verdict: Verdict
    alert_text: str
    simple_explanation: str
    highlights: list[Highlight]
    reasons: list[str]
    latency_ms: float


class CloudAnalysisResponse(BaseModel):
    risk_score: float
    verdict: Verdict
    confidence: float
    simple_explanation: str
    highlights: list[Highlight]
    reasons: list[str]
    url_findings: list[str]
    ocr_text: str | None = None


class FullAnalysisResponse(BaseModel):
    edge: EdgeDetectionResponse
    cloud: CloudAnalysisResponse | None = None
    final_verdict: Verdict
    final_risk_score: float
    final_alert: str
    next_step: str
    processed_at: datetime


class FeedbackRequest(BaseModel):
    message_id: str | None = None
    channel: Channel = "sms"
    text: str = Field(min_length=1)
    predicted_verdict: Verdict
    user_label: FeedbackLabel
    language_hint: str | None = None
    consent_to_store: bool = False


class FeedbackResponse(BaseModel):
    stored: bool
    message: str
    total_feedback_records: int
