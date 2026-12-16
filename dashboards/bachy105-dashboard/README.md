# BACHY105 Applied Chemistry: study dashboard (Modules 1–5)

Module 2 covers the syllabus topics plus ~25 'extra' textbook subsections (tagged in the dashboard), 12 numerical problems with answers, and a glossary.

Run: `pip install flask && python app.py` then open http://127.0.0.1:5105

Routes: `/quiz` (setup, then run and results; question banks in `data/source/`), `/` dashboard · `/module/1` to `/module/5` illustrated notes · `/module/6` placeholder · `/quiz` placeholder.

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

## Quiz bank
- Banks live in `data/source/*.json` (or `.csv`): `set1.json` (710 MCQs) and `set2.json` (660 MCQs), every question mapped to a syllabus subtopic id.
- After adding or editing a source file run `python scripts/build_quiz_bank.py` (merges, validates, drops duplicates, writes `data/quiz_bank.json`), then `python scripts/verify.py`.
- Source format (JSON): `{"set": "Set 3", "questions": [{"subtopic": "<id from data/syllabus.json>", "bloom": "Apply", "question": "...", "options": ["..","..","..",".."], "answer": 0, "explanation": ""}]}`. CSV: `set,subtopic,bloom,question,A,B,C,D,answer[,explanation]`.
- The quiz page lets you pick modules/topics/subtopics, Bloom levels and question sets, shuffles options each attempt, and records per-subtopic accuracy in the browser (shown on the dashboard).
- The banks were written from the dashboard notes only; there are no per-question explanations yet.
