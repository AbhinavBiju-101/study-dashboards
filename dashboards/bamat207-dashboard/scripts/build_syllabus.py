"""Emit data/syllabus.json from scripts/syllabus_spec.py (never retype ids by hand)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from syllabus_spec import COURSE, COLORS, MODULES  # noqa: E402


def build():
    out_modules = []
    for m in MODULES:
        n = m["n"]
        mod = {
            "n": n,
            "key": f"m{n}",
            "title": m["title"],
            "short": m["short"],
            "hours": m["hours"],
            "color": COLORS[n],
            "built": m["built"],
            "scope": m.get("scope", "Not built yet"),
            "syllabus": m["syllabus"],
            "topics": [],
        }
        for t in m.get("topics", []):
            tid = f"m{n}-{t['key']}"
            topic = {
                "id": tid,
                "title": t["title"],
                "summary": t["summary"],
                "excluded": False,
                "subtopics": [],
            }
            for key, title, summary, excluded in t["subtopics"]:
                topic["subtopics"].append({
                    "id": f"{tid}-{key}",
                    "title": title,
                    "summary": summary,
                    "excluded": excluded,
                })
            mod["topics"].append(topic)
        out_modules.append(mod)

    data = {"course": COURSE, "modules": out_modules}
    path = os.path.join(ROOT, "data", "syllabus.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    n_topics = sum(len(m["topics"]) for m in out_modules)
    n_sub = sum(len(t["subtopics"]) for m in out_modules for t in m["topics"])
    print(f"wrote {path}: {len(out_modules)} modules, {n_topics} topics, {n_sub} subtopics")


if __name__ == "__main__":
    build()
