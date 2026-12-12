import streamlit as st
from inference_engine import diagnose
from knowledge_base import CATEGORIES, SYMPTOMS, RULES

st.set_page_config(page_title="TechCare Expert System", page_icon="🛠️", layout="wide")
st.markdown("""
<style>
.hero{padding:24px;border-radius:15px;background:linear-gradient(120deg,#102a43,#236b8e);color:white}
.hero h1{color:white;margin:0}.hero p{color:#e5f2fa;margin-bottom:0}
</style>
""", unsafe_allow_html=True)

if "history" not in st.session_state: st.session_state.history=[]
st.markdown('<div class="hero"><h1>🛠️ TechCare</h1><p>Computer Troubleshooting Expert System · Explainable rule-based AI</p></div>', unsafe_allow_html=True)

page=st.sidebar.radio("Navigation",["New Diagnosis","How It Works","Knowledge Base","History"])
st.sidebar.caption("Educational prototype · Version 1.0")

if page=="New Diagnosis":
    st.header("Start a diagnosis")
    category=st.selectbox("Problem category",list(CATEGORIES))
    device=st.selectbox("Device type",["Laptop","Desktop PC","All-in-one PC","Not sure"])
    choices=SYMPTOMS[category]
    selected=st.multiselect("Select all symptoms you observe",list(choices),format_func=lambda x:choices[x])
    details=st.text_area("Additional details (optional)")
    if st.button("Run AI Diagnosis",type="primary",use_container_width=True):
        if not selected: st.warning("Select at least one symptom.")
        else:
            results=diagnose(category,selected)
            st.session_state.last=results
            st.session_state.history.insert(0,{"category":category,"device":device,"symptoms":selected,"results":results,"details":details})
    if "last" in st.session_state:
        st.divider(); st.header("Diagnosis report")
        if not st.session_state.last: st.warning("No matching rule was found. Select more symptoms or consult a technician.")
        for n,r in enumerate(st.session_state.last,1):
            with st.container(border=True):
                a,b=st.columns([3,1])
                a.subheader(f"{n}. {r['problem']}")
                a.write(r["description"])
                b.metric("Rule match",f"{r['confidence']}%")
                st.progress(r["confidence"]/100)
                st.markdown("**Matching evidence**")
                for m in r["matched"]: st.write("✓ "+m)
                st.markdown("**Recommended actions**")
                for i,s in enumerate(r["solutions"],1): st.write(f"{i}. {s}")
                st.caption(f"Priority: {r['priority']} · Rule: {r['rule_id']}")
        st.info("A match score is not a guaranteed probability. Stop using a device if you notice smoke, burning smell, liquid damage, a swollen battery, or exposed wiring; seek qualified service.")

elif page=="How It Works":
    st.header("How TechCare works")
    st.write("TechCare is a rule-based expert system. It applies expert-defined IF–THEN rules; it does not train a machine-learning model.")
    st.markdown("""
**Main components**
1. **Knowledge Base:** stores symptoms, rules, possible causes and solutions.
2. **Inference Engine:** compares selected symptoms with rules and calculates match scores.
3. **Explanation Facility:** displays the symptoms that triggered each suggestion.
4. **User Interface:** collects symptoms and presents the report.

**Inference flow**
- Collect category and symptoms.
- Select rules belonging to that category.
- Match selected symptoms against each rule.
- Calculate a normalized weighted match score.
- Rank diagnoses and display explanations and actions.

The percentage is a transparent rule-match score, not a statistically validated probability.
""")
    st.code('IF symptom = "No power light" AND symptom = "Computer does not turn on" THEN suggest "Power adapter or power supply issue"',language="text")

elif page=="Knowledge Base":
    st.header("Knowledge Base")
    st.write("Browse the symptoms and rules represented in this prototype.")
    for c,items in SYMPTOMS.items():
        with st.expander(c):
            for key,label in items.items(): st.write(f"• {label} (`{key}`)")
    st.caption(f"{len(RULES)} expert-defined rules are currently available.")

else:
    st.header("Diagnosis history")
    if not st.session_state.history: st.info("No diagnoses in this session yet.")
    for i,h in enumerate(st.session_state.history,1):
        with st.expander(f"{i}. {h['category']} · {h['device']}"):
            st.write("Symptoms: "+", ".join(h["symptoms"]))
            for r in h["results"]: st.write(f"• {r['problem']} — {r['confidence']}%")
            if h["details"]: st.write("Additional details: "+h["details"])
    if st.session_state.history and st.button("Clear history"):
        st.session_state.history=[]; st.rerun()

st.divider()
st.caption("TechCare is an educational prototype providing preliminary guidance, not a replacement for a qualified computer technician.")
