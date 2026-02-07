import pandas as pd
import json

CSV_PATH = "corep_c_01_00_mapping.csv"

class CorepMapper:
    def __init__(self):
        print("Loading COREP C 01.00 Template Definition...")
        try:
            self.mapping_df = pd.read_csv(CSV_PATH, dtype=str)
        except Exception as e:
            print(f"⚠️ Error loading CSV: {e}")
            self.mapping_df = pd.DataFrame()

    def map_concept_to_template(self, llm_output):
        """
        Maps the 'concept' from LLM JSON to a Row/Column in C 01.00 using DETERMINISTIC rules.
        """
        concept = llm_output.get("concept", "").strip()
        is_eligible = llm_output.get("is_eligible", False)
        
        # DETERMINISTIC MAPPING RULES (Step 4 & 5 PS Requirement)
        # We start with the user's explicit example: AT1 -> Row 020
        COREP_MAPPING = {
            "Additional Tier 1 capital": {
                "template": "C 01.00",
                "row": "020", 
                "column": "010"
            },
            "Common Equity Tier 1 capital": {
                "template": "C 01.00",
                "row": "010", 
                "column": "010"
            },
            "Tier 2 capital": {
                "template": "C 01.00",
                "row": "750",
                "column": "010"
            }
        }
        
        # Normalize concept string
        normalized_concept = concept
        target_mapping = None

        # Try to match key from our dictionary to find the ROW/COL
        for key in COREP_MAPPING:
            if key.lower() in concept.lower():
                target_mapping = COREP_MAPPING[key]
                break
        
        if target_mapping:
            # If eligible -> Value = ELIGIBLE
            # If NOT eligible -> Value = NOT ELIGIBLE (But still map to the row to show WHERE it failed)
            value = "ELIGIBLE" if is_eligible else "NOT ELIGIBLE"
            
            return {
                "status": "Mapped",
                "template": target_mapping["template"],
                "row": target_mapping["row"],
                "column": target_mapping["column"],
                "label": key.upper(),
                "value": value
            }
        
        return {"status": "Unmapped", "reason": f"Concept '{concept}' not found in deterministic rules."}

if __name__ == "__main__":
    mapper = CorepMapper()
    sample_output = {"concept": "Additional Tier 1", "is_eligible": True}
    print(mapper.map_concept_to_template(sample_output))
