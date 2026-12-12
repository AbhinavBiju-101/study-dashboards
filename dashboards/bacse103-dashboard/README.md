# BACSE103 Computation Structures - illustrated notes dashboard (Modules 1-6)
Run: `pip install -r requirements.txt && python app.py` -> http://localhost:5103
Design ported from evs-dashboard (nav, hero, cards, expandable topic tree, notes layout).
Routes: `/` dashboard, `/module/<n>` notes (n=1..6).
Content: `scripts/syllabus_spec.py` -> `python scripts/build_syllabus.py` -> `data/syllabus.json`;
each subtopic's notes live in `templates/m<n>/<id>.html` and are included automatically (numbering is generated).
Check: `python scripts/verify.py` (Flask test client only; not clicked in a browser).
Not built: quiz (no bank supplied), recap, hub integration.
Diagrams: scripts/figlib.py (drawing helpers) + scripts/diagrams_m1..m6.py (one function per figure).
`python scripts/build_figs.py` regenerates templates/figs/*.svg and inserts each figure into its notes fragment (idempotent).
Fact-check log: LEGv8 field widths/opcodes and ARM PC+8/+4, Cortex-M3=ARMv7-M, v4T Thumb, v8 AArch64 were checked against web sources.
Also checked against sources: Cortex-M 8-word exception frame and offsets, vector table layout, Spectre/Meltdown (public 3 Jan 2018) and Rowhammer (ISCA 2014).
Not independently checked: Moore's law and chip-history dates in Modules 1 and 6, typical memory latencies.
Extra content: scripts/content_extra.txt (+ build_content_extra.py) holds the later-added subtopics; /formulas is a one-page revision sheet.
Status: 6 modules, 123 subtopics, 122 inline diagrams. Quiz and exam recap are not built (awaiting question bank).
Not checked against sources (from memory): chip-history dates, typical memory latencies. Chiplet yield and TinyML numbers are labelled illustrative.

Extra content (round 3): 16 added subtopics (ASCII/UTF-8, K-map don't-cares/POS, hazards, comparator, state reduction, load registers,
decade counters, synchronizers, overflow detection, C-to-assembly, PC update, multi-level caches, daisy chain, Cortex-M stacking,
chiplets, edge/TinyML), 17 extra diagrams, and /formulas (one-page revision sheet).
Content for new subtopics lives in scripts/content_extra.txt -> python scripts/build_content_extra.py
Quiz: not built yet (waiting for the MCQ bank).

Quiz (round 4): /quiz (setup) and /quiz/start. 1,274 MCQs (Set 1: 625, Set 2: 649) in data/quiz_bank.json, keyed by module then subtopic id.
Setup lets you pick whole modules or individual subtopics, Set 1 / Set 2, Bloom's levels and the number of questions; options are reshuffled every attempt.
The run page (adapted from the EVS quiz) has a question palette, flagging, timer, optional backtracking and a results breakdown by module, subtopic and Bloom's level.
Source banks: /mnt/user-data/outputs/BACSE103_MCQ_Question_Bank_Set1.* and _Set2.md. To add a Set 3, add questions to data/quiz_bank.json with "set": 3 and add a Set 3 checkbox in templates/quiz_setup.html.

Verification log (final round)
- Facts checked against sources: Boole 1847/1854, De Morgan 1847, Jevons (inclusive or), Peirce 1886, Shannon 1937 (published 1938), Shestakov, transistor 1947, Kilby 1958 / Noyce 1959, Intel 4004 1971, Moore 1965, Karnaugh 1953 / Veitch 1952,
  Leibniz 1703, EDVAC report 1945, Spectre/Meltdown Jan 2018, Rowhammer 2014, RISC-V (Berkeley 2010, RISC-V International), ARM cores vs versions, LEGv8 formats/opcodes, ARM PC+8/+4, latency table (orders of magnitude).
  ENIAC wording corrected to "completed 1945" (public use 1946).
- All worked-example numbers recomputed by code; 105 SVGs parse as valid XML; every page loads with no console errors; all in-page anchors resolve.
- Quiz bank: 1,274 questions (Set 1: 625, Set 2: 649), every answer read against the notes; one wrong question fixed; 5 Set 2 questions that repeated Set 1 facts replaced;
  ~590 questions had the right answer noticeably longer than the wrong ones, so their wrong options were rewritten (right answer is now the longest option ~37% of the time, was 82%).
- Browser tests: full quiz run (answer all, submit, results by module/topic/level) passes; no horizontal overflow at 375, 768 and 1280 px.
