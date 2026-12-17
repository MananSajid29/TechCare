"""Explainable rule-matching inference engine for TechCare.

Scoring model (transparent, not a statistical probability)
----------------------------------------------------------
    raw   = matched_weight - 0.5 * denied_weight - exclusion_penalty
    score = clamp(raw / total_rule_weight * 100, 0, 100)

* matched_weight   - weights of rule symptoms the user reported
* denied_weight    - weights of rule symptoms the user explicitly said are NOT present
* exclusion_penalty- penalties of 'excludes' symptoms that ARE present
Results are ranked by score, then by how many selected symptoms the rule explains,
then by severity.
"""
from __future__ import annotations

import re
from typing import Iterable

from knowledge_base import (ALL_SYMPTOMS, CATEGORIES, RED_FLAGS, RULES, SYMPTOM_CATEGORY, SYMPTOMS)

DENIAL_FACTOR = 0.5
PRIORITY_ORDER = {"High": 3, "Medium": 2, "Low": 1}


def confidence_level(score: int) -> str:
    """Human-readable band for a match score."""
    if score >= 75:
        return "High"
    if score >= 45:
        return "Medium"
    return "Low"


def _validate(category: str | None, selected: Iterable[str], absent: Iterable[str]) -> tuple[set, set]:
    if category is not None and category not in SYMPTOMS:
        raise ValueError(f"Unknown category: {category}")
    allowed = SYMPTOMS[category] if category else ALL_SYMPTOMS
    selected, absent = set(selected), set(absent)
    invalid = (selected | absent) - set(allowed)
    if invalid:
        raise ValueError(f"Invalid symptoms for {category or 'all categories'}: {sorted(invalid)}")
    overlap = selected & absent
    if overlap:
        raise ValueError(f"Symptoms cannot be both present and absent: {sorted(overlap)}")
    return selected, absent


def score_rule(rule: dict, selected: set, absent: set) -> dict | None:
    """Score one rule. Returns a result dict, or None when the rule has no support."""
    weights = rule["symptoms"]
    total = sum(weights.values())
    matched = selected & set(weights)
    if not matched:
        return None
    matched_w = sum(weights[s] for s in matched)
    denied = absent & set(weights)
    denied_w = sum(weights[s] for s in denied)
    excl = rule.get("excludes", {})
    hit_excl = selected & set(excl)
    excl_pen = sum(excl[s] for s in hit_excl)
    raw = matched_w - DENIAL_FACTOR * denied_w - excl_pen
    score = round(max(0.0, min(100.0, raw / total * 100)))
    breakdown = []
    for sid, w in sorted(weights.items(), key=lambda kv: -kv[1]):
        status = "present" if sid in matched else "absent" if sid in denied else "unknown"
        effect = w if status == "present" else -DENIAL_FACTOR * w if status == "absent" else 0
        breakdown.append({"symptom_id": sid, "symptom": ALL_SYMPTOMS[sid], "weight": w,
                          "status": status, "effect": effect})
    for sid in sorted(hit_excl):
        breakdown.append({"symptom_id": sid, "symptom": ALL_SYMPTOMS[sid], "weight": -excl[sid],
                          "status": "excludes", "effect": -excl[sid]})
    return {
        "rule_id": rule["id"], "category": rule["category"], "problem": rule["problem"],
        "description": rule["description"], "confidence": score, "level": confidence_level(score),
        "matched": [ALL_SYMPTOMS[s] for s in sorted(matched)], "matched_ids": sorted(matched),
        "missing": [ALL_SYMPTOMS[s] for s in sorted(set(weights) - matched - denied)],
        "contradicted": [ALL_SYMPTOMS[s] for s in sorted(denied)] + [ALL_SYMPTOMS[s] for s in sorted(hit_excl)],
        "solutions": list(rule["solutions"]), "priority": rule["priority"],
        "severity": rule.get("severity", 1), "difficulty": rule.get("difficulty", "Easy"),
        "minutes": rule.get("minutes", 10), "warning": rule.get("warning"),
        **{key: rule[key] for key in ['likelihood', 'os', 'tools_needed', 'prerequisites', 'estimated_cost', 'data_loss_risk', 'when_to_call_technician', 'prevention_tips', 'verification_step', 'related_rules', 'sources'] if key in rule},
        "breakdown": breakdown, "_matched_w": matched_w,
    }


