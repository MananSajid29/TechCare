"""Export a diagnosis entry as text, HTML, JSON or CSV."""
from __future__ import annotations

import csv
import html
import io
import json
from datetime import datetime

from knowledge_base import ALL_SYMPTOMS, RED_FLAGS

DISCLAIMER = ("TechCare is an educational prototype giving preliminary guidance. Match scores are rule-match "
              "indicators, not statistical probabilities. Stop using a device that shows smoke, burning smell, "
              "liquid damage, a swollen battery or exposed wiring, and seek qualified service.")


DETAIL_FIELDS = ['likelihood', 'os', 'tools_needed', 'prerequisites', 'estimated_cost', 'data_loss_risk', 'when_to_call_technician', 'prevention_tips', 'verification_step', 'related_rules', 'sources']

def _header(entry: dict) -> dict:
    return {
        "created_at": entry.get("created_at") or datetime.now().isoformat(timespec="seconds"),
        "device": entry.get("device") or "Not sure", "os": entry.get("os") or "Not sure",
        "symptoms": [ALL_SYMPTOMS.get(s, s) for s in entry.get("symptoms", [])],
        "absent": [ALL_SYMPTOMS.get(s, s) for s in entry.get("absent", [])],
        "red_flags": [RED_FLAGS[f][0] for f in entry.get("red_flags", []) if f in RED_FLAGS],
    }


def build_text_report(entry: dict, max_results: int = 5) -> str:
    h = _header(entry)
    urg = entry.get("urgency") or {}
    lines = ["TECHCARE DIAGNOSIS REPORT", "=" * 26, f"Date: {h['created_at']}", f"Device: {h['device']} | OS: {h['os']}"]
    if urg:
        lines.append(f"Urgency: {urg.get('level')} - {urg.get('reason')}")
    if h["red_flags"]:
        lines += ["", "SAFETY RED FLAGS:"] + [f"  ! {x}" for x in h["red_flags"]]
    lines += ["", "Reported symptoms:"] + [f"  - {x}" for x in h["symptoms"]]
    if h["absent"]:
        lines += ["Confirmed NOT present:"] + [f"  - {x}" for x in h["absent"]]
    if entry.get("details"):
        lines += ["", f"Notes: {entry['details']}"]
    results = entry.get("results", [])[:max_results]
    lines += ["", "RANKED POSSIBLE CAUSES", "-" * 22]
    if not results:
        lines.append("No matching rule found. Select more symptoms or consult a technician.")
    for i, r in enumerate(results, 1):
        lines += ["", f"{i}. {r['problem']}  [{r['confidence']}% match - {r['level']}]",
                  f"   Priority {r['priority']} | Severity {r['severity']}/5 | "
                  f"{r['difficulty']} | ~{r['minutes']} min", f"   {r['description']}", "   Evidence:"]
        lines += [f"     + {m}" for m in r["matched"]]
        if r.get("contradicted"):
            lines += [f"     x {m}" for m in r["contradicted"]]
        lines.append("   Recommended actions:")
        if urg.get("level") == "Critical":
            lines.append("     Deferred until qualified service clears the safety hazard.")
        else:
            lines += [f"     {n}. {s}" for n, s in enumerate(r["solutions"], 1)]
            for key in ("estimated_cost", "data_loss_risk", "verification_step", "when_to_call_technician"):
                if r.get(key):
                    lines.append(f"   {key.replace('_', ' ').capitalize()}: {r[key]}")
            from support_resources import resources_for
            for label, url in resources_for(r, h["os"]):
                lines.append(f"   {label}: {url}")
        if r.get("warning"):
            lines.append(f"   WARNING: {r['warning']}")
    lines += ["", DISCLAIMER]
    return "\n".join(lines)


def build_json_report(entry: dict) -> str:
    payload = dict(entry)
    payload.update(_header(entry))
    return json.dumps(payload, indent=2, ensure_ascii=False)


def build_csv_report(entry: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["rank", "rule_id", "problem", "category", "match_percent", "level", "priority", "severity",
                "difficulty", "minutes", "matched_symptoms"] + DETAIL_FIELDS)
    for i, r in enumerate(entry.get("results", []), 1):
        w.writerow([i, r["rule_id"], r["problem"], r.get("category", ""), r["confidence"], r["level"], r["priority"],
                    r["severity"], r["difficulty"], r["minutes"], "; ".join(r["matched"])] + [r.get(key, "") for key in DETAIL_FIELDS])
    return buf.getvalue()


def build_html_report(entry: dict, max_results: int = 5) -> str:
    e = html.escape
    h = _header(entry)
    urg = entry.get("urgency") or {}
    colors = {"Critical": "#b00020", "High": "#d9480f", "Moderate": "#e8a200", "Low": "#2b8a3e"}
    parts = ["<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>TechCare Report</title><style>",
             "body{font-family:Segoe UI,Arial,sans-serif;max-width:860px;margin:30px auto;color:#1c2b36;padding:0 16px}",
             ".hero{background:linear-gradient(120deg,#102a43,#236b8e);color:#fff;padding:20px;border-radius:12px}",
             ".card{border:1px solid #d5dde3;border-radius:10px;padding:14px;margin:14px 0}",
             ".bar{background:#e6edf2;border-radius:6px;height:10px}.bar>i{display:block;height:10px;border-radius:6px;background:#236b8e}",
             ".tag{display:inline-block;background:#eef3f7;border-radius:12px;padding:2px 9px;margin-right:6px;font-size:12px}",
             ".warn{background:#fff4e5;border-left:4px solid #e8a200;padding:8px;margin-top:8px}</style></head><body>",
             f"<div class='hero'><h1>TechCare Diagnosis Report</h1><div>{e(h['created_at'])} · {e(h['device'])} · {e(h['os'])}</div></div>"]
    if urg:
        c = colors.get(urg.get("level"), "#555")
        parts.append(f"<p><b style='color:{c}'>Urgency: {e(str(urg.get('level')))}</b> — {e(str(urg.get('reason')))}</p>")
    if h["red_flags"]:
        parts.append("<div class='warn'><b>Safety red flags:</b> " + e("; ".join(h["red_flags"])) + "</div>")
    parts.append("<h3>Reported symptoms</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in h["symptoms"]) + "</ul>")
    if entry.get("details"):
        parts.append(f"<p><b>Notes:</b> {e(entry['details'])}</p>")
    parts.append("<h2>Ranked possible causes</h2>")
    results = entry.get("results", [])[:max_results]
    if not results:
        parts.append("<p>No matching rule found.</p>")
    for i, r in enumerate(results, 1):
        parts.append(f"<div class='card'><h3>{i}. {e(r['problem'])} — {r['confidence']}%</h3>"
                     f"<div class='bar'><i style='width:{r['confidence']}%'></i></div><p>{e(r['description'])}</p>"
                     f"<span class='tag'>Priority {e(r['priority'])}</span><span class='tag'>Severity {r['severity']}/5</span>"
                     f"<span class='tag'>{e(r['difficulty'])}</span><span class='tag'>~{r['minutes']} min</span>"
                     "<p><b>Evidence:</b> " + e(", ".join(r["matched"])) + "</p><ol>"
                     + "".join(f"<li>{e(s)}</li>" for s in r["solutions"]) + "</ol>"
                     + "".join(f"<p><b>{e(key)}</b>: {e(str(r.get(key, '—')))}</p>" for key in DETAIL_FIELDS)
                     + (f"<div class='warn'>{e(r['warning'])}</div>" if r.get("warning") else "") + "</div>")
    parts.append(f"<p><small>{e(DISCLAIMER)}</small></p></body></html>")
    return "".join(parts)
