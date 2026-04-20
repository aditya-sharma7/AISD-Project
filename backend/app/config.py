from functools import lru_cache
from pathlib import Path

from pydantic import BaseModel, Field


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseModel):
    app_name: str = "Phishing Shield"
    app_version: str = "0.1.0"
    environment: str = "dev"
    default_language: str = "hi-en"
    suspicious_threshold: float = 0.45
    phishing_threshold: float = 0.72
    edge_model_path: Path = BASE_DIR / "artifacts" / "edge_detector.joblib"
    edge_onnx_path: Path = BASE_DIR / "artifacts" / "edge_lstm.onnx"
    edge_vocab_path: Path = BASE_DIR / "artifacts" / "edge_lstm" / "edge_vocab.json"
    cloud_model_path: Path = BASE_DIR / "artifacts" / "cloud_detector.joblib"
    feedback_store_path: Path = BASE_DIR / "backend" / "app" / "storage" / "feedback.jsonl"
    url_reputation_timeout_s: float = 1.5
    max_edge_latency_ms: int = 500
    suspicious_terms: list[str] = Field(
        default_factory=lambda: [
            "urgent",
            "immediately",
            "click now",
            "verify",
            "bank",
            "otp",
            "kyc",
            "reward",
            "winner",
            "prize",
            "update account",
            "upi",
            "aadhaar",
            "loan",
            "suspend",
            "blocked",
            "password",
            "claim now",
            "तुरंत",
            "जरूरी",
            "बैंक",
            "ओटीपी",
            "लिंक",
            "इनाम",
            "पुरस्कार",
            "खाता",
            "सत्यापित",
            "क्लिक करें",
            "जीत गए",
            "upi",
            "otp साझा",
        ]
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
