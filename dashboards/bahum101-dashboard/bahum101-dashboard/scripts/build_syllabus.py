"""Emit data/syllabus.json from syllabus_spec.py."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from syllabus_spec import COURSE, MODULES, UPCOMING  # noqa: E402


def build():
    out = {"course": COURSE, "modules": [], "upcoming": UPCOMING}
    for m in MODULES:
        mod = {k: v for k, v in m.items() if k != "topics"}
        mod["topics"] = []
        for t in m["topics"]:
            topic = {
                "id": t["id"],
                "title": t["title"],
                "summary": t["summary"],
                "excluded": False,
                "subtopics": [],
            }
            n_extra = 0
            for slug, title, extra, summary in t["subtopics"]:
                topic["subtopics"].append({
                    "id": f"{t['id']}-{slug}",
                    "title": title,
                    "summary": summary,
                    "extra": bool(extra),
                })
                n_extra += bool(extra)
            topic["n_extra"] = n_extra
            mod["topics"].append(topic)
        out["modules"].append(mod)
    path = os.path.join(HERE, "..", "data", "syllabus.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    n_topics = sum(len(m["topics"]) for m in out["modules"])
    n_subs = sum(len(t["subtopics"]) for m in out["modules"] for t in m["topics"])
    print(f"wrote syllabus.json: {n_topics} topics, {n_subs} subtopics")


if __name__ == "__main__":
    build()
