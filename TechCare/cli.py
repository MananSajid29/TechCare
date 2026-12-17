"""Command-line interface for TechCare (no Streamlit needed).

Examples
--------
python cli.py --list-symptoms --category Network
python cli.py --symptoms no_internet,all_devices --device Laptop --top 3
python cli.py --symptoms mic --format json
python cli.py --interactive
"""
from __future__ import annotations

import argparse
import json
import sys

from inference_engine import assess_urgency, diagnose_all, suggest_followups
from knowledge_base import ALL_SYMPTOMS, CATEGORIES, DEVICE_TYPES, SYMPTOMS
from report import build_text_report


def _split(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def interactive(device: str, out=sys.stdout, inp=input) -> dict:
    """Terminal interview: choose a category, tick symptoms, answer follow-up questions."""
    print("TechCare interactive diagnosis. Categories:", file=out)
    for i, c in enumerate(CATEGORIES, 1):
        print(f"  {i}. {c}", file=out)
    cat = CATEGORIES[int(inp("Choose category number: ")) - 1]
    ids = list(SYMPTOMS[cat])
    for i, sid in enumerate(ids, 1):
        print(f"  {i}. {ALL_SYMPTOMS[sid]}", file=out)
    picks = _split(inp("Symptom numbers (comma separated): "))
    selected = [ids[int(p) - 1] for p in picks]
    absent: list[str] = []
    asked: set[str] = set()
    for _ in range(3):
        qs = suggest_followups(selected, absent, skip=asked, device=device, limit=1)
        if not qs:
            break
        q = qs[0]
        asked.add(q["symptom_id"])
        ans = inp(f"{q['label']}? [y/n/skip]: ").strip().lower()
        if ans.startswith("y"):
            selected.append(q["symptom_id"])
        elif ans.startswith("n"):
            absent.append(q["symptom_id"])
    return {"symptoms": selected, "absent": absent}


def main(argv: list[str] | None = None, out=sys.stdout) -> int:
    ap = argparse.ArgumentParser(description="TechCare expert system (CLI)")
    ap.add_argument("--symptoms", help="comma-separated symptom ids")
    ap.add_argument("--absent", default="", help="comma-separated symptom ids confirmed NOT present")
    ap.add_argument("--device", default="Not sure", choices=DEVICE_TYPES)
    ap.add_argument("--top", type=int, default=3, help="number of causes to show")
    ap.add_argument("--format", choices=["text", "json"], default="text")
    ap.add_argument("--list-symptoms", action="store_true")
    ap.add_argument("--category", choices=CATEGORIES)
    ap.add_argument("--interactive", action="store_true")
    args = ap.parse_args(argv)

    if args.list_symptoms:
        for cat, group in SYMPTOMS.items():
            if args.category and cat != args.category:
                continue
            print(f"[{cat}]", file=out)
            for sid, label in group.items():
                print(f"  {sid:<16} {label}", file=out)
        return 0
    if args.interactive:
        data = interactive(args.device, out)
        selected, absent = data["symptoms"], data["absent"]
    elif args.symptoms:
        selected, absent = _split(args.symptoms), _split(args.absent)
    else:
        ap.print_usage(out)
        return 2
    try:
        results = diagnose_all(selected, absent, device=args.device)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    entry = {"device": args.device, "symptoms": selected, "absent": absent, "red_flags": [],
             "results": results, "urgency": assess_urgency(results, [])}
    if args.format == "json":
        print(json.dumps(entry, indent=2, ensure_ascii=False), file=out)
    else:
        print(build_text_report(entry, max_results=args.top), file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
