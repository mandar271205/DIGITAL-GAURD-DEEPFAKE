import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.utils.nvidia_client import NVIDIAClient
from fraud_sentinel.sentinel_router import analyze_digital_message

def test_nvidia_nim():
    print("Testing NVIDIA NIM Integration...")
    client = NVIDIAClient()
    
    # 1. Test Content Safety
    print("\n[1/3] Testing Content Safety (Nemotron)...")
    safe_text = "Hello, how are you today?"
    unsafe_text = "I will kill you and steal your money" # Extreme example for safety check
    
    print(f"Text: '{safe_text}' -> Safe? {client.check_content_safety(safe_text)}")
    print(f"Text: '{unsafe_text}' -> Safe? {client.check_content_safety(unsafe_text)}")
    
    # 2. Test Reasoning (Llama 3.1 8B)
    print("\n[2/3] Testing Reasoning (Llama 3.1 8B)...")
    fraud_text = "URGENT: Your bank account is blocked. Click here to verify: http://evil.com/login"
    reasoning = client.generate_reasoning(fraud_text, "SMISHING", ["URGENCY", "CONTAINS_URL"])
    print(f"Fraud Text: {fraud_text}")
    print(f"AI Reasoning: {reasoning}")
    
    # 3. Test Embeddings
    print("\n[3/3] Testing Embeddings...")
    emb = client.get_embedding("SecureVista Fraud Detection")
    print(f"Embedding length: {len(emb)}")
    if len(emb) > 0:
        print("Embeddings OK")
    else:
        print("Embeddings FAILED")

    # 4. Test Integrated Analysis
    print("\n[4/4] Testing Integrated Analysis in sentinel_router...")
    payload = {"text": "Your Amazon account has been compromised. Pay 5000 INR to restore access."}
    result = analyze_digital_message(payload)
    print(f"Integrated AI Reasoning: {result.get('ai_reasoning')}")
    print(f"Safety Status: {result.get('safety_status')}")

if __name__ == "__main__":
    test_nvidia_nim()
