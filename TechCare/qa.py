"""Quality-assurance helpers: knowledge-base validation, scenario regression, coverage metrics.

Used by the unit tests and by the in-app 'Quality & Testing' page.
"""
from __future__ import annotations

import json
import os
import unittest
from collections import Counter

from inference_engine import diagnose_all
from knowledge_base import ALL_SYMPTOMS, CATEGORIES, RULES, SYMPTOMS

HERE = os.path.dirname(os.path.abspath(__file__))
SCENARIO_FILE = os.path.join(HERE, "tests", "scenarios.json")
REQUIRED_FIELDS = ("id", "category", "problem", "description", "symptoms", "solutions", "priority",
                   "severity", "difficulty", "minutes")


def validate_knowledge_base() -> list[str]:
    """Return a list of human-readable problems (empty list means the KB is consistent)."""
    issues: list[str] = []
    ids = [r["id"] for r in RULES]
    for rid, n in Counter(ids).items():
        if n > 1:
            issues.append(f"Duplicate rule id {rid}")
    seen: dict[str, str] = {}
    for cat, group in SYMPTOMS.items():
        for sid in group:
            if sid in seen:
                issues.append(f"Symptom id '{sid}' used in both {seen[sid]} and {cat}")
            seen[sid] = cat
    for r in RULES:
        for f in REQUIRED_FIELDS:
            if f not in r:
                issues.append(f"{r.get('id', '?')}: missing field '{f}'")
        if r.get("category") not in CATEGORIES:
            issues.append(f"{r['id']}: unknown category {r.get('category')}")
        for sid, w in {**r.get("symptoms", {}), **r.get("excludes", {})}.items():
            if sid not in ALL_SYMPTOMS:
                issues.append(f"{r['id']}: unknown symptom '{sid}'")
            if not isinstance(w, int) or w <= 0:
                issues.append(f"{r['id']}: weight for '{sid}' must be a positive integer")
        if set(r.get("symptoms", {})) & set(r.get("excludes", {})):
            issues.append(f"{r['id']}: a symptom is both supporting and excluding")
        if r.get("priority") not in ("High", "Medium", "Low"):
            issues.append(f"{r['id']}: invalid priority")
        if r.get("difficulty") not in ("Easy", "Moderate", "Technician"):
            issues.append(f"{r['id']}: invalid difficulty")
        if not 1 <= r.get("severity", 0) <= 5:
            issues.append(f"{r['id']}: severity must be 1-5")
        if len(r.get("solutions", [])) < 3:
            issues.append(f"{r['id']}: provide at least 3 solutions")
    for r in RULES:
        for key, allowed in {"likelihood": {"Common", "Occasional", "Rare"}, "estimated_cost": {"Free", "Low", "Medium", "High"}, "data_loss_risk": {"None", "Low", "High"}}.items():
            if r.get(key) not in allowed:
                issues.append(f"{r['id']}: invalid {key}")
        if not set(r.get('os', [])) <= {'Any', 'Windows', 'macOS', 'Linux'} or not r.get('os'):
            issues.append(f"{r['id']}: invalid OS")
        if not set(r.get('related_rules', [])) <= set(ids):
            issues.append(f"{r['id']}: unknown related rule")
        if 3 not in r['symptoms'].values() or any(w not in (1,2,3) for w in r['symptoms'].values()):
            issues.append(f"{r['id']}: invalid defining weights")
    if len({r['problem'].casefold() for r in RULES}) != len(RULES):
        issues.append('Duplicate rule titles')
    prefixes: dict[str, set] = {}
    for r in RULES:
        prefixes.setdefault(r["category"], set()).add(r["id"].split("-")[0])
    for cat, pre in prefixes.items():
        if len(pre) > 1:
            issues.append(f"{cat}: rules use several id prefixes {sorted(pre)}")
    flat = [next(iter(p)) for p in prefixes.values() if len(p) == 1]
    if len(flat) != len(set(flat)):
        issues.append("Two categories share the same rule-id prefix")
    return issues


def coverage_report() -> dict:
    """How well the knowledge base covers its own symptoms and categories."""
    used = {s for r in RULES for s in list(r["symptoms"]) + list(r.get("excludes", {}))}
    return {
        "rules": len(RULES), "symptoms": len(ALL_SYMPTOMS), "categories": len(CATEGORIES),
        "unused_symptoms": sorted(set(ALL_SYMPTOMS) - used),
        "rules_per_category": dict(Counter(r["category"] for r in RULES)),
        "symptoms_per_category": {c: len(v) for c, v in SYMPTOMS.items()},
        "single_symptom_rules": sorted(r["id"] for r in RULES if len(r["symptoms"]) == 1),
    }


def load_scenarios(path: str = SCENARIO_FILE) -> list[dict]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run_scenarios(path: str = SCENARIO_FILE) -> list[dict]:
    """Run every regression scenario; each row has passed=True/False."""
    rows = []
    for sc in load_scenarios(path):
        res = diagnose_all(sc["symptoms"], sc.get("absent", []), device=sc.get("device"))
        top = res[0]["rule_id"] if res else None
        ok = top == sc["expected_top"] if sc.get("expected_top") else not res
        if ok and sc.get("min_score") is not None:
            ok = bool(res) and res[0]["confidence"] >= sc["min_score"]
        rows.append({"name": sc["name"], "expected": sc.get("expected_top"), "actual": top,
                     "score": res[0]["confidence"] if res else None, "passed": ok})
    return rows


def run_unit_tests(include_ui: bool = False) -> dict:
    """Run the unittest suite programmatically and return a summary (used by the app)."""
    import io
    import sys
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    tests_dir = os.path.join(HERE, "tests")
    for path in (HERE, tests_dir):
        if path not in sys.path:
            sys.path.insert(0, path)
    for name in sorted(os.listdir(tests_dir)):
        if name.startswith("test_") and name.endswith(".py"):
            if name == "test_app_ui.py" and not include_ui:
                continue
            suite.addTests(loader.discover(tests_dir, pattern=name, top_level_dir=tests_dir))
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=1).run(suite)
    return {"ran": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
            "skipped": len(result.skipped), "ok": result.wasSuccessful(), "output": stream.getvalue(),
            "details": [str(t[0]) + "\n" + t[1] for t in result.failures + result.errors]}
