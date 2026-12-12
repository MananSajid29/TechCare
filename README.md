# TechCare — Computer Troubleshooting Expert System

A Python AI Lab project using an explainable, rule-based expert system.

## Included features
- Modern Streamlit dashboard.
- Five diagnostic categories: Power, Performance, Display, Network and Audio.
- 20 expert-defined rules.
- Symptom matching, weighted ranking and explanation facility.
- Practical recommendations and safety warnings.
- Session history and automated unit tests.

## AI approach
This project is a **rule-based expert system**, not a trained machine-learning classifier. The knowledge base stores IF–THEN style rules. The inference engine matches user symptoms to rules and ranks the possible causes.

The displayed percentage is a normalized rule-match score. It is not a statistically validated probability or guarantee of a fault.

## Run in VS Code on Windows
1. Extract the ZIP and open the project folder in VS Code.
2. Open the VS Code terminal in the project folder.
3. Create a virtual environment:
   `py -m venv .venv`
4. Activate it in PowerShell:
   `.\.venv\Scripts\Activate.ps1`
   If PowerShell blocks activation, use Command Prompt:
   `.venv\Scripts\activate.bat`
5. Install:
   `python -m pip install -r requirements.txt`
6. Run:
   `python -m streamlit run app.py`
7. Open the local address printed in the terminal (usually http://localhost:8501).

## Run tests
`python -m unittest discover -s tests -v`

## Demo scenarios
- Power: select “Computer does not turn on” and “No power or charging light”.
- Performance: select “Computer takes a long time to start” and “Applications respond slowly”.
- Display: select “Monitor says No Signal”.
- Network: select “Connected to Wi-Fi but no internet”.
- Audio: select “Microphone is not detected”.

## Project structure
- `app.py` — graphical interface and session history.
- `knowledge_base.py` — symptom labels and diagnostic rules.
- `inference_engine.py` — matching, scoring, validation and ranking.
- `tests/` — automated tests.
- `PROJECT_REPORT.md` — editable project report draft.

## Safety and limitations
This is an educational prototype for preliminary guidance. It cannot inspect hardware and its knowledge base is not exhaustive. Do not open power supplies, batteries or monitors. Stop using a device with smoke, burning smell, liquid damage, swollen battery or exposed wiring and seek qualified service. Back up important data before attempting repairs.

## Extending the project
Add a rule to `RULES` in `knowledge_base.py`. Use a unique ID, an existing category, a problem title, description, symptom IDs with integer weights, a list of solutions and a priority.
