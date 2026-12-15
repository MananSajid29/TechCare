# TechCare — Computer Troubleshooting Expert System

## 1. Introduction
TechCare is a rule-based computer troubleshooting expert system. It collects symptoms from a user and applies stored expert rules to suggest possible causes and safe troubleshooting actions.

## 2. Problem Statement
Computer users experience power, performance, display, network and audio problems. Beginners may not know where to start diagnosing them. TechCare provides structured preliminary guidance through an interactive interface.

## 3. Objectives
- Develop a Python-based expert system.
- Represent troubleshooting knowledge using IF–THEN style rules.
- Implement an inference engine to match symptoms with rules.
- Explain why a diagnosis is suggested.
- Provide ranked causes and practical recommendations.

## 4. Scope
The system covers nine categories: Power, Performance, Display, Network, Audio, Storage, Peripherals, Software and Security (67 symptoms, 55 rules). It is an educational decision-support tool and does not replace professional hardware diagnosis.

## 5. AI Methodology
The project uses a rule-based expert-system approach. The knowledge base stores symptoms, rule weights, causes and solutions. The inference engine compares selected symptoms with rules, calculates a normalized match score, ranks results and explains which symptoms matched.

## 6. Modules
- `app.py`: Streamlit wizard, knowledge-base browser, history, analytics and in-app quality page.
- `cli.py`: command-line interface.
- `knowledge_base.py`: symptom definitions, safety red flags and expert-defined rules.
- `inference_engine.py`: rule matching, scoring, ranking, urgency triage, adaptive follow-up questions and free-text symptom matching.
- `storage.py`: SQLite history and feedback. `report.py`: TXT/HTML/JSON/CSV export. `qa.py`: validation and regression helpers.
- `tests/`: unit, scenario-regression, storage, report, CLI and GUI tests.

## 7. Inputs and Outputs
Inputs: problem category, device type, selected symptoms and optional additional details.
Outputs: ranked possible causes, match score, matched symptoms, priority and recommended actions.

## 8. Testing
Testing is layered: (1) knowledge-base integrity checks (unique IDs, valid references, weights, safety wording); (2) engine unit tests covering score bounds, monotonicity, full-match = 100%, denial and exclusion effects, validation errors, device filtering, urgency and follow-up logic; (3) 49 data-driven regression scenarios plus a reachability test proving no rule is shadowed; (4) storage, report and CLI tests; (5) headless GUI tests with Streamlit AppTest. `python run_tests.py` runs everything. Mutation checks (deliberately breaking scoring, sorting, rule data and device filtering) were used to confirm that the suite detects regressions.

## 9. Limitations
The knowledge base covers common simplified scenarios. The score is a rule-match indicator, not a measured probability. Some faults require physical inspection and cannot be diagnosed reliably from symptoms alone.

## 10. Future Enhancements
Expert review and calibration of rule weights using real feedback data, Urdu/English language support, image or log-file input, and a Bayesian or certainty-factor scoring model for comparison with the current weighted-rule approach.

## 11. Conclusion
TechCare demonstrates how an expert system represents domain knowledge and uses an inference engine to provide explainable troubleshooting suggestions through a practical Python interface.
