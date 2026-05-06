import asyncio
import io
import re
from fastapi import APIRouter, File, UploadFile, HTTPException
from PIL import Image
import numpy as np

router = APIRouter()

@router.post("/scan-qr")
async def scan_qr(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")

    image_bytes = await file.read()
    result = await asyncio.to_thread(_run_qr_scan, image_bytes)
    return result

def _run_qr_scan(image_bytes: bytes):
    from backend.main import models
    xgb_model = models.get("xgb_qr")

    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        img_array = np.array(img)

        # --- Blur / Laplacian variance (detects sticker overlay) ---
        gray = np.mean(img_array, axis=2)
        laplacian = np.gradient(np.gradient(gray))
        laplacian_variance = float(np.var(laplacian))
        blur_detected = laplacian_variance < 50.0

        # --- Pixel uniformity check (tampered QR codes tend to have uniform patches) ---
        pixel_std = float(np.std(img_array))
        low_variance = pixel_std < 30.0

        # --- XGBoost feature vector ---
        feature_vector = np.array([[
            laplacian_variance / 1000.0,
            pixel_std / 255.0,
            1.0 if blur_detected else 0.0,
            float(img_array.shape[0]) / 1000.0,
            float(img_array.shape[1]) / 1000.0,
        ]])

        if xgb_model:
            try:
                prob = float(xgb_model.predict_proba(feature_vector)[0][1])
            except Exception:
                prob = 0.12
        else:
            prob = 0.12

        # Boost score if blur detected
        if blur_detected:
            prob = min(prob + 0.4, 1.0)

        tamper_score = round(prob * 100)
        is_tampered = tamper_score >= 50

        # Suspicious patterns
        suspicious_patterns = []
        if blur_detected:
            suspicious_patterns.append("blur_overlay_detected")
        if low_variance:
            suspicious_patterns.append("low_pixel_variance")

        # Try to decode QR handle from image (mock — real decoder would use pyzbar)
        upi_handle = None
        try:
            from pyzbar.pyzbar import decode as qr_decode
            decoded = qr_decode(Image.open(io.BytesIO(image_bytes)))
            if decoded:
                data = decoded[0].data.decode("utf-8")
                match = re.search(r"pa=([^&]+)", data)
                upi_handle = match.group(1) if match else data[:50]
        except Exception:
            upi_handle = None

        return {
            "success": True,
            "tamper_score": tamper_score,
            "risk_label": "CRITICAL" if tamper_score >= 70 else "HIGH" if tamper_score >= 50 else "LOW",
            "is_tampered": is_tampered,
            "upi_handle": upi_handle,
            "details": {
                "blur_detected": blur_detected,
                "laplacian_variance": round(laplacian_variance, 2),
                "pixel_std": round(pixel_std, 2),
                "suspicious_patterns": suspicious_patterns,
            },
            "warning": "⚠️ QR code shows signs of tampering. Possible sticker overlay." if is_tampered else "✅ QR code appears legitimate.",
            "recommendation": "Do not scan. Verify merchant QR code physically." if is_tampered else "Safe to use."
        }

    except Exception as e:
        return {"success": False, "error": f"QR Analysis failed: {str(e)}"}
