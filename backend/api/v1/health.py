from fastapi import APIRouter
from backend.utils.nvidia_client import NVIDIAClient
from backend.model_store import models
import time

router = APIRouter()
nvidia = NVIDIAClient()

@router.get("/healthz")
async def health_check():
    """
    Comprehensive health check for ShieldGuard / SecureVista Pro.
    Checks local models and NVIDIA NIM connectivity.
    """
    start_time = time.time()
    
    # 1. Check Local Models
    local_models_status = {
        name: "LOADED" if models.get(name) else "MISSING"
        for name in ["phishing", "sms_fraud", "whisper", "siglip_model", "xgb_qr"]
    }
    
    # 2. Check NVIDIA NIM
    nim_status = nvidia.check_health()
    
    # 3. Overall Status
    is_healthy = all(s == "LOADED" for s in local_models_status.values()) and \
                 nim_status["reasoning_api"] == "HEALTHY"

    return {
        "status": "HEALTHY" if is_healthy else "DEGRADED",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "uptime_ms": round((time.time() - start_time) * 1000, 2),
        "local_models": local_models_status,
        "nvidia_nim": nim_status,
        "version": "3.0.0-PRO"
    }
