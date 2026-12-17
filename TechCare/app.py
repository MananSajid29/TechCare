"""TechCare - interactive Streamlit front-end for the computer-troubleshooting expert system."""
from __future__ import annotations

import random
from html import escape
from datetime import datetime

import pandas as pd
import streamlit as st

import qa
from inference_engine import (assess_urgency, diagnose_all, rule_to_text, score_rule, suggest_followups,
                              suggest_symptoms_from_text)
from knowledge_base import (ALL_SYMPTOMS, CATEGORY_INFO, CATEGORIES, DEVICE_TYPES, OPERATING_SYSTEMS, RED_FLAGS,
                            RULES, SCENARIOS, SYMPTOMS)
from professional_report import build_pdf_report, build_service_html
from support_resources import resources_for, DRIVER_GUIDANCE
from report import build_csv_report, build_html_report, build_json_report, build_text_report
from storage import Storage

VERSION = "3.2"
PAGES = ["🏠 Dashboard", "🩺 Diagnose", "📚 Knowledge Base", "🎓 How It Works", "📜 History", "📊 Analytics",
         "🧪 Quality & Testing"]
STEPS = ["Device & safety", "Symptoms", "Refine", "Report"]
ANSWER_LABELS = {"yes": "Yes", "no": "No", "unsure": "Not sure"}
URGENCY_COLORS = {"Critical": "#b00020", "High": "#d9480f", "Moderate": "#e8a200", "Low": "#2b8a3e"}

st.set_page_config(page_title="TechCare Expert System", page_icon="🛠️", layout="wide")
from ui_theme import inject_theme
inject_theme(st.session_state.get("theme_dark", False))


@st.cache_resource
def get_storage() -> Storage:
    return Storage()


db = get_storage()


# ------------------------------------------------------------------ state
def init_state() -> None:
    ss = st.session_state
    defaults = {"step": 1, "device": "Not sure", "os_name": OPERATING_SYSTEMS[0], "sel": set(), "flags": set(),
                "answers": {}, "fu_order": [], "fu_reason": {}, "details": "", "other_symptoms": "", "report": None, "saved_id": None,
                "feedback": {}, "cat_view": CATEGORIES[0], "qa_unit": None, "qa_scen": None, "qa_kb": None}
    for k, v in defaults.items():
        ss.setdefault(k, v)
    ss.setdefault("page", PAGES[0])


def reset_wizard() -> None:
    ss = st.session_state
    ss.update(step=1, sel=set(), flags=set(), answers={}, fu_order=[], fu_reason={}, details="", other_symptoms="", report=None,
              saved_id=None, feedback={})
    for k in [k for k in ss if str(k).startswith(("cb_", "rf_cb_", "fu_", "w_details", "step_", "free_text", "w_other_symptoms", "w_cat_view"))]:
        del ss[k]


def goto(page: str, step: int | None = None) -> None:
    st.session_state.page = page
    if step:
        st.session_state.step = step


def start_category(cat: str) -> None:
    reset_wizard()
    st.session_state.cat_view = cat
    goto(PAGES[1], 2)


def load_scenario(symptoms: list[str], step: int = 3) -> None:
    reset_wizard()
    st.session_state.sel = set(symptoms)
    goto(PAGES[1], step)


def inputs() -> tuple[list[str], list[str]]:
    ss = st.session_state
    selected = sorted(ss.sel)
    absent = sorted(s for s, a in ss.answers.items() if a == "no" and s not in ss.sel)
    return selected, absent


def toggle_symptom(sid: str) -> None:
    ss = st.session_state
    if ss[f"cb_{sid}"]:
        ss.sel.add(sid)
        ss.answers.pop(sid, None)
    else:
        ss.sel.discard(sid)


def clear_selection() -> None:
    ss = st.session_state
    ss.sel.clear()
    for k in [k for k in ss if str(k).startswith("cb_")]:
        del ss[k]


def hydrate(row: dict) -> dict:
    """Turn a stored history row into a full report entry (urgency is recomputed)."""
    entry = dict(row)
    entry["urgency"] = assess_urgency(row["results"], row.get("red_flags", []))
    return entry


def toggle_flag(fid: str) -> None:
    ss = st.session_state
    (ss.flags.add if ss[f"rf_cb_{fid}"] else ss.flags.discard)(fid)


