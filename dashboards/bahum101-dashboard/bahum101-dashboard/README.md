# BAHUM101 India Studies: illustrated notes dashboard (Modules 1 and 2)

Flask study dashboard in the same shape as the other subject dashboards: paper-coloured light theme, dark top nav, expandable syllabus tree, long-form illustrated notes, recap page, quiz machinery.

**Scope built:** Module 1 (Traditional Knowledge, Culture & Civilization) Module 2 (Science, Technology & Knowledge Traditions in India) and Module 3 (Introduction to the Indian Constitution) Module 4 (Rights, Duties & Governance Structure) and Module 5 (Constitutional Processes), all at textbook depth. Module 6 is listed on the dashboard as "Coming next" and will be added one at a time.

## Run

```bash
pip install -r requirements.txt
python3 app.py            # http://127.0.0.1:5107
```

`app.py` exposes `app` (so a hub can mount it) and uses `url_for` and relative links only, so it also works under a URL prefix.

## Routes

| Route | What |
|---|---|
| `/` | Dashboard: hero, stats, module card, every topic expands into subtopics with summaries, Expand/Collapse all, "Show extra topics" toggle |
| `/module/1` | The notes: 5 topics, 40 subtopics, 39 diagrams, 40 worked examples, 40 misconception boxes, self-test checklist |
| `/module/5` | The notes: 4 topics, 28 subtopics (6 tagged extra), 33 diagrams, 28 worked examples, 28 misconception boxes, self-test checklist |
| `/module/4` | The notes: 6 topics, 36 subtopics (9 tagged extra), 46 diagrams, 36 worked examples, 36 misconception boxes, self-test checklist |
| `/module/3` | The notes: 5 topics, 45 subtopics (11 tagged extra), 49 diagrams, 45 worked examples, 45 misconception boxes, self-test checklist |
| `/module/2` | The notes: 5 topics, 47 subtopics (16 tagged extra), 54 diagrams, 51 worked examples, 47 misconception boxes, self-test checklist |
| `/recap` | Placeholder (no recap or model paper was supplied) |
| `/quiz`, `POST /quiz/start` | Quiz setup and run. Switched off until a bank is added |

Dashboard links jump to the exact subtopic anchor (`#m1-<topic>-<subtopic>`). Each notes subtopic has a "Mark as read" button; progress is kept in the browser (localStorage, inside try/catch).

## How the content is organised

Every subtopic follows the same order: intuition, boxed definition, table or diagram, worked example, misconception box, pointer to what comes next. Items tagged **extra** are not named in the syllabus line. They were added for textbook depth (21 of the 40 subtopics); the dashboard can hide them.

Files:

- `scripts/syllabus_spec.py`: module, topic and subtopic tree (with the `extra` flag) and the upcoming-module list
- `scripts/build_syllabus.py`: writes `data/syllabus.json` (re-run after editing the spec)
- `scripts/make_svgs.py`: generates the four hub-and-spoke diagrams into `templates/m1/svg/`
- `templates/module1.html` plus `templates/m1/t1..t5_*.html` and `selftest.html`: the notes, one file per topic
- `static/style.css`: the one shared stylesheet; `static/app.js`: read-marks and dashboard behaviour

## Quiz: how to add questions

No bank was supplied and none was invented. To turn the quiz on, drop one or more JSON files into `data/source/`:

```json
{"questions": [{
  "module": 1, "topic": "m1-tk", "subtopic": "m1-tk-definition",
  "bloom": "Remember", "question": "...", "options": ["A","B","C","D"],
  "answer": 0, "explanation": "", "source": "my set 1"}]}
```

Then run `python3 scripts/build_quiz_bank.py`. It merges every file, drops exact duplicate questions and reports unmapped subtopic ids. Setup page features: module, topic and subtopic ticking, Bloom filter, custom count capped by availability, timer, backtracking on/off. Quiz screen: palette, flag for review, clear answer, options reshuffled with the key remapped. Results: score, topic, module and Bloom breakdowns, time analysis, review filtered by all/correct/wrong/skipped/flagged. A `hubRecord` hook is called on finish if a hub provides it.

## Sources and assumptions

