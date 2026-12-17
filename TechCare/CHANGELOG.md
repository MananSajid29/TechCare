# Version 3.0 — partial upgrade
- 217 symptoms, 130 rules, 18 categories; 199 regression scenarios.
- Added optional likelihood, OS, tools, prerequisites, cost, data-loss risk, technician guidance, prevention, verification, related rules and sources fields.
- Added OS filtering, report metadata, CSS theme module, dark toggle, category symptom filtering and bulk selection.
- Limitations: metadata defaults are generic, sources are not verified, visual behavior and GUI tests were not verified; full requested animation and content refinement remain incomplete.

## 3.1 — Glass interface refinement
- Light-first Streamlit configuration and explicit readable controls in both themes.
- Compact category selector, custom unlisted symptom entry, suggested known symptoms and report notes.
- Score rings, responsive layouts and improved empty states.
- Validation: 86 tests discovered, 80 passed, 6 Streamlit tests skipped; 199/199 scenarios passed. Browser rendering not verified.

## 3.2 — Professional diagnostic workspace
- Full-length wrapping button and checkbox labels, wider navigation controls, and responsive layout.
- Search observations across categories, optionally show all categories, and record unlisted observations alongside known evidence.
- Full leading hypothesis and candidate names; more formal diagnostic terminology.
- 235 symptoms, 139 rules, 18 categories, 217 regression cases.
- Local test run: 86 discovered, 80 passed, 6 skipped (Streamlit unavailable); 217/217 scenarios passed.

## Service assessment edition
- Added paginated PDF and print-ready HTML service assessments, including evidence, uncertainty, safety triage and verification guidance.
- Scoped action-button CSS to avoid altering dropdown controls.
- Added four report tests. 90 discovered, 84 passed, six Streamlit tests skipped; 217 regression scenarios passed.

## Customer report update
Removed internal rule identifiers and raw metadata from customer PDF/HTML/text reports; added official support links and critical-safety suppression. 92 tests discovered, 86 passed, 6 GUI tests skipped; 217 scenarios passed.