def add_symptom(sid: str) -> None:
    st.session_state.sel.add(sid)
    st.session_state.answers.pop(sid, None)


def answer_followup(sid: str) -> None:
    ss = st.session_state
    code = {v: k for k, v in ANSWER_LABELS.items()}[ss[f"fu_{sid}"]]
    ss.answers[sid] = code
    if code == "yes":
        ss.sel.add(sid)
    elif code == "no":
        ss.sel.discard(sid)


def persist_select(label: str, options: list, key: str, **kw):
    cur = st.session_state[key]
    idx = options.index(cur) if cur in options else 0
    wkey = f"w_{key}"
    return st.selectbox(label, options, index=idx, key=wkey,
                        on_change=lambda: st.session_state.__setitem__(key, st.session_state[wkey]), **kw)


# --------------------------------------------------------------- components
def badge(text: str, color: str) -> str:
    return f"<span class='badge' style='background:{color}'>{escape(text)}</span>"


def hero(title: str, subtitle: str) -> None:
    st.markdown(f"<div class='hero'><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>", unsafe_allow_html=True)


def stepper(current: int) -> None:
    html = ""
    for i, name in enumerate(STEPS, 1):
        cls = "active" if i == current else "done" if i < current else ""
        html += f"<span class='step {cls}'>{i}. {name}</span>"
    st.markdown(html, unsafe_allow_html=True)
    st.progress((current - 1) / (len(STEPS) - 1))


def live_preview() -> None:
    ss = st.session_state
    selected, absent = inputs()
    st.markdown("##### Preliminary findings")
    if not selected:
        st.caption("Select symptoms to see the leading hypotheses update instantly.")
        return
    for r in diagnose_all(selected, absent, device=ss.device, os=ss.get("os_name"), min_score=ss.set_min_score, limit=3):
        st.markdown(f"**{r['problem']}**")
        st.progress(r["confidence"] / 100, text=f"{r['confidence']}% · {r['level']}")


def next_back(back: int | None, nxt: int | None, next_label: str = "Next →", on_next=None) -> bool:
    c1, c2 = st.columns(2)
    if back and c1.button("← Back", key=f"back_{back}"):
        st.session_state.step = back
        st.rerun()
    if nxt and c2.button(next_label, type="primary", key=f"next_{nxt}"):
        return True
    return False


# ------------------------------------------------------------ diagnose steps
def step_device() -> None:
    ss = st.session_state
    left, right = st.columns([3, 1])
    with left:
        c1, c2 = st.columns(2)
        with c1:
            persist_select("Device type", DEVICE_TYPES, "device")
        with c2:
            persist_select("Operating system", OPERATING_SYSTEMS, "os_name")
        st.text_area("Notes (optional) - when did it start? what changed?", value=ss.details, key="w_details",
                     on_change=lambda: ss.__setitem__("details", ss.w_details))
    with right:
        with st.container(border=True):
            st.markdown("##### ⚠️ Safety check")
            st.caption("Tick anything that applies right now.")
            for fid, (label, _) in RED_FLAGS.items():
                key = f"rf_cb_{fid}"
                ss[key] = fid in ss.flags
                st.checkbox(label, key=key, on_change=toggle_flag, args=(fid,))
    if ss.flags:
        st.error("**Safety alert.** " + " ".join(RED_FLAGS[f][1] for f in sorted(ss.flags)))
    if next_back(None, 2, "Choose symptoms →"):
        ss.step = 2
        st.rerun()


