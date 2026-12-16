import re, json, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from app import app
c = app.test_client()
ok = True
def fail(msg):
    global ok; ok = False; print("FAIL:", msg)
syl = json.load(open(pathlib.Path(__file__).parent.parent / "data/syllabus.json"))
for u in ["/", "/quiz"] + [f"/module/{n}" for n in range(1, 7)]:
    if c.get(u).status_code != 200: fail(u)
if c.get("/module/9").status_code != 404: fail("404 expected")
html = ""
built = [m for m in syl["modules"] if m["built"]]
for m in built: html += c.get(f"/module/{m['n']}").get_data(as_text=True)
ids = re.findall(r'\sid="([^"]+)"', html)
dups = []
for m in built:
    pid = re.findall(r'\sid="([^"]+)"', c.get(f"/module/{m['n']}").get_data(as_text=True))
    dups += [(m['n'], k) for k, v in collections.Counter(pid).items() if v > 1]
if dups: fail(f"duplicate ids {dups}")
index = c.get("/").get_data(as_text=True)
anchors = set(re.findall(r'/module/\d#([\w-]+)', index))
for a in anchors:
    if a not in ids: fail(f"dashboard anchor missing on notes page: {a}")
want = {t["id"] for m in syl["modules"] for t in m["topics"]} | {s["id"] for m in syl["modules"] for t in m["topics"] for s in t["subtopics"]}
for w in want:
    if w not in ids: fail(f"syllabus id has no heading: {w}")
    if w not in anchors: fail(f"syllabus id not linked from dashboard: {w}")
for a, b in re.findall(r'<svg[^>]*>', html) and [(0, 0)]:
    pass
n_svg = len(re.findall(r'<svg ', html)); n_vb = len(re.findall(r'<svg [^>]*viewBox', html))
if n_svg != n_vb: fail("svg without viewBox")
# --- quiz checks ---
bank = json.load(open(pathlib.Path(__file__).parent.parent / "data/quiz_bank.json"))["questions"]
subs = {x["id"] for m in syl["modules"] for t in m["topics"] for x in t["subtopics"]}
for q in bank:
    if q["subtopic"] not in subs or len(q["options"]) != 4 or not (0 <= q["answer"] <= 3): fail(f"bad bank item {q.get('id')}")
cnt = collections.Counter(q["subtopic"] for q in bank)
thin = [k for k, v in cnt.items() if v < 5]
if thin: fail(f"subtopics with fewer than 5 questions: {thin}")
r = c.post("/quiz/start", data={"sub": list(cnt)[:3], "bloom": ["Remember","Apply"], "qset": sorted({q["source"] for q in bank}), "n": "5"})
if r.status_code != 200 or "const Q" not in r.get_data(as_text=True): fail("quiz start failed")
if c.get("/quiz").status_code != 200: fail("quiz setup")
print("quiz bank:", len(bank), "questions over", len(cnt), "subtopics")
print("anchors", len(anchors), "svgs", n_svg, "ids", len(ids))
print("ALL OK" if ok else "PROBLEMS")
