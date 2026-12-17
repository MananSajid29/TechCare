"""Local, accessible glass theme; no external assets."""
import streamlit as st

LIGHT = '--bg:#f4f8ff;--glass:rgba(255,255,255,.88);--ink:#172b49;--border:#b9cce5;--accent:#2459ad;--blob:#c4dcff;--field:#ffffff;--button:#e4efff;--primary:#d0e3ff;--muted:#435b79;--shadow:rgba(35,65,110,.12);--focus:#2563eb;--good:#d5f2e3;--badge:#e4efff;--blob2:#d8f4ed;--scheme:light'
DARK = '--bg:#17243a;--glass:rgba(35,51,75,.94);--ink:#f0f6ff;--border:#627b9d;--accent:#b9d8ff;--blob:#304e78;--field:#293e5a;--button:#344e70;--primary:#42658f;--muted:#c3d3e8;--shadow:rgba(0,0,0,.22);--focus:#a9d1ff;--good:#285746;--badge:#344e70;--blob2:#254b50;--scheme:dark'

def inject_theme(dark=False):
    st.markdown('<style>:root{'+(DARK if dark else LIGHT)+'}'+CSS+'</style>', unsafe_allow_html=True)

CSS = '''
.stApp {color-scheme:var(--scheme);color:var(--ink);background:var(--bg);background-image:radial-gradient(ellipse at 10% 15%,var(--blob),transparent 55%),radial-gradient(ellipse at 90% 80%,var(--blob2),transparent 55%);background-size:150% 150%;animation:mesh 24s ease infinite alternate;font-family:system-ui,sans-serif}
@keyframes mesh {to{background-position:100% 80%}}
@keyframes enter {from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMainBlockContainer"]{max-width:1440px;padding-top:3rem}
.stApp p,.stApp label,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp h5,.stApp h6,.stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricLabel"],.stApp [data-testid="stCaptionContainer"]{color:var(--ink)}
.hero,[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stMetric"],[data-testid="stExpander"],[data-testid="stSidebar"]{background:var(--glass);border:1px solid var(--border);border-radius:20px;backdrop-filter:blur(18px) saturate(140%);box-shadow:0 8px 28px var(--shadow);color:var(--ink)}
.hero{padding:30px;margin-bottom:18px;animation:enter .4s ease both}.hero h1{margin:0;font-size:clamp(1.7rem,4vw,2.6rem);color:var(--ink)}.hero p{margin:8px 0 0;color:var(--muted)}
[data-testid="stSidebar"]{border-radius:0 20px 20px 0}[data-testid="stMetric"]{padding:16px;min-height:105px}[data-testid="stMetricValue"]{font-size:clamp(1.1rem,2vw,1.8rem)}
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button,.stApp [data-testid="stDownloadButton"] button{background:var(--button);color:var(--ink);border:1px solid var(--border);border-radius:12px;min-height:42px;transition:transform .18s,box-shadow .18s;white-space:normal}
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button[kind="primary"],:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button[data-testid="stBaseButton-primary"]{background:var(--primary);color:var(--ink);border-color:var(--accent);font-weight:700}
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 5px 16px var(--shadow);border-color:var(--accent);color:var(--ink)}
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button:disabled{opacity:.55}.stApp button:focus-visible,.stApp input:focus-visible,.stApp textarea:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
.stApp [data-baseweb="input"],.stApp [data-baseweb="textarea"],.stApp [data-baseweb="select"] > div{background:var(--field)!important;color:var(--ink)!important;border-radius:12px!important;border-color:var(--border)!important}
.stApp input::placeholder,.stApp textarea::placeholder{color:var(--muted)!important;opacity:1}
[data-baseweb="popover"],[data-baseweb="menu"],[role="listbox"],[role="option"]{background:var(--field)!important;color:var(--ink)!important}[role="option"]:hover{background:var(--button)!important}
[data-testid="stCheckbox"]{padding:9px 10px;border:1px solid var(--border);border-radius:12px;background:var(--glass);transition:box-shadow .2s,transform .2s}[data-testid="stCheckbox"]:hover{transform:translateY(-1px);box-shadow:0 4px 12px var(--shadow)}
[data-testid="stCheckbox"]:has(input:checked){background:var(--primary);border-color:var(--accent)}
[data-testid="stRadio"] label{padding:5px;border-radius:9px}[data-testid="stRadio"] label:has(input:checked){background:var(--primary)}
[data-testid="stProgress"] div{transition:width .4s ease}[data-testid="stProgress"] [role="progressbar"]>div{background:var(--accent)}
.badge,.chip,.step{display:inline-block;padding:5px 12px;border-radius:12px;margin:3px;font-size:13px;color:var(--ink);background:var(--badge);border:1px solid var(--border)}.badge{background:var(--badge)!important}.step{transition:background .3s}.step.active{background:var(--primary);border-color:var(--accent);font-weight:700}.step.done{background:var(--good)}
.score-ring{width:100px;height:100px;border-radius:50%;display:grid;place-items:center;background:conic-gradient(var(--accent) var(--score),var(--button) 0);margin:12px auto;animation:enter .5s ease both}.score-ring span{display:grid;place-items:center;width:82px;height:82px;border-radius:50%;background:var(--field);color:var(--ink);font-size:23px;font-weight:700}
[data-testid="stAlert"]{border-radius:14px}[data-testid="stDataFrame"]{border-radius:12px;overflow:hidden}
@media(max-width:600px){.hero{padding:16px}.step{padding:5px 8px}[data-testid="stMainBlockContainer"]{padding-left:12px;padding-right:12px}[data-testid="stHorizontalBlock"]{flex-wrap:wrap}[data-testid="stColumn"]{min-width: min(100%, 220px)!important;flex:1 1 100%!important}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}}
'''