def step_symptoms() -> None:
    ss = st.session_state
    left, right = st.columns([3, 1])
    with left:
        st.text_input("Describe the observed problem", key="free_text",
                      placeholder="e.g. my laptop gets very hot and shuts down")
        for s in suggest_symptoms_from_text(ss.get("free_text", ""), exclude=ss.sel):
            st.button(f"➕ {s['label']}  ({s['category']})", key=f"sugg_{s['symptom_id']}", on_click=add_symptom,
                      args=(s["symptom_id"],))
        c1, c2 = st.columns([3, 2])
        demo = c1.selectbox("Example diagnostic case", ["-"] + list(SCENARIOS), key="demo_pick")
        if c2.button("Load", key="demo_load") and demo != "-":
            ss.sel = set(SCENARIOS[demo])
            for k in [k for k in ss if str(k).startswith("cb_")]:
                del ss[k]
            st.rerun()
        persist_select("Category", CATEGORIES + ["Other / Not listed"], "cat_view",
                 format_func=lambda c: f"{CATEGORY_INFO[c]['icon']} {c}" if c in CATEGORY_INFO else "Other / Not listed")
        if ss.cat_view == "Other / Not listed":
            st.info("Describe an unlisted symptom. TechCare will preserve it in your report and suggest known symptoms for you to confirm.")
            ss.w_other_symptoms = ss.other_symptoms
            st.text_area("Other symptoms", key="w_other_symptoms", placeholder="Describe what happens, including any error message…", on_change=lambda: ss.__setitem__("other_symptoms", ss.w_other_symptoms))
            for suggestion in suggest_symptoms_from_text(ss.other_symptoms, exclude=ss.sel):
                st.button("Add: " + suggestion["label"], key="other_" + suggestion["symptom_id"], on_click=add_symptom, args=(suggestion["symptom_id"],))
            st.caption("Unlisted text alone is not scored as diagnostic evidence.")
        else:
            st.caption(CATEGORY_INFO[ss.cat_view]["blurb"])
            query = st.text_input("Search symptoms across all categories", key="symptom_filter").strip().casefold()
            show_all = st.checkbox("Show symptoms from every category", key="all_categories")
            groups = CATEGORIES if show_all or query else [ss.cat_view]
            def change_category_selection(add):
                group = set(SYMPTOMS[ss.cat_view])
                ss.sel = ss.sel | group if add else ss.sel - group
                if add:
                    for sid in group:
                        ss.answers.pop(sid, None)
                st.toast("Selection updated")
            x, y = st.columns(2)
            x.button("Select all in category", on_click=change_category_selection, args=(True,))
            y.button("Clear category", on_click=change_category_selection, args=(False,))
            found = 0
            for cat in groups:
                matches = [sid for sid in SYMPTOMS[cat] if query in ALL_SYMPTOMS[sid].casefold()]
                if not matches:
                    continue
                found += len(matches)
                with st.expander(f"{cat} — {len(matches)} observations", expanded=True):
                    for sid in matches:
                        key = f"cb_{sid}"
                        ss[key] = sid in ss.sel
                        st.checkbox(ALL_SYMPTOMS[sid], key=key, on_change=toggle_symptom, args=(sid,))
            if not found:
                st.info("No matching observation. Use Other / Not listed to record it.")
        if ss.cat_view != "Other / Not listed":
            with st.expander("Additional observations / Other", expanded=bool(ss.other_symptoms)):
                ss.w_other_symptoms = ss.other_symptoms
                st.text_area("Describe any unlisted symptoms", key="w_other_symptoms", on_change=lambda: ss.__setitem__("other_symptoms", ss.w_other_symptoms))
                st.caption("Recorded in the report; not scored unless confirmed as a known symptom.")
    with right:
        with st.expander("Selected symptoms", expanded=True):
            st.markdown(f"##### Recorded evidence ({len(ss.sel)})")
            if ss.sel:
                st.markdown("".join(f"<span class='chip'>{ALL_SYMPTOMS[s]}</span>" for s in sorted(ss.sel)),
                            unsafe_allow_html=True)
                st.button("Clear all", key="clear_sel", on_click=clear_selection)
            else:
                st.caption("Nothing selected yet. You can pick symptoms from any category.")
        if ss.other_symptoms.strip():
            st.caption("Additional symptoms recorded:")
            st.text(ss.other_symptoms)
        live_preview()
    if next_back(1, 3, "Review evidence →"):
        if not ss.sel and not ss.flags and not ss.other_symptoms.strip():
            st.warning("Select a symptom, enter an unlisted symptom, or select a safety flag to continue.")
        else:
            ss.step = 3
            st.rerun()


