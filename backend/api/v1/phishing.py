import asyncio
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class PhishingRequest(BaseModel):
    text: str

@router.post("/analyze")
async def analyze_phishing(request: PhishingRequest):
    result = await asyncio.to_thread(_run_phishing, request.text)
    return result

def _run_phishing(text: str):
    from backend.model_store import models
    pipe = models.get("phishing")
    if not pipe:
        return {"error": "Model not loaded"}
    
    raw = pipe(text, truncation=True, max_length=512)
    label = raw[0]["label"]
    score = raw[0]["score"]
    
    text_lower = text.lower()
    triggered = [w for w in [
        "urgent","otp","kyc","verify","blocked","suspended",
        "click here","prize","winner","account","password",
        "aapka account","band ho jayega","turant"
    ] if w in text_lower]
    
    is_phishing = (label == "LABEL_1")
    
    # Calculate risk level based on label and confidence
    if is_phishing:
        risk_level = "CRITICAL" if score > 0.9 else "HIGH" if score > 0.7 else "MEDIUM"
    else:
        # If safe but has many suspicious keywords, bump to MEDIUM
        risk_level = "MEDIUM" if len(triggered) >= 3 else "LOW"
    
    return {
        "label": "PHISHING" if is_phishing else "SAFE",
        "confidence": round(score, 4),
        "risk_level": risk_level,
        "triggered_keywords": triggered,
        "recommendation": (
            "Do NOT click any links. Report this email immediately."
            if label == "LABEL_1"
            else "Email appears legitimate."
        )
    }
