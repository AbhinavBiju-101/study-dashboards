import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from syllabus_spec import MODULES
out = []
for m in MODULES:
    topics = []
    for t in m["topics"]:
        topics.append(dict(id=t["id"], title=t["title"], summary=t["summary"], excluded=False,
            subtopics=[dict(id=f'{t["id"]}-{s[0]}', title=s[1], summary=s[2], extra=(len(s)>3 and bool(s[3]))) for s in t["subs"]]))
    d = {k: v for k, v in m.items() if k != "topics"}
    d["topics"] = topics
    out.append(d)
p = pathlib.Path(__file__).parent.parent / "data" / "syllabus.json"
p.write_text(json.dumps(dict(course="BACHY105", title="Applied Chemistry", modules=out), indent=1, ensure_ascii=False))
print("wrote", p, sum(len(t["subtopics"]) for m in out for t in m["topics"]), "subtopics")