def step_refine() -> None:
    ss = st.session_state
    selected, absent = inputs()
    answered = set(ss.answers)
    pending = [q for q in ss.fu_order if q not in answered]
    if len(pending) < 3:
        for q in suggest_followups(selected, absent, skip=answered | set(ss.fu_order), device=ss.device,
                                   limit=3 - len(pending)):
            ss.fu_order.append(q["symptom_id"])
            ss.fu_reason[q["symptom_id"]] = q["reason"]
    left, right = st.columns([3, 1])
    with left:
        st.markdown("##### Differential assessment: confirm or rule out additional findings")
        if not ss.fu_order:
            st.info("No further questions are needed for this set of symptoms.")
        for sid in ss.fu_order:
            key = f"fu_{sid}"
            if sid in ss.answers:
                ss[key] = ANSWER_LABELS[ss.answers[sid]]
            with st.container(border=True):
                st.markdown(f"**{ALL_SYMPTOMS[sid]}?**")
                st.caption(ss.fu_reason.get(sid, ""))
                st.radio("Answer", list(ANSWER_LABELS.values()), index=None, key=key, horizontal=True,
                         label_visibility="collapsed", on_change=answer_followup, args=(sid,))
    with right:
        live_preview()
    if next_back(2, 4, "Generate diagnostic report →"):
        generate_report()
        ss.step = 4
        st.rerun()


def generate_report() -> None:
    ss = st.session_state
    selected, absent = inputs()
    results = diagnose_all(selected, absent, device=ss.device, os=ss.get("os_name"), min_score=ss.set_min_score)
    flags = sorted(ss.flags)
    entry = {"created_at": datetime.now().isoformat(timespec="seconds"), "device": ss.device, "os": ss.os_name,
             "details": "\n\n".join(filter(None, [ss.details, "Unlisted symptoms: " + ss.other_symptoms.strip() if ss.other_symptoms.strip() else ""])), "symptoms": selected, "absent": absent, "red_flags": flags, "results": results,
             "urgency": assess_urgency(results, flags)}
    if ss.saved_id:
        db.delete(ss.saved_id)
    ss.saved_id = db.save_diagnosis(entry)
    entry["id"] = ss.saved_id
    ss.report = entry
    ss.feedback = {}


def give_feedback(rule_id: str, helpful: bool) -> None:
    ss = st.session_state
    db.add_feedback(ss.saved_id, rule_id, helpful)
    ss.feedback[rule_id] = helpful