def _rank_key(r: dict) -> tuple:
    return (r["confidence"], r["explains"], r["severity"], PRIORITY_ORDER[r["priority"]], r["_matched_w"])


def diagnose_all(selected_symptoms: Iterable[str], absent_symptoms: Iterable[str] = (),
                 device: str | None = None, category: str | None = None,
                 min_score: int = 1, limit: int | None = None, os: str | None = None) -> list[dict]:
    """Diagnose across every category (or one category) and return ranked results."""
    selected, absent = _validate(category, selected_symptoms, absent_symptoms)
    results = []
    for rule in RULES:
        if category and rule["category"] != category:
            continue
        platform = "Windows" if os and os.startswith("Windows") else os
        if platform and platform not in ("Other / not sure", "Any") and "Any" not in rule.get("os", ["Any"]) and platform not in rule["os"]:
            continue
        devs = rule.get("devices")
        if devs and device and device != "Not sure" and device not in devs:
            continue
        res = score_rule(rule, selected, absent)
        if res is None or res["confidence"] < min_score:
            continue
        res["explains"] = round(len(res["matched_ids"]) / len(selected), 3) if selected else 0
        results.append(res)
    results.sort(key=_rank_key, reverse=True)
    for r in results:
        r.pop("_matched_w", None)
    return results[:limit] if limit else results


def diagnose(category: str, selected_symptoms: list[str], absent_symptoms: Iterable[str] = (),
             device: str | None = None) -> list[dict]:
    """Backward-compatible single-category diagnosis."""
    return diagnose_all(selected_symptoms, absent_symptoms, device=device, category=category)


# ---------------------------------------------------------------- triage
def assess_urgency(results: list[dict], red_flags: Iterable[str] = ()) -> dict:
    """Overall urgency: Critical (red flag) > High > Moderate > Low."""
    flags = [f for f in red_flags if f in RED_FLAGS]
    if flags:
        return {"level": "Critical", "reason": "Safety red flag reported: " + "; ".join(RED_FLAGS[f][0] for f in flags),
                "actions": [RED_FLAGS[f][1] for f in flags]}
    if not results:
        return {"level": "Low", "reason": "No rule matched the reported symptoms.", "actions": []}
    top = results[0]
    if top["severity"] >= 4 and top["confidence"] >= 50:
        return {"level": "High", "reason": f"'{top['problem']}' has severity {top['severity']}/5.", "actions": [top["solutions"][0]]}
    if top["priority"] == "High" or top["severity"] == 3:
        return {"level": "Moderate", "reason": f"'{top['problem']}' should be handled soon.", "actions": [top["solutions"][0]]}
    return {"level": "Low", "reason": "Likely a minor or easily fixable issue.", "actions": [top["solutions"][0]]}


# ------------------------------------------------------ adaptive interview
def suggest_followups(selected: Iterable[str], absent: Iterable[str] = (), skip: Iterable[str] = (),
                      device: str | None = None, limit: int = 3) -> list[dict]:
    """Pick the unanswered symptoms that would best confirm or refute the leading hypotheses."""
    selected, absent, skip = set(selected), set(absent), set(skip)
    leaders = diagnose_all(selected, absent, device=device, limit=5)
    value: dict[str, float] = {}
    reasons: dict[str, list[str]] = {}
    for res in leaders:
        rule = next(r for r in RULES if r["id"] == res["rule_id"])
        total = sum(rule["symptoms"].values())
        for sid, w in rule["symptoms"].items():
            if sid in selected or sid in absent or sid in skip:
                continue
            value[sid] = value.get(sid, 0) + (res["confidence"] / 100) * w / total
            reasons.setdefault(sid, []).append(rule["problem"])
        for sid in rule.get("excludes", {}):
            if sid in selected or sid in absent or sid in skip:
                continue
            value[sid] = value.get(sid, 0) + (res["confidence"] / 100) * 0.5
            reasons.setdefault(sid, []).append(f"(would argue against) {rule['problem']}")
    ranked = sorted(value.items(), key=lambda kv: (-kv[1], kv[0]))[:limit]
    return [{"symptom_id": sid, "label": ALL_SYMPTOMS[sid], "category": SYMPTOM_CATEGORY[sid],
             "gain": round(v, 3), "reason": "Relevant to: " + "; ".join(dict.fromkeys(reasons[sid]))}
            for sid, v in ranked]


