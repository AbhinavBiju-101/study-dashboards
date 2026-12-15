"""Merge every .json / .csv question file in data/source/ into data/quiz_bank.json.
JSON file: {"questions":[...]} or a plain list. Each question:
  {"section" or "subtopic": ..., "bloom": "Apply", "question": "...", "options": ["..","..","..",".."],
   "answer": 0..3 | "A".."D", "explanation": "" (optional)}
Optional JSON fields: "code" (a program shown under the question), "lang" ("c" or "cpp"), "set" (e.g. "Set 1").
CSV columns: section,bloom,question,A,B,C,D,answer,explanation
`section` may be a syllabus subtopic id, or a subtopic/topic title (case-insensitive); unmapped sections are reported."""
import csv, json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
syl = json.loads((root / "data" / "syllabus.json").read_text(encoding="utf-8"))
by_id, by_title = {}, {}
for m in syl["modules"]:
    for t in m["topics"]:
        for s in t["subtopics"]:
            by_id[s["id"]] = (m["n"], t["id"], s["id"])
            by_title[s["title"].lower()] = by_id[s["id"]]
BLOOMS = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]


def load(p):
    if p.suffix == ".json":
        d = json.loads(p.read_text(encoding="utf-8"))
        return d["questions"] if isinstance(d, dict) else d
    rows = []
    for r in csv.DictReader(p.open(encoding="utf-8-sig")):
        rows.append({"section": r["section"], "bloom": r["bloom"], "question": r["question"],
                     "options": [r["A"], r["B"], r["C"], r["D"]], "answer": r["answer"], "explanation": r.get("explanation", "")})
    return rows


qs, seen, unmapped = [], set(), {}
for p in sorted((root / "data" / "source").glob("*")):
    if p.suffix not in (".json", ".csv"):
        continue
    for r in load(p):
        key = (r.get("subtopic") or r.get("section") or "").strip()
        loc = by_id.get(key) or by_title.get(key.lower())
        if not loc:
            unmapped[key] = unmapped.get(key, 0) + 1
            continue
        ans = r["answer"]
        ans = "ABCD".index(ans.strip().upper()) if isinstance(ans, str) else int(ans)
        norm = (" ".join(r["question"].split()) + "||" + r.get("code", "")).lower()
        if norm in seen:
            continue
        seen.add(norm)
        b = str(r.get("bloom", "")).strip().capitalize()
        qs.append({"module": loc[0], "topic": loc[1], "subtopic": loc[2], "bloom": b if b in BLOOMS else b,
                   "question": r["question"], "options": r["options"], "answer": ans,
                   "explanation": r.get("explanation", ""), "source": p.name,
                   "code": r.get("code", ""), "lang": r.get("lang", ""), "set": r.get("set", "")})
(root / "data" / "quiz_bank.json").write_text(json.dumps({"questions": qs}, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"quiz_bank.json: {len(qs)} questions; unmapped sections: {unmapped or 'none'}")
