# BACSE103 Computation Structures - illustrated notes dashboard (Module 1)
Run: `pip install -r requirements.txt && python app.py` -> http://localhost:5103
Design ported from evs-dashboard (nav, hero, cards, expandable topic tree, notes layout).
Routes: `/` dashboard, `/module/1` notes.
Content: `scripts/syllabus_spec.py` -> `python scripts/build_syllabus.py` -> `data/syllabus.json`;
each subtopic's notes live in `templates/m1/<id>.html` and are included automatically (numbering is generated).
Check: `python scripts/verify.py` (Flask test client only; not clicked in a browser).
Not built: Modules 2-6, quiz (no bank supplied), recap, hub integration.
