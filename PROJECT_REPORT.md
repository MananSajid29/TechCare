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
The prototype covers five categories: Power, Performance, Display, Network and Audio. It is an educational decision-support tool and does not replace professional hardware diagnosis.

## 5. AI Methodology
The project uses a rule-based expert-system approach. The knowledge base stores symptoms, rule weights, causes and solutions. The inference engine compares selected symptoms with rules, calculates a normalized match score, ranks results and explains which symptoms matched.

## 6. Modules
- `app.py`: Streamlit user interface and session history.
- `knowledge_base.py`: symptom definitions and expert-defined rules.
- `inference_engine.py`: rule matching, scoring, validation and ranking.
- `tests/test_inference_engine.py`: automated tests.

## 7. Inputs and Outputs
Inputs: problem category, device type, selected symptoms and optional additional details.
Outputs: ranked possible causes, match score, matched symptoms, priority and recommended actions.

## 8. Testing
Unit tests check rule matching, category separation, empty input, unknown categories and invalid symptoms. The app should also be manually tested using the demo scenarios in README.md.

## 9. Limitations
The knowledge base covers common simplified scenarios. The score is a rule-match indicator, not a measured probability. Some faults require physical inspection and cannot be diagnosed reliably from symptoms alone.

## 10. Future Enhancements
Add more verified rules, a feedback form, local database storage, Urdu/English language support and more detailed diagnostic interviews.

## 11. Conclusion
TechCare demonstrates how an expert system represents domain knowledge and uses an inference engine to provide explainable troubleshooting suggestions through a practical Python interface.