# Keep complete labels visible, including nested Streamlit markdown wrappers.
CSS += '''
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button {width:100%;height:auto!important;min-height:48px;padding:12px 16px;line-height:1.45;overflow:visible!important;white-space:normal!important;text-overflow:clip!important;}
:is([data-testid="stButton"],[data-testid="stDownloadButton"],[data-testid="stFormSubmitButton"]) button :is(div,span,p), [data-testid="stWidgetLabel"] p, [data-testid="stCheckbox"] label p, [data-testid="stMetricLabel"] p {white-space:normal!important;overflow:visible!important;text-overflow:clip!important;overflow-wrap:anywhere;max-width:100%;height:auto!important;-webkit-line-clamp:unset!important;}
[data-testid="stColumn"], [data-testid="stButton"], [data-testid="stDownloadButton"] {min-width:0!important;}
[data-testid="stCheckbox"] label {align-items:flex-start;gap:10px;}
[data-testid="stCheckbox"] {padding:12px 14px;}
[data-baseweb="select"] [aria-selected="true"], [data-baseweb="select"] [data-testid="stMarkdownContainer"] {white-space:normal!important;overflow-wrap:anywhere;}
[data-testid="stTextArea"] textarea {min-height:110px;line-height:1.5;}
[data-testid="stMetricValue"] {white-space:normal!important;overflow-wrap:anywhere;overflow:visible!important;text-overflow:clip!important;}
.hero {border-radius:16px;padding:26px 30px;}
.hero h1 {font-weight:650;letter-spacing:-.035em;}
[data-testid="stMainBlockContainer"] {max-width:1280px;}
@media(max-width:800px){[data-testid="stHorizontalBlock"]{flex-wrap:wrap;}[data-testid="stColumn"]{flex:1 1 100%!important;}}
'''

CSS += """
[data-baseweb="select"] {color:var(--ink)!important;}
[data-baseweb="select"] input {background:transparent!important;color:var(--ink)!important;}
[data-baseweb="select"] svg {color:var(--ink);flex-shrink:0;}
[data-testid="stTextInput"] input,[data-testid="stTextArea"] textarea {color:var(--ink)!important;background:transparent!important;}
"""
