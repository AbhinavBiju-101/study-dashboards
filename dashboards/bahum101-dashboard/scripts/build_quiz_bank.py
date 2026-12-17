"""Merge every *.json in data/source/ into data/quiz_bank.json.

Each source file is {"questions": [ {module, topic, subtopic, bloom, question,
options[4], answer(int index), explanation, source} ]}. Exact duplicate
questions are dropped. Unmapped subtopic ids are reported. No bank is
fabricated: with no source files an empty bank is written and the quiz is hidden.
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "data", "source")
OUT = os.path.join(HERE, "..", "data", "quiz_bank.json")
SYL = os.path.join(HERE, "..", "data", "syllabus.json")


def main():
    with open(SYL, encoding="utf-8") as f:
        syl = json.load(f)
    valid = {s["id"] for m in syl["modules"] for t in m["topics"] for s in t["subtopics"]}
    seen, out, unmapped = set(), [], []
    for p in sorted(glob.glob(os.path.join(SRC, "*.json"))):
        with open(p, encoding="utf-8") as f:
            for q in json.load(f).get("questions", []):
                key = " ".join(q["question"].split()).lower()
                if key in seen:
                    continue
                seen.add(key)
                if q.get("subtopic") and q["subtopic"] not in valid:
                    unmapped.append(q["subtopic"])
                out.append(q)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"questions": out}, f, ensure_ascii=False, indent=1)
    print(f"{len(out)} questions written; unmapped ids: {sorted(set(unmapped)) or 'none'}")


if __name__ == "__main__":
    main()
