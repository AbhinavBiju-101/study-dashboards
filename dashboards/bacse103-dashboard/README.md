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
Not independently checked: Spectre/Meltdown/Rowhammer dates, Moore's law and chip-history dates in Modules 1 and 6, typical memory latencies.