# ------------------------------------------------------- free-text helper
_STOP = {"a", "an", "the", "is", "are", "my", "it", "its", "of", "to", "and", "or", "in", "on", "at", "for", "with",
         "does", "do", "not", "no", "i", "me", "when", "from", "by", "this", "that", "has", "have", "been", "very",
         "computer", "pc", "laptop", "only", "all", "after", "will", "wont", "cant", "can", "but", "again", "keeps", "keep",
         "problem", "issue", "working", "works", "work"}
# tokens too common to justify a match on their own
_WEAK = {"turn", "start", "black", "itself", "long", "take", "feel", "case", "stay", "stuck", "image", "time"}
_GENERIC = {"screen", "sound", "drive", "internet", "wi-fi", "startup", "device", "application", "file", "connect"}
_SYNONYMS = {"wifi": "wi-fi", "wireless": "wi-fi", "laggy": "slow", "sluggish": "slow", "lag": "slow", "hang": "freeze",
             "hangs": "freeze", "frozen": "freeze", "freezes": "freeze", "freezing": "freeze", "overheat": "hot",
             "overheating": "hot", "warm": "hot", "heating": "hot", "bsod": "blue", "crash": "crash", "crashes": "crash",
             "crashing": "crash", "speaker": "sound", "speakers": "sound", "audio": "sound", "mike": "microphone",
             "mic": "microphone", "monitor": "screen", "display": "screen", "internet": "internet", "virus": "malware",
             "hacked": "unrecognised", "unknown": "unrecognised", "noisy": "noise", "loud": "loud", "dead": "responding",
             "unresponsive": "responding", "restarts": "restart", "restarting": "restart", "rebooting": "restart",
             "charge": "charge", "charging": "charge", "charges": "charge", "disconnects": "disconnects"}


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9']+(?:-[a-z0-9]+)?", text.lower().replace("’", "'"))
    out = set()
    for w in words:
        w = _SYNONYMS.get(w.replace("'", ""), w)
        if w in _STOP or len(w) < 3:
            continue
        for suffix in ("ing", "ly", "es", "s", "ed"):
            if w.endswith(suffix) and len(w) - len(suffix) >= 4:
                w = w[: -len(suffix)]
                break
        out.add(w)
    return out


def suggest_symptoms_from_text(text: str, limit: int = 6, exclude: Iterable[str] = ()) -> list[dict]:
    """Map a free-text description to the most similar known symptoms (token overlap)."""
    query = _tokens(text)
    if not query:
        return []
    exclude = set(exclude)
    label_tokens = {sid: _tokens(label) for sid, label in ALL_SYMPTOMS.items()}
    doc_freq: dict[str, int] = {}
    for toks in label_tokens.values():
        for t in toks:
            doc_freq[t] = doc_freq.get(t, 0) + 1
    scored = []
    for sid, tokens in label_tokens.items():
        if sid in exclude or not tokens:
            continue
        common = query & tokens
        specific = {t for t in common if t not in _GENERIC}
        if not common:
            continue
        score = len(common) / len(tokens)
        distinctive = any(doc_freq[t] <= 3 and t not in _WEAK for t in specific)
        if not (len(common) >= 2 or (specific and score >= 0.5) or distinctive):
            continue
        scored.append((score + 0.01 * len(common), sid))
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [{"symptom_id": sid, "label": ALL_SYMPTOMS[sid], "category": SYMPTOM_CATEGORY[sid],
             "match": round(min(s, 1.0), 2)} for s, sid in scored[:limit]]


def rule_to_text(rule: dict) -> str:
    """Render a rule as a readable IF-THEN statement."""
    conds = " OR ".join(f'"{ALL_SYMPTOMS[s]}" (w={w})' for s, w in rule["symptoms"].items())
    txt = f'IF {conds}\nTHEN suggest "{rule["problem"]}" [{rule["priority"]} priority, severity {rule.get("severity", 1)}/5]'
    if rule.get("excludes"):
        txt += "\nUNLESS " + " OR ".join(f'"{ALL_SYMPTOMS[s]}"' for s in rule["excludes"])
    return txt
