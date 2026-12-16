"""Merge every bank in data/source/*.json (and *.csv) into data/quiz_bank.json.

JSON source format:  {"set": "Set 1", "questions": [{"subtopic": "<syllabus id>", "bloom": "Apply",
                      "question": "...", "options": ["..","..","..",".."], "answer": 0-3, "explanation": "" (optional)}]}
CSV source format:   header  set,subtopic,bloom,question,A,B,C,D,answer(A-D)[,explanation]
Run:  python scripts/build_quiz_bank.py   (reports unmapped sections, duplicates and counts)
"""
import json, csv, glob, pathlib, collections, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
syl = json.load(open(ROOT / "data" / "syllabus.json", encoding="utf-8"))
sub_map = {}
for m in syl["modules"]:
    for t in m["topics"]:
        for s in t["subtopics"]:
            sub_map[s["id"]] = (m["n"], t["id"], t["title"], s["title"])
BLOOMS = {"remember", "understand", "apply", "analyze", "analyse", "evaluate", "create"}

def load_source(path):
    if path.suffix == ".json":
        d = json.load(open(path, encoding="utf-8"))
        name = d.get("set", path.stem)
        for q in d["questions"]:
            yield name, q
    else:
        for r in csv.DictReader(open(path, encoding="utf-8")):
            ans = "ABCD".index(r["answer"].strip().upper())
            yield r.get("set") or path.stem, {"subtopic": r["subtopic"], "bloom": r["bloom"], "question": r["question"],
                   "options": [r["A"], r["B"], r["C"], r["D"]], "answer": ans, "explanation": r.get("explanation", "")}

questions, seen, dups, unmapped, bad = [], set(), 0, collections.Counter(), []
for path in sorted(list((ROOT / "data" / "source").glob("*.json")) + list((ROOT / "data" / "source").glob("*.csv"))):
    for setname, q in load_source(path):
        if q["subtopic"] not in sub_map:
            unmapped[q["subtopic"]] += 1; continue
        if len(q["options"]) != 4 or not (0 <= q["answer"] <= 3) or q["bloom"].lower() not in BLOOMS or len(set(q["options"])) != 4:
            bad.append((setname, q["question"][:60])); continue
        key = (re.sub(r"\s+", " ", q["question"].strip().lower()), tuple(sorted(o.strip().lower() for o in q["options"])))
        if key in seen:
            dups += 1; continue
        seen.add(key)
        mod, tid, ttitle, stitle = sub_map[q["subtopic"]]
        questions.append({"module": mod, "topic": tid, "subtopic": q["subtopic"], "bloom": q["bloom"].capitalize().replace("Analyse", "Analyze"),
                          "question": q["question"], "options": q["options"], "answer": q["answer"],
                          "explanation": q.get("explanation", ""), "source": setname})
for i, q in enumerate(questions): q["id"] = i
json.dump({"questions": questions}, open(ROOT / "data" / "quiz_bank.json", "w", encoding="utf-8"), ensure_ascii=False)
bysrc = collections.Counter(q["source"] for q in questions)
print("questions:", len(questions), dict(bysrc), "| duplicates dropped:", dups, "| unmapped:", dict(unmapped), "| invalid:", bad)