def render_report(entry: dict, interactive: bool = True) -> None:
    ss = st.session_state
    urg, results = entry["urgency"], entry["results"]
    banner = {"Critical": st.error, "High": st.warning, "Moderate": st.info, "Low": st.success}[urg["level"]]
    banner(f"**Urgency: {urg['level']}** — {urg['reason']}" + ("  \n" + "  \n".join(urg["actions"]) if urg["actions"] else ""))
    st.markdown("#### Executive assessment")
    st.caption("Preliminary findings based on recorded evidence; not a confirmed repair diagnosis.")
    st.write(results[0]["problem"] if results else "Insufficient evidence")
    m2, m3, m4 = st.columns(3)
    m2.metric("Rule match", f"{results[0]['confidence']}%" if results else "—")
    m3.metric("Causes found", len(results))
    m4.metric("Symptoms used", len(entry["symptoms"]))
    if entry.get("details"):
        with st.expander("Your recorded notes", expanded=True):
            st.text(entry["details"])
    if not results:
        st.warning("No matching rule was found. Select more symptoms or consult a technician.")
    else:
        df = pd.DataFrame({"Match %": [r["confidence"] for r in results[:8]]},
                          index=[f"{r['rule_id']} {r['problem']}" for r in results[:8]])
        with st.expander("Compare candidate match scores"):
            st.dataframe(df)
    top_n = ss.set_top_n
    for n, r in enumerate(results[:top_n], 1):
        with st.container(border=True):
            a, b = st.columns([4, 1])
            a.subheader(f"{n}. {r['problem']}")
            a.markdown(badge(f"Priority {r['priority']}", URGENCY_COLORS["High" if r["priority"] == "High" else "Moderate" if r["priority"] == "Medium" else "Low"])
                       + badge(f"Severity {r['severity']}/5", "#5f3dc4") + badge(r["difficulty"], "#1971c2")
                       + badge(f"~{r['minutes']} min", "#495057"), unsafe_allow_html=True)
            a.write(r["description"])
            b.markdown(f'<div class="score-ring" style="--score:{float(r["confidence"]):.1f}%"><span>{float(r["confidence"]):g}%</span></div>', unsafe_allow_html=True)
            b.caption("Rule match · " + r["level"])
            st.progress(r["confidence"] / 100)
            if r.get("warning"):
                st.warning(r["warning"])
            e1, e2, e3 = st.columns(3)
            e1.markdown("**✓ Matching evidence**")
            for m in r["matched"]:
                e1.write("✓ " + m)
            e2.markdown("**○ Still to confirm**")
            for m in r["missing"] or ["—"]:
                e2.write("○ " + m)
            e3.markdown("**✗ Argues against**")
            for m in r["contradicted"] or ["—"]:
                e3.write("✗ " + m)
            st.markdown("**Recommended troubleshooting procedure** — record completed checks")
            done = 0
            for i, s in enumerate(r["solutions"] if urg["level"] != "Critical" else [], 1):
                done += st.checkbox(f"{i}. {s}", key=f"step_{entry.get('created_at')}_{r['rule_id']}_{i}", disabled=not interactive)
            if urg["level"] == "Critical":
                st.error("Troubleshooting deferred until qualified service clears the safety hazard.")
            else:
                st.progress(done / len(r["solutions"]), text=f"{done}/{len(r['solutions'])} steps tried")
            if urg["level"] != "Critical":
                links = resources_for(r, entry.get("os", ""))
                if links:
                    with st.expander("Official driver and device support", expanded=True):
                        st.caption(DRIVER_GUIDANCE if "Windows" in entry.get("os", "") else "Use the supported update method for your operating system and exact device model.")
                        for label, url in links:
                            st.markdown(f"- [{label}]({url})")
            with st.expander("More details"):
                for field in ['likelihood', 'os', 'tools_needed', 'prerequisites', 'estimated_cost', 'data_loss_risk', 'when_to_call_technician', 'prevention_tips', 'verification_step', 'related_rules', 'sources']:
                    st.write(field.replace("_", " ").title() + ":", r.get(field, "—"))
                for related in r.get("related_rules", []):
                    def inspect_rule(rid):
                        ss.kb_rule = rid
                        ss.page = PAGES[2]
                    st.button("Inspect " + related, key=f"related_{r['rule_id']}_{related}", on_click=inspect_rule, args=(related,))
            if ss.get("set_breakdown", True):
                with st.expander("Why this score?"):
                    st.dataframe(pd.DataFrame(r["breakdown"])[["symptom", "weight", "status", "effect"]], hide_index=True)
            if interactive and ss.saved_id:
                if r["rule_id"] in ss.feedback:
                    st.caption("Thanks for your feedback! " + ("👍" if ss.feedback[r["rule_id"]] else "👎"))
                else:
                    f1, f2 = st.columns(2)
                    f1.button("👍 Helpful", key=f"up_{r['rule_id']}", on_click=give_feedback, args=(r["rule_id"], True))
                    f2.button("👎 Not helpful", key=f"down_{r['rule_id']}", on_click=give_feedback, args=(r["rule_id"], False))
    if len(results) > top_n:
        with st.expander(f"Other possible causes ({len(results) - top_n})"):
            st.dataframe(pd.DataFrame([{"Rule": r["rule_id"], "Problem": r["problem"], "Match %": r["confidence"],
                                        "Priority": r["priority"]} for r in results[top_n:]]), hide_index=True)
    st.markdown("##### ⬇️ Export")
    stamp = (entry.get("created_at") or "report").replace(":", "-")
    st.download_button("Download professional PDF report", build_pdf_report(entry, top_n), f"techcare_{stamp}.pdf", "application/pdf", key="dl_pdf", type="primary")
    d1, d2, d3, d4 = st.columns(2) + st.columns(2)
    d1.download_button("Text report", build_text_report(entry, top_n), f"techcare_{stamp}.txt", "text/plain", key="dl_txt")
    d2.download_button("HTML report", build_service_html(entry, top_n), f"techcare_{stamp}.html", "text/html", key="dl_html")
    d3.download_button("JSON data (technical export)", build_json_report(entry), f"techcare_{stamp}.json", "application/json", key="dl_json")
    d4.download_button("CSV data (technical export)", build_csv_report(entry), f"techcare_{stamp}.csv", "text/csv", key="dl_csv")
    st.caption("A match score is not a guaranteed probability. Stop using a device if you notice smoke, burning smell, "
               "liquid damage, a swollen battery, or exposed wiring; seek qualified service.")


