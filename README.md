# TechCare — Computer Troubleshooting Expert System (v2.0)

An explainable, **rule-based expert system** for diagnosing common computer problems, with an interactive
Streamlit wizard, a command-line interface and an automated test suite.

## What's new in 2.0
- **Guided 4-step wizard**: device & safety check → symptoms → adaptive follow-up questions → report.
- **9 categories, 67 symptoms, 55 rules** (added Storage, Peripherals, Software, Security).
- **Smarter inference**: symptoms from any category at once, "No" answers and exclusion rules lower scores,
  device-aware rules (e.g. laptop-only battery rules), ranking by score → explanation coverage → severity.
- **Adaptive interview**: the engine asks the 1–3 questions that best confirm or rule out the leading causes.
- **Free-text helper**: type "my laptop gets hot and shuts down" and get symptom suggestions.
- **Safety red flags** (smoke, liquid, swollen battery…) raise a *Critical* urgency banner.
- **Live ranking** that updates while you tick symptoms, per-cause "Why this score?" breakdown, step checklists,
  👍/👎 feedback.
- **Export** reports as TXT, HTML, JSON or CSV.
- **SQLite history**, analytics dashboard, knowledge-base browser/inspector and a what-if score simulator.
- **In-app Quality & Testing page** (KB validation, scenario regression, unit tests).
- **CLI**: `python cli.py --symptoms no_internet,all_devices`.

## AI approach
A rule-based expert system, not a trained ML model. Rules are weighted IF-THEN statements:

    score = (matched weight − 0.5 × denied weight − exclusion penalty) ÷ total rule weight × 100

The percentage is a transparent rule-match score, **not** a statistically validated probability.

## Run (Windows / VS Code)
```
py -m venv .venv
.\.venv\Scripts\Activate.ps1        (or .venv\Scripts\activate.bat in Command Prompt)
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Open http://localhost:8501. History is stored in `techcare.db` (set `TECHCARE_DB` to change the path).

## Command line
```
python cli.py --list-symptoms --category Network
python cli.py --symptoms no_internet,all_devices --device Laptop --top 3
python cli.py --symptoms mic --format json
python cli.py --interactive
```

## Testing
```
python run_tests.py                       # all tests + KB validation + scenario regression
python run_tests.py -k storage            # filter by name
python -m unittest discover -s tests -v   # plain unittest
```
| Suite | What it checks |
|---|---|
| `test_knowledge_base.py` | unique IDs, valid symptom references, weights, severity/priority consistency, ≥3 solutions per rule, safety wording |
| `test_inference_engine.py` | original v1 tests, score bounds, monotonicity, 100% on full match, denial/exclusion effects, validation errors, device filter, urgency, follow-ups, free-text matching |
| `test_scenarios.py` + `scenarios.json` | 49 data-driven regression scenarios; every rule reachable (no shadowed rules) |
| `test_storage.py` | SQLite round-trip, filters, feedback, stats, SQL-injection safety, Unicode |
| `test_report.py` | text/JSON/CSV/HTML exports, HTML escaping and well-formedness |
| `test_cli.py` | CLI output, error codes, interactive mode |
| `test_app_ui.py` | headless GUI tests with Streamlit `AppTest` (skipped automatically if Streamlit is not installed) |

To add a regression test, add one object to `tests/scenarios.json`.

## Project structure
- `app.py` — Streamlit interface · `cli.py` — command-line interface
- `knowledge_base.py` — categories, symptoms, red flags, rules
- `inference_engine.py` — scoring, ranking, urgency, follow-ups, free-text matching
- `storage.py` — SQLite history/feedback · `report.py` — exports · `qa.py` — validation & regression helpers
- `tests/` — automated tests · `run_tests.py` — test runner · `PROJECT_REPORT.md` — report draft

## Extending
Add a rule with the `_r(...)` helper in `knowledge_base.py` (unique ID, category, weighted symptoms, solutions,
priority, severity 1–5, difficulty, minutes; optional `excludes`, `devices`, `warning`), then add a scenario to
`tests/scenarios.json` and run `python run_tests.py`.

## Safety and limitations
Educational prototype for preliminary guidance; it cannot inspect hardware and its knowledge base is not exhaustive.
Do not open power supplies, batteries or monitors. Stop using a device with smoke, burning smell, liquid damage,
a swollen battery or exposed wiring and seek qualified service. Back up important data before attempting repairs.
