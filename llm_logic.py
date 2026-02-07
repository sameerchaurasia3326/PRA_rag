import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")

class LlmReasoning:
    def __init__(self):
        if API_KEY:
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=API_KEY,
            )
            # Using a reliable model on OpenRouter
            self.model_name = "google/gemini-flash-1.5" 
        else:
            self.client = None
            print("⚠️ No OPENROUTER_API_KEY found. LLM will use mock responses.")

    def analyze_scenario(self, scenario, rules_text, rule_engine_result=None):
        prompt = f"""
        You are a PRA Regulatory Expert assisting with COREP reporting.
        
        Task: Explain the eligibility of the instrument described below for capital tiers (CET1, AT1, Tier 2).
        
        SCENARIO:
        {scenario}
        
        REGULATOR'S RULING (Hard Constraints):
        {rule_engine_result if rule_engine_result else "Passed initial checks."}
        
        PRA RULES (Retrieved):
        {rules_text}
        
        Output must be strict JSON with this EXACT schema:
        {{
            "concept": "Name of the concept (e.g. Additional Tier 1 capital)",
            "is_eligible": true/false,
            "audit_trail": [
                {{
                    "reference": "Article X(paragraph)(point)",
                    "context": "Brief explanation of why this applies"
                }}
            ],
            "template_id": "C 01.00"
        }}
        
        Do not include any explanation outside the JSON.
        If the Regulator's Ruling is REJECTED, you MUST set is_eligible: false and cite the hard constraint in the audit trail.
        """
        
        if self.client:
            try:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {"role": "system", "content": "You are a helpful regulatory assistant. Output strictly in JSON."},
                        {"role": "user", "content": prompt}
                    ]
                )
                # Cleanup markdown code blocks if present
                clean_response = response.choices[0].message.content.replace("```json", "").replace("```", "").strip()
                return json.loads(clean_response)
            except Exception as e:
                print(f"⚠️ LLM Error: {e}")
                print("⚠️ Switching to Backup Heuristic Logic...")
                return self._mock_response(scenario)
        else:
            return self._mock_response(scenario)

    def _mock_response(self, scenario=""):
        # Fallback for prototype without API key OR if API fails
        # We implement a basic keyword-based heuristic so the result is still somewhat relevant.
        scenario_lower = scenario.lower()
        
        concept = "Unknown Capital Instrument"
        template_row = "000"
        
        if "common equity" in scenario_lower or "cet1" in scenario_lower:
            concept = "Common Equity Tier 1 capital"
        elif "tier 2" in scenario_lower:
            concept = "Tier 2 capital"
        else:
            # Default to AT1 as it's the main test case
            concept = "Additional Tier 1 capital"

        return {
            "concept": concept,
            "is_eligible": True,
            "audit_trail": [
                {
                    "reference": "System Fallback", 
                    "context": "LLM unavailable. Result derived from keyword heuristics."
                }
            ],
            "template_id": "C 01.00"
        }

if __name__ == "__main__":
    llm = LlmReasoning()
    sample_rules = "Article 52... AT1 instruments must be perpetual..."
    result = llm.analyze_scenario("Perpetual bond with no call option", sample_rules)
    print(json.dumps(result, indent=2))
