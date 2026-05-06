import urllib.request
import json

BASE = "http://127.0.0.1:8010"

def post(path, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{BASE}{path}", data=data,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    return json.loads(urllib.request.urlopen(req, timeout=20).read())

def get(path):
    return json.loads(urllib.request.urlopen(f"{BASE}{path}", timeout=10).read())

def ok(label, msg):
    print(f"  [PASS] {label}: {msg}")

def fail(label, err):
    print(f"  [FAIL] {label}: {err}")

print("\n========== ShieldGuard Full API Test ==========\n")

# 1. Health
try:
    r = get("/health")
    ok("Health", f"models={r['model_count']}/6 loaded={r['models_loaded']}")
except Exception as e:
    fail("Health", e)

# 2. Dashboard Stats
try:
    r = get("/api/v1/history/stats")
    ok("Stats", f"incidents={r['open_incidents']} sms_total={r['sms_total']}")
except Exception as e:
    fail("Stats", e)

# 3. Phishing - SCAM detection
try:
    r = post("/api/v1/phishing/analyze", {
        "text": "Main CBI officer hoon. Arrest warrant jari hoga. Abhi OTP share karo warna account block."
    })
    ok("Phishing SCAM", f"label={r['label']} confidence={round(r['confidence']*100)}% risk={r['risk_level']}")
except Exception as e:
    fail("Phishing SCAM", e)

# 4. Phishing - SAFE message
try:
    r = post("/api/v1/phishing/analyze", {
        "text": "Your OTP for SBI transaction is 847291. Valid for 10 minutes. Do not share. -SBI"
    })
    ok("Phishing SAFE", f"label={r['label']} confidence={round(r['confidence']*100)}%")
except Exception as e:
    fail("Phishing SAFE", e)

# 5. URL Scanner - phishing URL
try:
    r = post("/api/v1/scan/url", {"url": "sbi-kyc-verify.xyz/otp-steal"})
    flags = r.get("triggered_flags", [])
    ok("URL Phishing", f"score={r['risk_score']} level={r['risk_level']} flags={len(flags)}: {flags[:3]}")
except Exception as e:
    fail("URL Phishing", e)

# 6. URL Scanner - safe URL
try:
    r = post("/api/v1/scan/url", {"url": "https://sbi.co.in"})
    ok("URL Safe", f"score={r['risk_score']} level={r['risk_level']}")
except Exception as e:
    fail("URL Safe", e)

# 7. UPI SIM Swap (Critical scenario)
try:
    r = post("/api/v1/upi/score-transaction", {
        "amount_inr": 150000, "payee_vpa": "fraud9999@upi", "txn_type": "SEND",
        "is_new_payee": True, "device_changed": True, "sim_swap_recent": True,
        "location_changed": True, "screen_share_active": False,
        "amount_vs_avg_ratio": 8.0, "daily_txn_count": 2
    })
    ok("UPI SIM Swap", f"score={r['risk_score']} label={r['risk_label']} flags={r.get('flags', [])}")
except Exception as e:
    fail("UPI SIM Swap", e)

# 8. UPI Safe Payment
try:
    r = post("/api/v1/upi/score-transaction", {
        "amount_inr": 500, "payee_vpa": "friend@upi", "txn_type": "SEND",
        "is_new_payee": False, "device_changed": False, "sim_swap_recent": False,
        "location_changed": False, "screen_share_active": False,
        "amount_vs_avg_ratio": 1.0, "daily_txn_count": 3
    })
    ok("UPI Safe", f"score={r['risk_score']} label={r['risk_label']}")
except Exception as e:
    fail("UPI Safe", e)

print("\n================================================")
print("  Frontend  : http://localhost:3010")
print("  API Docs   : http://127.0.0.1:8010/docs")
print("  Backend    : http://127.0.0.1:8010")
print("================================================\n")
