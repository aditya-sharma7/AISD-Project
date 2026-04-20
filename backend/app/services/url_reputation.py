from __future__ import annotations

from urllib.parse import urlparse


class URLReputationService:
    """Safe local heuristic stub with hooks for real APIs like VirusTotal or Google Safe Browsing."""

    risky_tlds = {"zip", "click", "xyz", "top"}
    risky_keywords = {"login", "verify", "secure-update", "kyc", "reward", "gift", "otp"}

    def check_urls(self, urls: list[str]) -> tuple[list[str], float]:
        if not urls:
            return [], 0.0

        findings: list[str] = []
        score = 0.0
        for url in urls:
            parsed = urlparse(url if "://" in url else f"https://{url}")
            host = parsed.netloc.lower()
            path = parsed.path.lower()
            parts = host.split(".")
            tld = parts[-1] if parts else ""

            if any(keyword in host or keyword in path for keyword in self.risky_keywords):
                findings.append(f"URL contains high-risk phishing terms: {url}")
                score += 0.25
            if tld in self.risky_tlds:
                findings.append(f"URL uses an uncommon top-level domain: {url}")
                score += 0.20
            if host.count("-") >= 2:
                findings.append(f"URL hostname looks obfuscated: {url}")
                score += 0.15
            if host and host.replace(".", "").isdigit():
                findings.append(f"URL uses a direct IP-style hostname: {url}")
                score += 0.25

        return findings, min(score, 1.0)
