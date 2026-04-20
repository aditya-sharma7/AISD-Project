from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_phishing_message_escalates() -> None:
    payload = {
        "channel": "sms",
        "sender": "alert-secure@banknotice.xyz",
        "text": "URGENT verify your bank account and share OTP at http://secure-bank-login.xyz",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["final_verdict"] in {"suspicious", "phishing"}
    assert body["final_risk_score"] >= 0.45


def test_safe_message_stays_safe() -> None:
    payload = {
        "channel": "email",
        "sender": "hr@company.com",
        "text": "Please review tomorrow's onboarding schedule in the official HR portal.",
    }
    response = client.post("/api/analyze", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["final_verdict"] == "safe"
