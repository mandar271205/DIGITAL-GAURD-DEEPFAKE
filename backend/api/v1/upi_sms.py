import asyncio
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

router = APIRouter()

class UPISMSRequest(BaseModel):
    text: str

class UPITransactionRequest(BaseModel):
    amount_inr: float = 0
    payee_vpa: str = ""
    txn_type: str = "SEND"
    is_new_payee: bool = False
    device_changed: bool = False
    sim_swap_recent: bool = False
    location_changed: bool = False
    screen_share_active: bool = False
    amount_vs_avg_ratio: float = 1.0
    daily_txn_count: int = 1

@router.post("/analyze-sms")
async def analyze_upi_sms(request: UPISMSRequest):
    result = await asyncio.to_thread(_run_upi_sms, request.text)
    return result

@router.post("/score-transaction")
async def score_upi_transaction(request: UPITransactionRequest):
    result = await asyncio.to_thread(_run_upi_score, request)
    return result

def _run_upi_sms(text: str):
    from backend.model_store import models
    pipe = models.get("sms_fraud")
    if not pipe:
        return {"error": "Model not loaded"}

    raw = pipe(text, truncation=True, max_length=512)
    label = raw[0]["label"]
    score = raw[0]["score"]

    text_lower = text.lower()
    fraud_keywords = ["upi pin", "collect request", "paytm kyc", "gift voucher",
                      "cashback", "lottery", "otp", "arrest", "cbi", "aadhaar",
                      "account block", "kyc update", "verify now", "claim prize"]
    keyword_hits = [w for w in fraud_keywords if w in text_lower]

    is_fraud = score > 0.6 and ("NEGATIVE" in label.upper() or keyword_hits)

    return {
        "is_fraud": is_fraud,
        "risk_score": round(score * 100),
        "risk_label": "CRITICAL" if score > 0.85 and is_fraud else "HIGH" if is_fraud else "LOW",
        "fraud_type": "UPI_SMS_PHISHING" if is_fraud else "NORMAL_SMS",
        "signals_found": keyword_hits,
        "warning": "🚨 Suspicious UPI/phishing SMS detected." if is_fraud else "✅ SMS appears safe.",
        "recommendation": "Do not share OTP or UPI PIN. Block sender immediately." if is_fraud else "Regular monitoring."
    }

def _run_upi_score(req: UPITransactionRequest):
    score = 0
    flags = []

    # --- Factor 1: SIM Swap (CRITICAL) ---
    if req.sim_swap_recent:
        score += 50
        flags.append("SIM_SWAP_DETECTED")

    # --- Factor 2: Screen Share Active (CRITICAL) ---
    if req.screen_share_active:
        score += 45
        flags.append("SCREEN_SHARE_ACTIVE")

    # --- Factor 3: Amount Risk ---
    if req.amount_inr >= 100000:
        score += 35
        flags.append("VERY_HIGH_AMOUNT")
    elif req.amount_inr >= 25000:
        score += 20
        flags.append("HIGH_AMOUNT")
    elif req.amount_inr >= 5000:
        score += 10
        flags.append("MODERATE_AMOUNT")

    # --- Factor 4: Device Changed ---
    if req.device_changed:
        score += 30
        flags.append("DEVICE_CHANGED")

    # --- Factor 5: New Payee ---
    if req.is_new_payee:
        score += 25
        flags.append("NEW_PAYEE")

    # --- Factor 6: Location Changed ---
    if req.location_changed:
        score += 20
        flags.append("LOCATION_CHANGED")

    # --- Factor 7: Amount vs Average Ratio ---
    if req.amount_vs_avg_ratio >= 5:
        score += 30
        flags.append("AMOUNT_5X_ABOVE_AVERAGE")
    elif req.amount_vs_avg_ratio >= 3:
        score += 20
        flags.append("AMOUNT_3X_ABOVE_AVERAGE")

    # --- Factor 8: Collect Request type ---
    if req.txn_type == "COLLECT":
        score += 15
        flags.append("COLLECT_REQUEST")

    # --- Factor 9: High velocity ---
    if req.daily_txn_count > 15:
        score += 20
        flags.append("HIGH_TRANSACTION_VELOCITY")

    # --- Factor 10: Suspicious VPA pattern ---
    vpa_lower = req.payee_vpa.lower()
    suspicious_vpa = ["temp", "random", "fake", "fraud", "test", "unknown", "9999", "1234"]
    if any(p in vpa_lower for p in suspicious_vpa):
        score += 20
        flags.append("SUSPICIOUS_VPA_PATTERN")

    score = min(score, 100)

    if score >= 75:
        risk_label = "CRITICAL"
        action = "BLOCK_TRANSACTION"
        warning = "🚨 CRITICAL RISK: This transaction exhibits multiple fraud indicators."
        advice = "Do NOT proceed. Call your bank immediately on 1800-111-109."
    elif score >= 50:
        risk_label = "HIGH"
        action = "ALERT_USER"
        warning = "⚠️ HIGH RISK: Unusual transaction pattern detected."
        advice = "Verify payee identity via an independent channel before proceeding."
    elif score >= 25:
        risk_label = "MEDIUM"
        action = "WARN_USER"
        warning = "Some risk factors detected. Proceed carefully."
        advice = "Double-check payee VPA and amount before confirming."
    else:
        risk_label = "LOW"
        action = "ALLOW"
        warning = "✅ Transaction appears safe based on behavioral analysis."
        advice = "Always verify payee name shown on your UPI app."

    return {
        "risk_score": score,
        "risk_label": risk_label,
        "action": action,
        "flags": flags,
        "warning": warning,
        "advice": advice,
        "factors_checked": 10,
    }
