"""Explainable rule-matching inference engine."""
from knowledge_base import RULES, SYMPTOMS

def diagnose(category: str, selected_symptoms: list[str]) -> list[dict]:
    if category not in SYMPTOMS:
        raise ValueError(f"Unknown category: {category}")
    invalid = set(selected_symptoms) - set(SYMPTOMS[category])
    if invalid:
        raise ValueError(f"Invalid symptoms for {category}: {sorted(invalid)}")
    selected = set(selected_symptoms)
    output = []
    for rule in RULES:
        if rule["category"] != category:
            continue
        matched = selected.intersection(rule["symptoms"])
        if not matched:
            continue
        total = sum(rule["symptoms"].values())
        score = round(sum(rule["symptoms"][s] for s in matched) / total * 100)
        output.append({
            "rule_id": rule["id"], "problem": rule["problem"],
            "description": rule["description"], "confidence": score,
            "matched": [SYMPTOMS[category][s] for s in sorted(matched)],
            "solutions": rule["solutions"], "priority": rule["priority"]
        })
    return sorted(output, key=lambda x: (x["confidence"], x["priority"] == "High"), reverse=True)
