from __future__ import annotations

import re

from backend.app.config import Settings
from backend.app.schemas import Highlight


class FraudExplainer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def highlight_terms(self, text: str) -> list[Highlight]:
        lowered = text.lower()
        highlights: list[Highlight] = []
        for term in self.settings.suspicious_terms:
            if term.lower() in lowered:
                severity = "high" if term.lower() in {"otp", "urgent", "तुरंत", "बैंक"} else "medium"
                highlights.append(
                    Highlight(
                        token=term,
                        reason="This word often appears in scams that create pressure or ask for sensitive action.",
                        severity=severity,
                    )
                )
        return self._dedupe(highlights)

    def simple_alert(self, verdict: str) -> str:
        if verdict == "phishing":
            return "⚠️ This message looks like a scam. Do not click links or share OTP."
        if verdict == "suspicious":
            return "⚠️ This message may be a scam. Verify before you act."
        return "✅ This message looks safe, but still avoid sharing OTP or passwords."

    def simple_explanation(self, reasons: list[str], verdict: str) -> str:
        prefix = {
            "phishing": "It looks risky because",
            "suspicious": "Be careful because",
            "safe": "It seems safe because",
        }[verdict]
        if not reasons:
            return f"{prefix} we did not find strong scam signals."
        top_reasons = ", ".join(reasons[:3])
        return f"{prefix} {top_reasons.lower()}."

    def detect_urls(self, text: str) -> list[str]:
        pattern = r"(https?://\S+|www\.\S+)"
        return re.findall(pattern, text)

    @staticmethod
    def _dedupe(highlights: list[Highlight]) -> list[Highlight]:
        seen: set[str] = set()
        deduped: list[Highlight] = []
        for item in highlights:
            key = item.token.lower()
            if key not in seen:
                seen.add(key)
                deduped.append(item)
        return deduped
