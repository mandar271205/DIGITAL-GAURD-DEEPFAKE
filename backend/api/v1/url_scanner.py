import asyncio
import re
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class URLRequest(BaseModel):
    url: str

@router.post("/analyze")
@router.post("/url")
async def analyze_url(request: URLRequest):
    result = await asyncio.to_thread(_run_url_scan, request.url)
    return result

def _run_url_scan(url: str):
    url_lower = url.lower()

    checks = [
        (r"bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|shorte\.st", "Shortened URL", 25),
        (r"sbi[\-\.]|hdfc[\-\.]|icici[\-\.]|axis[\-\.]|paytm[\-\.]|phonepe[\-\.]|googlepay[\-\.]|npci[\-\.]", "Brand impersonation", 30),
        (r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}", "IP address as domain", 30),
        (r"login|verify|update|secure|account|kyc|otp|confirm|validate|authenticate|reset|banking", "Phishing keyword in path", 20),
        (r"@", "@ symbol in URL", 20),
        (r"([a-z0-9\-]+\.){3,}", "Excessive subdomains", 15),
        (r"\.xyz$|\.top$|\.club$|\.click$|\.online$|\.tk$|\.ml$|\.ga$|\.cf$|\.pw$|\.buzz$", "Risky TLD", 25),
        (r"^http://", "No HTTPS", 10),
    ]

    score = 0
    triggered_flags = []

    for pattern, label, weight in checks:
        if re.search(pattern, url_lower):
            score += weight
            triggered_flags.append(label)

    if len(url) > 100:
        score += 10
        triggered_flags.append("Very long URL")

    score = min(score, 100)

    if score >= 70:
        risk_level = "CRITICAL"
        recommendation = "DO NOT OPEN. High probability phishing link. Report to CERT-In."
    elif score >= 45:
        risk_level = "HIGH"
        recommendation = "Suspicious link detected. Avoid entering personal details."
    elif score >= 20:
        risk_level = "MEDIUM"
        recommendation = "Proceed with caution. Verify the sender independently."
    else:
        risk_level = "LOW"
        recommendation = "Link appears safe. Always check browser's padlock icon."

    return {
        "url": url,
        "risk_score": score,
        "risk_level": risk_level,
        "is_phishing": score >= 45,
        "triggered_flags": triggered_flags,
        "recommendation": recommendation,
        "whois_age_days": None,
    }
