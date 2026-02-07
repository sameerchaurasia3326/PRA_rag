def at1_eligibility_check(features):
    """
    Hard yes/no checks before LLM speaks.
    Prevent LLM hallucinations by enforcing strict regulatory red lines.
    
    Args:
        features (dict): Usage {'step_up': bool, 'cumulative': bool, 'incentive_to_redeem': bool, 'cet1_trigger': float}
    
    Returns:
        tuple: (bool, str) -> (Passed?, Reason)
    """
    
    # Rule 1: Step-up coupons are incentives to redeem (Article 52(1)(g))
    if features.get("step_up", False):
        return False, "REJECT: Step-up coupon constitutes an incentive to redeem (Article 52(1)(g))."
    
    # Rule 2: Cumulative coupons are not discretionary (Article 52(1)(l))
    if features.get("cumulative", False):
        return False, "REJECT: Cumulative coupons implies distributions are not fully discretionary (Article 52(1)(l))."
        
    # Rule 3: Explicit incentive to redeem
    if features.get("incentive_to_redeem", False):
        return False, "REJECT: Instrument contains an incentive to redeem (Article 52(1)(g))."
        
    # Rule 4: Write-down trigger must be at least 5.125% for AT1 (Article 54(1)(a))
    trigger = features.get("cet1_trigger", 0.0)
    if trigger < 5.125 and features.get("has_write_down", False):
        return False, f"REJECT: CET1 Trigger {trigger}% is below the required 5.125% minimum (Article 54(1)(a))."

    return True, "Passes deterministic eligibility checks (Perpetual, Discretionary, No Incentive)."

def validate_features(features):
    """
    Basic validation checks for missing or conflicting information.
    Returns a list of warning strings.
    """
    warnings = []
    
    # Check for missing CET1 trigger if it's an AT1-like instrument (perpetual)
    # We assume if it's perpetual, it might be AT1, so we check trigger.
    if not features.get("cet1_trigger") and features.get("has_write_down"):
        warnings.append("⚠️  Missing explicit CET1 trigger level (Article 54(1)(a)).")
        
    # Check for missing maturity info (if neither perpetual nor dated is specified)
    # Our simple extractor doesn't explicitly check "dated", but let's assume if "perpetual" is missing it's ambiguous.
    # For now, just a placeholder check.
    
    return warnings

def extract_features_heuristically(scenario):
    """
    Simple keyword extraction to feed the rule engine.
    In a real system, you might use a tiny LLM or NLP parser for this.
    For this prototype, we use keywords.
    """
    s = scenario.lower()
    features = {
        "step_up": "step-up" in s or "step up" in s,
        "cumulative": "non-cumulative" not in s and "cumulative" in s, # naive check
        "incentive_to_redeem": "incentive to redeem" in s and "no incentive" not in s,
        "has_write_down": "trigger" in s or "write-down" in s,
        "cet1_trigger": 0.0
    }
    
    # Try to extract number for trigger
    # "5.125%"
    import re
    match = re.search(r'(\d+\.?\d*)%', s)
    if match:
        features["cet1_trigger"] = float(match.group(1))
        
    return features
