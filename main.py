import sys
from rag_engine import RagEngine
from llm_logic import LlmReasoning
from corep_mapper import CorepMapper
import json

def run_assistant(scenario):
    print("="*60)
    print("🤖 PRA COREP Reporting Assistant (Prototype)")
    print("="*60)
    print(f"📝 User Scenario:\n{scenario}\n")

    # 1. Retrieval
    rag = RagEngine()
    print("\n🔍 Step 1: Retrieving relevant PRA Rules...")
    retrieved_results = rag.retrieve(scenario, top_k=5)
    
    rules_context = ""
    for item in retrieved_results:
        print(f"   > Found: {item['article']}")
        rules_context += f"{item['article']}:\n{item['text']}\n\n"
    
    if not rules_context:
        print("   ⚠️ No relevant rules found in index.")
        rules_context = "No specific rules found in knowledge base."

    import rule_engine

    # 1.5 Deterministic Rule Engine (Step 3 & 6 Requirement)
    print("\n⚖️  Step 1.5: Running Deterministic Rule Engine...")
    features = rule_engine.extract_features_heuristically(scenario)
    
    # Step 6: Validation Layer (Warnings)
    warnings = rule_engine.validate_features(features)
    for w in warnings:
        print(f"   {w}")
        
    passed, reason = rule_engine.at1_eligibility_check(features)
    
    rule_engine_context = f"PASSED: {reason}" if passed else f"REJECTED: {reason}"
    
    if not passed:
        print(f"   ❌ Rule Engine Flag: {reason}")
        print("   -> Passing to LLM for formal rejection explanation...")
    else:
        print(f"   ✅ PASSED Rule Engine: {reason}")

    # 2. Reasoning
    print("\n🧠 Step 2: LLM Reasoning...")
    llm = LlmReasoning()
    # Pass the rule engine context to the LLM
    reasoning_result = llm.analyze_scenario(scenario, rules_context, rule_engine_result=rule_engine_context)

    # Enforce Rule Engine Authority (Step 8 Requirement)
    if not passed:
        print("   ⚠️  Enforcing Rule Engine Rejection (Overriding LLM if needed)...")
        reasoning_result['is_eligible'] = False
        # Insert authoritative rejection reason at the top of the audit trail
        reasoning_result.setdefault('audit_trail', []).insert(0, {
            "reference": "REGULATORY OVERRIDE",
            "context": f"Rule Engine Rejected: {reason}"
        })
    
    print("   > LLM Output (Structure):")
    # print(json.dumps(reasoning_result, indent=2)) # verbose
    print(f"   Title: {reasoning_result.get('concept')}")
    
    # 3. Mapping
    print("\n📊 Step 3: Mapping to COREP Template...")
    mapper = CorepMapper()
    mapping_result = mapper.map_concept_to_template(reasoning_result)
    
    # 4. Audit Trail / Final Output
    print("\n" + "="*60)
    print("✅ FINAL REPORTING OUTPUT")
    print("="*60)
    
    if mapping_result.get('status') == 'Mapped':
        print(f"COREP TEMPLATE: {mapping_result['template']} – OWN FUNDS")
        print(f"{'Row':<6} {'Column':<8} {'Description':<40} {'Value':<12}")
        print("-" * 70)
        value_display = mapping_result.get('value', 'ELIGIBLE')
        print(f"{mapping_result['row']:<6} {mapping_result['column']:<8} {mapping_result['label']:<40} {value_display:<12}")
    else:
        print(f"Status:   {mapping_result.get('status')}")
        print(f"Reason:   {mapping_result.get('reason', 'N/A')}")

    print("\n" + "="*60)
    print("Audit Trail / Justification:")
    
    # Handle detailed audit trail schema
    audit_trail = reasoning_result.get('audit_trail', [])
    if isinstance(audit_trail, list) and audit_trail:
        for item in audit_trail:
            ref = item.get('reference', 'Ref?')
            ctx = item.get('context', 'No context')
            print(f"- {ref}: {ctx}")
    else:
        # Fallback if old format or empty
        print("No detailed audit trail provided.")
        
    print("="*60)
    
    # Step 7: Structured Audit Log JSON
    print("\n🔍 JSON Audit Log (Step 7):")
    
    # Construct key (Template / Row)
    if mapping_result.get('status') == 'Mapped':
        audit_key = f"{mapping_result['template']} / Row {mapping_result['row']}"
    else:
        audit_key = "Unmapped Item"

    # Collect articles
    used_articles = []
    if isinstance(audit_trail, list):
        used_articles = [item.get('reference') for item in audit_trail]

    step_7_log = {
        audit_key: {
            "decision": mapping_result.get('value', 'UNKNOWN'),
            "articles": used_articles,
            "reason": reasoning_result.get('concept', 'N/A') + " - " + (audit_trail[0].get('context') if audit_trail else "No details")
        }
    }
    
    print(json.dumps(step_7_log, indent=2))
    print("="*60)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # CLI Argument Mode
        user_scenario = " ".join(sys.argv[1:])
        run_assistant(user_scenario)
    else:
        # Interactive Mode
        print("\n--- Interactive Mode ---")
        while True:
            try:
                user_scenario = input("\nEnter your scenario (or type 'exit' to quit): ").strip()
                if user_scenario.lower() in ('exit', 'quit'):
                    print("Exiting...")
                    break
                if not user_scenario:
                    continue
                
                run_assistant(user_scenario)
                
            except KeyboardInterrupt:
                print("\nExiting...")
                break
 
