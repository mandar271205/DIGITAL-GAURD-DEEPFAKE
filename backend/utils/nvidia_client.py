import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class NVIDIAClient:
    def __init__(self):
        self.safety_client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.getenv("NEMOTRON_SAFETY_KEY")
        )
        self.main_llm_client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.getenv("MAIN_LLM_KEY")
        )
        self.embeddings_client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=os.getenv("MAIN_LLM_KEY")
        )

    def check_content_safety(self, text: str) -> bool:
        """
        Returns True if content is SAFE, False if UNSAFE.
        """
        try:
            response = self.safety_client.chat.completions.create(
                model="nvidia/llama-3.1-nemoguard-8b-content-safety",
                messages=[{"role": "user", "content": text}],
                temperature=0.1,
                max_tokens=10
            )
            content = response.choices[0].message.content.lower()
            return "unsafe" not in content
        except Exception as e:
            print(f"[NVIDIA NIM] Safety Check Error: {e}")
            return True # Fallback to safe

    def generate_reasoning(self, text: str, fraud_type: str, flags: list[str]) -> str:
        """
        Generates detailed reasoning and guidance using Llama 3.1 8B.
        """
        prompt = f"""
        Analyze the following potentially fraudulent content:
        Content: "{text}"
        Detected Fraud Type: {fraud_type}
        Detected Red Flags: {', '.join(flags)}

        Provide a concise, professional explanation of WHY this is a threat and WHAT specific action the user should take to stay safe.
        Be direct and use a security-expert tone. Keep it under 3 sentences.
        """
        try:
            response = self.main_llm_client.chat.completions.create(
                model="meta/llama-3.1-8b-instruct",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                top_p=0.7,
                max_tokens=150
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[NVIDIA NIM] Reasoning Error: {e}")
            return "Threat detected. Exercise extreme caution and do not follow the instructions in the message."

    def get_embedding(self, text: str) -> list[float]:
        """
        Generates embedding for a single text.
        """
        try:
            response = self.embeddings_client.embeddings.create(
                input=[text],
                model="nvidia/llama-nemotron-embed-1b-v2",
                extra_body={"input_type": "query"}
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"[NVIDIA NIM] Embedding Error: {e}")
            return [0.0] * 1024 # Fallback

    def check_health(self) -> dict:
        """
        Checks connectivity to NVIDIA NIM endpoints.
        """
        results = {
            "safety_api": "UNKNOWN",
            "reasoning_api": "UNKNOWN",
            "embeddings_api": "UNKNOWN"
        }
        
        # Check Safety
        try:
            self.safety_client.models.list()
            results["safety_api"] = "HEALTHY"
        except Exception:
            results["safety_api"] = "UNAVAILABLE"
            
        # Check Main LLM
        try:
            self.main_llm_client.models.list()
            results["reasoning_api"] = "HEALTHY"
        except Exception:
            results["reasoning_api"] = "UNAVAILABLE"
            
        # Check Embeddings
        try:
            self.embeddings_client.models.list()
            results["embeddings_api"] = "HEALTHY"
        except Exception:
            results["embeddings_api"] = "UNAVAILABLE"
            
        return results
