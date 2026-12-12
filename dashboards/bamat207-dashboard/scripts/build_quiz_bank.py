"""Merge every *.json file in data/source/ into data/quiz_bank.json (no code change needed for new banks).

Each source file: {"questions":[{module,topic,subtopic,bloom,question,options[4],answer(index),explanation,source}]}
Exact duplicate questions are dropped. No bank supplied => quiz_bank.json has zero questions and the quiz stays hidden.
"""
import glob, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
seen, out = set(), []
for fp in sorted(glob.glob(os.path.join(ROOT, "data", "source", "*.json"))):
    for q in json.load(open(fp, encoding="utf-8")).get("questions", []):
        key = q["question"].strip().lower()
        if key in seen:
            continue
        seen.add(key); out.append(q)
json.dump({"questions": out}, open(os.path.join(ROOT, "data", "quiz_bank.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print("quiz_bank.json:", len(out), "questions")
