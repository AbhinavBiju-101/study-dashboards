import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from syllabus_spec import MODULES
root = pathlib.Path(__file__).resolve().parent.parent
out = {"course": {"code": "BACSE104", "title": "Structured and Object-Oriented Programming",
                  "ltpc": "2-0-4-4", "version": "1.0"}, "modules": MODULES}
(root / "data" / "syllabus.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
n_sub = sum(len(t["subtopics"]) for m in MODULES for t in m["topics"])
print("syllabus.json:", len(MODULES), "modules,", sum(len(m["topics"]) for m in MODULES), "topics,", n_sub, "subtopics")