def step_report() -> None:
    ss = st.session_state
    if not ss.report:
        st.info("Generate a report first.")
    else:
        render_report(ss.report)
    c1, c2 = st.columns(2)
    c1.button("✏️ Edit symptoms", key="edit_sym", on_click=goto, args=(PAGES[1], 2))
    c2.button("🆕 New diagnosis", key="new_diag", type="primary", on_click=reset_wizard)


# ------------------------------------------------------------------- pages
def page_dashboard() -> None:
    hero("TechCare", "Computer troubleshooting and evidence-based diagnostic support")
    stats = db.stats()
    m = st.columns(4)
    m[0].metric("Expert rules", len(RULES))
    m[1].metric("Symptoms", len(ALL_SYMPTOMS))
    m[2].metric("Categories", len(CATEGORIES))
    m[3].metric("Diagnoses run", stats["total"])
    st.button("🩺 Start a new diagnosis", type="primary", key="dash_start", on_click=lambda: (reset_wizard(), goto(PAGES[1], 1)))
    st.markdown("#### Browse by problem area")
    cols = st.columns(3)
    for i, cat in enumerate(CATEGORIES):
        with cols[i % 3].container(border=True):
            st.markdown(f"**{CATEGORY_INFO[cat]['icon']} {cat}**")
            st.caption(CATEGORY_INFO[cat]["blurb"])
            st.button("Diagnose", key=f"cat_{cat}", on_click=start_category, args=(cat,))
    st.markdown("#### Try an example")
    cols = st.columns(2)
    for i, (name, syms) in enumerate(SCENARIOS.items()):
        cols[i % 4].button(name, key=f"demo_{i}", on_click=load_scenario, args=(syms,))
    recent = db.list(limit=5)
    if recent:
        st.markdown("#### Recent diagnoses")
        for r in recent:
            st.write(f"• {r['created_at'][:16].replace('T', ' ')} — **{r['top_problem'] or 'No match'}** "
                     f"({r['top_score'] or 0}%) · {r['device']}")


def page_diagnose() -> None:
    ss = st.session_state
    hero("Diagnostic assessment", "Device profile · Evidence collection · Differential assessment · Findings")
    stepper(ss.step)
    {1: step_device, 2: step_symptoms, 3: step_refine, 4: step_report}[ss.step]()


def page_knowledge() -> None:
    hero("📚 Knowledge Base", "Browse, search and inspect every symptom and rule")
    cov = qa.coverage_report()
    m = st.columns(3)
    m[0].metric("Rules", cov["rules"]); m[1].metric("Symptoms", cov["symptoms"]); m[2].metric("Categories", cov["categories"])
    t1, t2, t3 = st.tabs(["Rules", "Symptoms", "Rule inspector"])
    with t1:
        f1, f2, f3, f4 = st.columns(4)
        cats = f1.multiselect("Category", CATEGORIES, key="kb_cat")
        pris = f2.multiselect("Priority", ["High", "Medium", "Low"], key="kb_pri")
        diffs = f3.multiselect("Difficulty", ["Easy", "Moderate", "Technician"], key="kb_diff")
        q = f4.text_input("Search", key="kb_q").lower()
        rows = [{"ID": r["id"], "Category": r["category"], "Problem": r["problem"], "Priority": r["priority"],
                 "Severity": r["severity"], "Difficulty": r["difficulty"], "Minutes": r["minutes"],
                 "Symptoms": len(r["symptoms"])} for r in RULES
                if (not cats or r["category"] in cats) and (not pris or r["priority"] in pris)
                and (not diffs or r["difficulty"] in diffs)
                and (not q or q in r["problem"].lower() or q in r["description"].lower())]
        st.caption(f"{len(rows)} rule(s) shown")
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    with t2:
        for cat, group in SYMPTOMS.items():
            with st.expander(f"{CATEGORY_INFO[cat]['icon']} {cat} ({len(group)})"):
                for sid, label in group.items():
                    used = [r["id"] for r in RULES if sid in r["symptoms"]]
                    st.write(f"• {label} — used by {', '.join(used)}")
    with t3:
        rid = st.selectbox("Rule", [r["id"] for r in RULES], format_func=lambda i: f"{i} · " + next(r["problem"] for r in RULES if r["id"] == i), key="kb_rule")
        rule = next(r for r in RULES if r["id"] == rid)
        st.code(rule_to_text(rule), language="text")
        st.dataframe(pd.DataFrame([{"Symptom": ALL_SYMPTOMS[s], "Weight": w} for s, w in rule["symptoms"].items()]), hide_index=True)
        st.markdown("**Solutions**")
        for i, s in enumerate(rule["solutions"], 1):
            st.write(f"{i}. {s}")
        if rule.get("warning"):
            st.warning(rule["warning"])


