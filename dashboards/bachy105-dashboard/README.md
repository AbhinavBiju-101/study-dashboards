# BACHY105 Applied Chemistry: study dashboard (Modules 1–5)

Module 2 covers the syllabus topics plus ~25 'extra' textbook subsections (tagged in the dashboard), 12 numerical problems with answers, and a glossary.

Run: `pip install flask && python app.py` then open http://127.0.0.1:5105

Routes: `/` dashboard · `/module/1` to `/module/5` illustrated notes · `/module/6` placeholder · `/quiz` placeholder.

## How it is built
- `scripts/syllabus_spec.py` -> `scripts/build_syllabus.py` -> `data/syllabus.json` (re-run after editing the spec).
- Notes: `templates/module2.html` includes `templates/m2/_1..6_*.html` (extras are appended to the end of each topic file; subtopics with a 4th `True` in `syllabus_spec.py` show an 'extra' chip). Heading ids equal syllabus.json ids, so dashboard links jump to the exact subsection.
- `scripts/verify.py`: routes 200, dashboard anchors exist, no duplicate ids, syllabus ids all have headings.

## Assumptions
- No lesson notes were supplied: all explanations, diagrams (inline SVG) and worked examples are written from the syllabus line for Module 2. Numbers were recomputed in code. Standard-potential values are textbook figures (not from your lecturer's slides).
- Material beyond the syllabus wording (e.g. YSZ/LSM/Ni-YSZ in SOFC, N719 dye, SEI) is marked as typical examples in the text.
- No question bank was supplied, so there is no quiz (page is a placeholder).

## Regenerating figures
Modules 1, 3, 4 and 5 have script-generated SVGs: `python scripts/figs_m1.py`, `figs_m3.py`, `figs_m4.py`, `figs_m5.py` (output in `templates/m1`, `m3`, `m4`, `m5`).
