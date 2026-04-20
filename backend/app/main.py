from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.config import get_settings
from backend.app.schemas import (
    AnalyzeRequest,
    FeedbackRequest,
    FeedbackResponse,
    FullAnalysisResponse,
)
from backend.app.services.cloud_analyzer import CloudAnalyzer
from backend.app.services.edge_detector import EdgeDetector
from backend.app.services.feedback import FeedbackRepository


settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

edge_detector = EdgeDetector(settings)
cloud_analyzer = CloudAnalyzer(settings)
feedback_repo = FeedbackRepository(settings)

frontend_dir = Path(__file__).resolve().parents[2] / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/")
def home() -> FileResponse:
    return FileResponse(frontend_dir / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": settings.app_name, "version": settings.app_version}


@app.post("/api/analyze", response_model=FullAnalysisResponse)
def analyze_message(request: AnalyzeRequest) -> FullAnalysisResponse:
    edge_result = edge_detector.analyze(request)
    cloud_result = None

    final_verdict = edge_result.verdict
    final_score = edge_result.risk_score
    if edge_result.verdict in {"suspicious", "phishing"}:
        cloud_result = cloud_analyzer.analyze(request, edge_result)
        final_verdict = cloud_result.verdict
        final_score = cloud_result.risk_score

    next_step = {
        "phishing": "Avoid clicking links, do not share OTP, and report this message.",
        "suspicious": "Verify the sender using an official number before taking any action.",
        "safe": "No strong phishing signal found. Stay careful with links and sensitive data.",
    }[final_verdict]

    final_alert = {
        "phishing": "⚠️ Likely phishing",
        "suspicious": "⚠️ Suspicious message",
        "safe": "✅ Seems safe",
    }[final_verdict]

    return FullAnalysisResponse(
        edge=edge_result,
        cloud=cloud_result,
        final_verdict=final_verdict,
        final_risk_score=round(final_score, 3),
        final_alert=final_alert,
        next_step=next_step,
        processed_at=datetime.now(timezone.utc),
    )


@app.post("/api/feedback", response_model=FeedbackResponse)
def submit_feedback(request: FeedbackRequest) -> FeedbackResponse:
    stored = feedback_repo.save_feedback(request)
    return FeedbackResponse(
        stored=stored,
        message="Feedback captured for model improvement." if stored else "Feedback received without storing raw content.",
        total_feedback_records=feedback_repo.count(),
    )


@app.get("/api/feedback/export")
def export_feedback() -> dict:
    return {"records": feedback_repo.export_for_retraining()}