def page_how() -> None:
    hero("🎓 How TechCare works", "Rule-based expert system · no machine-learning model")
    st.markdown("""
**Components**: Knowledge Base (symptoms, weighted rules) · Inference Engine (matching, scoring, ranking) ·
Explanation Facility (evidence, missing and contradicting symptoms, score breakdown) · Interface (this wizard).

**Scoring** — `score = (matched weight − 0.5 × denied weight − exclusion penalty) ÷ total rule weight × 100`.
Answering *No* to a follow-up lowers rules that need that symptom; *exclusion* symptoms argue against a rule.
The percentage is a transparent rule-match score, **not** a statistical probability.

**Adaptive interview** — the engine picks the unanswered symptoms that carry the most weight in the leading rules.
""")
    st.markdown("#### 🧮 What-if simulator")
    rid = st.selectbox("Choose a rule", [r["id"] for r in RULES], key="wi_rule",
                       format_func=lambda i: f"{i} · " + next(r["problem"] for r in RULES if r["id"] == i))
    rule = next(r for r in RULES if r["id"] == rid)
    opts = list(rule["symptoms"]) + list(rule.get("excludes", {}))
    present = st.multiselect("Symptoms present", opts, format_func=lambda s: ALL_SYMPTOMS[s], key="wi_present")
    absent = st.multiselect("Symptoms confirmed absent", [o for o in opts if o not in present],
                            format_func=lambda s: ALL_SYMPTOMS[s], key="wi_absent")
    res = score_rule(rule, set(present), set(absent))
    if res:
        st.metric("Resulting score", f"{res['confidence']}%")
        st.dataframe(pd.DataFrame(res["breakdown"])[["symptom", "weight", "status", "effect"]], hide_index=True)
    else:
        st.caption("Pick at least one supporting symptom to see the score.")


def page_history() -> None:
    ss = st.session_state
    hero("📜 History", "Every diagnosis is stored locally in SQLite")
    c1, c2 = st.columns(2)
    cat = c1.selectbox("Filter by category", ["All"] + CATEGORIES, key="hist_cat")
    q = c2.text_input("Search problems, notes or symptoms", key="hist_q")
    rows = db.list(limit=200, category=None if cat == "All" else cat, search=q or None)
    if not rows:
        with st.container(border=True):
            st.subheader("No diagnoses found")
            st.caption("Start a diagnosis or adjust your search to see saved reports here.")
            st.button("Start diagnosis", key="history_start", on_click=lambda: (reset_wizard(), goto(PAGES[1], 1)))
    for r in rows:
        title = f"#{r['id']} · {r['created_at'][:16].replace('T', ' ')} · {r['top_problem'] or 'No match'} ({r['top_score'] or 0}%)"
        with st.expander(title):
            st.write("**Device:** " + f"{r['device']} · {r['os']}  |  **Urgency:** {r['urgency']}")
            st.write("**Symptoms:** " + ", ".join(ALL_SYMPTOMS.get(s, s) for s in r["symptoms"]))
            for x in r["results"][:3]:
                st.write(f"• {x['problem']} — {x['confidence']}%")
            if r["details"]:
                st.write("**Notes:** " + r["details"])
            b1, b2, b3 = st.columns(3)
            b1.download_button("Download PDF report", build_pdf_report(hydrate(r)), f"techcare_{r['id']}.pdf", key=f"hd_{r['id']}")
            b2.button("Open report", key=f"ho_{r['id']}", on_click=lambda e=r: (ss.update(report=hydrate(e), saved_id=e["id"], step=4, feedback={}), goto(PAGES[1])))
            b3.button("Delete", key=f"hx_{r['id']}", on_click=db.delete, args=(r["id"],))
    if rows:
        st.divider()
        ok = st.checkbox("I understand that this deletes all history", key="hist_confirm")
        st.button("Clear all history", disabled=not ok, key="hist_clear", on_click=db.clear)


