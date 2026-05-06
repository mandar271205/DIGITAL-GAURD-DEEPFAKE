from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Any, List
from fraud_sentinel.sentinel_router import analyze_upi_transaction, analyze_digital_message
from backend.utils.telemetry import _save_digital_event
from db import queries

router = APIRouter()

class DigitalMessageRequest(BaseModel):
    text: str = Field(..., alias="raw_text")
    channel: str = "SMS"
    sender_id: Optional[str] = "UNKNOWN"
    zone_id: Optional[str] = "WEB_ZONE"

    class Config:
        populate_by_name = True

class UPITransactionRequest(BaseModel):
    amount_inr: float
    payee_vpa: str
    payer_vpa: Optional[str] = None
    txn_type: str = "SEND"
    is_new_payee: bool = False
    beneficiary_name_mismatch: bool = False
    sim_swap_recent_72h: bool = False
    device_change_flag: bool = False
    screen_share_active: bool = False
    qr_hash_mismatch: bool = False
    zone_id: Optional[str] = "WEB_ZONE"

@router.post("/analyze/digital")
async def sentinel_analyze_digital(request: DigitalMessageRequest):
    try:
        # 1. Run logic
        result = analyze_digital_message(request.model_dump())
        
        # 2. Save to telemetry
        await _save_digital_event(
            channel=result["channel"],
            sender_id=result["sender_id"] or "UNKNOWN",
            fraud_type=result["fraud_type"],
            fraud_score=result["fraud_score"],
            guidance_text=result["guidance_text"],
            extracted_urls=result["extracted_urls"],
            zone_id=result["zone_id"],
            payload=result
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analyze/upi")
async def sentinel_analyze_upi(request: UPITransactionRequest):
    try:
        # 1. Run logic
        result = analyze_upi_transaction(request.model_dump())
        
        # 2. Save to database
        queries.insert_upi_transaction(result)
        
        # 3. If high risk, create incident via telemetry logic (simplified for now)
        if result["fraud_score"] >= 0.4:
            from backend.utils.telemetry import _make_incident, _publish_incident
            incident = _make_incident("UPI_TRANSACTION", result["fraud_score"], result, zone_id=result["zone_id"])
            queries.insert_incident(incident)
            await _publish_incident(incident)
            
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