- Syllabus text, hours, textbooks and objectives are from the supplied syllabus PDF (version 1.0).
- You had no lesson notes, so all explanations, examples and diagrams are original, written for this dashboard. Textbooks listed in the syllabus were not available to me, so they were not used.
- Recent or checkable facts were looked up on the web while writing: the TKDL (set up 2001, languages, patent-office access), the neem patent revocation (EPO, 8 March 2005), the 2024 WIPO treaty on genetic resources and associated traditional knowledge (adopted 24 May 2024; not yet in force at the time of the page I read), the October 2024 classical-language decision (eleven languages), the Kani/Jeevani benefit-sharing case, and Vakil's 1949 Rauwolfia trial. Other dates and figures are widely used textbook figures; the notes say where scholars disagree.
- Dating of early periods (Vedic, Upanishadic, Arthashastra) is approximate and debated; the notes say so.
- Module 2 facts looked up on the web while writing: Ministry of Education IKS page figures (51 centres, 38 courses in 12 institutions, 88 research projects, about 5,500 internships, 8,000+ institutions, 1.5 lakh books, 1,000 faculty and 200 master trainers; as read in late 2026), UGC IKS guidelines (at least 5% of credits, at least half aligned with the major), Zoological Survey of India 2025 figures, the Ramsar count, tiger census figures, the Arthashastra, Sukraniti and Kamandaka dating debates, NEP 2020 approval date, and Gaganyaan status. Everything else in Module 2 (for example the CBD, Nagoya, Kunming-Montreal, UNESCO inscription years, the heavy-metal study numbers, classical-language years) is from general knowledge and should be checked against the primary source before you quote it in an assignment.
- **NEP 2020:** the policy document itself could not be opened while writing. Its provisions are paraphrased from official summaries and reports, with no paragraph numbers, and the notes say so.
- The SCOPE checklist (4.7) and the six-part answer frame (5.8) are study tools made for these notes, not official frameworks.
- Worked-example numbers in Module 2 were computed by code (Sulba root of 2, Madhava series, Aryabhata's year, Shannon indices, tiger growth, credit rule). Figures marked "illustrative" (tank, johad, pollination, grain) are made up to practise the method.

## What was verified

- `python3 -I scripts/verify.py` (Flask test client): all routes, every dashboard anchor exists on the notes page, no duplicate ids, every syllabus id is a heading, all in-page links resolve, every SVG is well-formed XML with a viewBox, quiz sampling, shuffling and answer remapping (using a temporary in-memory bank).
- Headless Chromium at 1280px and 390px: no console errors, no horizontal page overflow, dashboard expand/collapse and "show extra" toggle, mark-as-read, anchor jumps from the dashboard, and an automatic scan of all diagrams for overlapping or clipped text. Module 1: about a dozen of 39 diagrams were looked at by eye. Module 2: all 54 diagrams were looked at in contact sheets; fixes were made to overlapping timeline labels, a clipped mandala box, chart labels and a wrapped-row arrow. The scan still flags one false positive (a rotated axis title on the tiger chart).
- Not tested: the quiz run and results screens in a real browser with a real bank (only server-side behaviour was tested). Not tested in Safari or Firefox.

## Still thin

- Quiz bank: empty by design.
- Recap page: placeholder until you supply a recap or past paper.
- Module 6: not built.
- Module 5: general knowledge except where stated. Hedged items: the 2023 Election Commissioner appointment law (panel composition is debated), the number of High Courts (25 as last reported), Supreme Court strength (34), the 2024 Davinder Singh sub-classification ruling (the creamy-layer remarks for SC/ST are noted as debated), scheme details in 4.6, and the women's reservation timeline (106th Amendment 2023; see the Module 3 caution on the reported 2026 amendment). Worked-example numbers (vote majorities, MGNREGA cost) were computed by hand and are labelled illustrative where made up. Checks: verify script, headless Chromium at 1280px and 390px, diagram scan, and all 33 diagrams viewed on a contact sheet.
- Module 4: looked up on the web while writing: the Nov 2025 Supreme Court opinion on Governors' and the President's assent to bills (no fixed timelines, no deemed assent, but no indefinite delay) and the 16th Finance Commission keeping the 41% share for 2026-31. Everything else (article numbers, case years, entry counts of the three lists, the six States with Legislative Councils, Uttarakhand UCC 2024, the Equal Remuneration Act being folded into the Code on Wages) is general knowledge and hedged as "about" or "as reported"; check against your prescribed text. Worked-example numbers (vote values, ministers' limit, joint sitting, pools) were checked by hand and several are labelled illustrative. Lok Sabha 543 is the present strength; the 2026 amendment reported in Module 3 may change it after delimitation. Checks: verify script, headless Chromium at 1280px and 390px, automatic diagram scan, and all 46 diagrams viewed on contact sheets.
- Module 3: the 2026 constitutional amendment (women's reservation, reported as the 107th Amendment, assent 12 Dec 2026) is from news reports I could not confirm in the Gazette; it is boxed and hedged in 3.12. Article/list counts, party strengths in the Assembly and the foreign-source lists are "as commonly cited"; follow your prescribed text where it differs. Module 3 was checked by the automatic scan, headless Chromium (1280px, 390px) and a contact sheet of the Topic 4 and 5 diagrams only; Topics 1-3 diagrams were not all viewed by eye.
- Module 2 is the newest and has had less checking than Module 1. Claims about dates and numbers are hedged where I could not confirm them, but read the Arthashastra, NEP and IKS-implementation sections against the primary sources before relying on them.