def seed_sample_data() -> None:
    rng = random.Random(7)
    for _ in range(12):
        syms = rng.choice(list(SCENARIOS.values()))
        res = diagnose_all(syms)
        db.save_diagnosis({"device": rng.choice(DEVICE_TYPES), "os": rng.choice(OPERATING_SYSTEMS), "symptoms": syms,
                           "results": res, "urgency": assess_urgency(res, []), "details": "sample data"})


def page_analytics() -> None:
    hero("📊 Analytics", "Usage and feedback statistics from the local history")
    s = db.stats()
    if not s["total"]:
        with st.container(border=True):
            st.subheader("Your analytics will appear here")
            st.caption("Run a diagnosis to populate your dashboard, or generate demonstration data.")
        st.button("Generate sample data", key="seed", on_click=seed_sample_data)
        return
    m = st.columns(4)
    m[0].metric("Diagnoses", s["total"])
    m[1].metric("Avg. top match", f"{s['avg_top_score']}%" if s["avg_top_score"] is not None else "—")
    m[2].metric("Feedback entries", s["feedback_total"])
    m[3].metric("Helpful rate", f"{s['helpful_rate']}%" if s["helpful_rate"] is not None else "—")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Diagnoses by category**")
        st.bar_chart(pd.Series(s["by_category"], name="count"))
    with c2:
        st.markdown("**By urgency**")
        st.bar_chart(pd.Series(s["by_urgency"], name="count"))
    st.markdown("**Most frequent problems**")
    st.dataframe(pd.DataFrame(s["top_problems"], columns=["Problem", "Count"]), hide_index=True)
    if len(s["by_day"]) > 1:
        st.markdown("**Activity per day**")
        st.line_chart(pd.Series(s["by_day"], name="diagnoses"))


def page_quality() -> None:
    ss = st.session_state
    hero("🧪 Quality & Testing", "Validate the knowledge base, replay scenarios and run the unit-test suite")
    c1, c2, c3 = st.columns(3)
    if c1.button("Validate knowledge base", key="qa_kb_btn"):
        ss.qa_kb = qa.validate_knowledge_base()
    if c2.button("Run scenario regression", key="qa_sc_btn"):
        ss.qa_scen = qa.run_scenarios()
    if c3.button("Run unit tests", key="qa_ut_btn", type="primary"):
        with st.spinner("Running tests…"):
            ss.qa_unit = qa.run_unit_tests()
    if ss.qa_kb is not None:
        (st.success("Knowledge base is consistent.") if not ss.qa_kb else st.error("\n".join(ss.qa_kb)))
    if ss.qa_scen is not None:
        passed = sum(r["passed"] for r in ss.qa_scen)
        st.metric("Scenario regression", f"{passed}/{len(ss.qa_scen)} passed")
        st.dataframe(pd.DataFrame(ss.qa_scen), hide_index=True)
    if ss.qa_unit is not None:
        u = ss.qa_unit
        (st.success if u["ok"] else st.error)(f"{u['ran']} tests · {u['failures']} failures · {u['errors']} errors · {u['skipped']} skipped")
        with st.expander("Test output"):
            st.code(u["output"] + "\n".join(u["details"]), language="text")
    st.markdown("#### Coverage")
    cov = qa.coverage_report()
    st.dataframe(pd.DataFrame({"Rules": cov["rules_per_category"], "Symptoms": cov["symptoms_per_category"]}))
    st.caption("Rules with a single symptom: " + ", ".join(cov["single_symptom_rules"]))


# -------------------------------------------------------------------- main
init_state()
with st.sidebar:
    st.title("🛠️ TechCare")
    st.radio("Navigation", PAGES, key="page")
    with st.expander("⚙️ Settings"):
        st.toggle("Dark theme", key="theme_dark")
        st.slider("Causes to show in report", 1, 10, 5, key="set_top_n")
        st.slider("Minimum match score (%)", 1, 60, 1, key="set_min_score")
        st.toggle("Show score breakdown", value=True, key="set_breakdown")
    st.caption(f"Educational prototype · Version {VERSION}")

{PAGES[0]: page_dashboard, PAGES[1]: page_diagnose, PAGES[2]: page_knowledge, PAGES[3]: page_how,
 PAGES[4]: page_history, PAGES[5]: page_analytics, PAGES[6]: page_quality}[st.session_state.page]()

st.divider()
st.caption("TechCare is an educational prototype providing preliminary guidance, not a replacement for a qualified computer technician.")
