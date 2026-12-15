"""Verification: routes, anchors, duplicate ids, section structure, every worked C example compiled and run,
quiz sampling/shuffling with a temporary fixture bank. Run from the project root: python scripts/verify.py"""
import json, pathlib, re, subprocess, sys, tempfile

root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))
import app as appmod  # noqa: E402
from notes_loader import module_files  # noqa: E402

fails = []
# subtopics that are table-driven or share the figure of the neighbouring subtopic (swap panels live in 8.2)
NOFIG = {'m1-basics-reserved', 'm1-io-char', 'm1-functions-cbr'}
def check(ok, msg):
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok: fails.append(msg)

c = appmod.app.test_client()
# 1. routes
for url in ["/", "/module/1", "/module/2", "/module/6", "/recap", "/quiz"]:
    check(c.get(url).status_code == 200, f"GET {url} -> 200")
check(c.get("/module/7").status_code == 404, "GET /module/7 -> 404")

syl = json.loads((root / "data" / "syllabus.json").read_text(encoding="utf-8"))
# 2-4. per available module: anchors, ids, teaching boxes, compile+run every worked example
home = c.get("/").get_data(as_text=True)
check("Show subtopics" in home and "expandAll" in home, "dashboard has expand toggles")
mods = [m for m in syl["modules"] if m["available"]]
# subtopics that are table-driven or share the figure of a neighbouring subtopic
NOFIG = {'m1-basics-reserved', 'm1-io-char', 'm1-functions-cbr', 'm2-unions-compare', 'm2-pointers-functions', 'm2-structs-functions', 'm3-static-func', 'm3-friend-class', 'm4-ctorinh-args', 'm4-opover-friend', 'm4-opover-rules'}
total_examples = 0
for m in mods:
    n = m["n"]
    page = c.get(f"/module/{n}").get_data(as_text=True)
    ids = re.findall(r'\sid="([^"]+)"', page)
    dups = sorted({i for i in ids if ids.count(i) > 1})
    check(not dups, f"M{n}: no duplicate ids {dups}")
    want = [t["id"] for t in m["topics"]] + [s_["id"] for t in m["topics"] for s_ in t["subtopics"]] + [f"m{n}-selftest"]
    missing = [w for w in want if w not in ids]
    check(not missing, f"M{n}: all {len(want)} syllabus anchors exist {missing}")
    links = set(re.findall(rf'/module/{n}#([a-z0-9-]+)', home))
    check(links and all(l in ids for l in links), f"M{n}: dashboard links ({len(links)}) resolve to anchors")
    raw = "\n".join(f.read_text(encoding="utf-8") for f in module_files(n))
    for p_ in re.split(r'(?=<h3 id=")', raw)[1:]:
        sid = re.match(r'<h3 id="([^"]+)"', p_).group(1)
        need = ['box def', 'box ex', 'box mis', 'class="fig"']
        miss = [x for x in need if x not in p_ and not (x == 'class="fig"' and sid in NOFIG)]
        check(not miss, f"{sid}: def/example/misconception/figure {miss or ''}")
    used = set(re.findall(r'<!--svg:([a-z0-9_]+)-->', raw))
    have = {p_.stem for p_ in (root / "notes" / "diagrams").glob("*.svg")}
    check(used <= have, f"M{n}: all {len(used)} referenced diagrams exist {sorted(used - have)}")
    svgs = "".join(re.findall(r'<svg.*?</svg>', page, re.S))
    check(svgs.count('<svg ') == len(used) == len(re.findall(r'<svg [^>]*viewBox=', svgs)), f"M{n}: every inlined svg has a viewBox")
    blocks = re.findall(r'<pre class="code(?: cpp)?" data-run([^>]*)>(.*?)</pre>\s*<pre class="out">(.*?)</pre>', raw, re.S)
    print(f"M{n}: {len(blocks)} runnable examples")
    total_examples += len(blocks)
    for i, (attrs, code, out) in enumerate(blocks, 1):
        inp = (re.search(r'data-in="([^"]*)"', attrs) or [None, ""])[1]
        args = (re.search(r'data-args="([^"]*)"', attrs) or [None, ""])[1].split()
        with tempfile.TemporaryDirectory() as d:
            cpp = "data-cpp" in attrs
            src = pathlib.Path(d, "p.cpp" if cpp else "p.c"); src.write_text(code.strip("\n") + "\n")
            cc = ["g++", "-std=c++17"] if cpp else ["gcc", "-std=gnu11"]
            r = subprocess.run(cc + ["-Wall", "-fsanitize=address,undefined", "-o", f"{d}/p", str(src)], capture_output=True, text=True)
            if r.returncode:
                check(False, f"M{n} example {i} compiles: {r.stderr[:400]}"); continue
            run = subprocess.run([f"{d}/p", *args], input=inp.replace("\\n", "\n"), capture_output=True, text=True, timeout=10, cwd=d)
            got = [l.rstrip() for l in run.stdout.strip("\n").split("\n")]
            exp = [l.rstrip() for l in out.strip("\n").split("\n")]
            ok = got == exp and run.returncode == 0 and not run.stderr.strip()
            check(ok, f"M{n} example {i} output matches, no sanitizer errors" + ("" if ok else f"\n   expected {exp}\n   got      {got}\n   rc={run.returncode} stderr={run.stderr[:300]}"))
            warn = [l for l in r.stderr.splitlines() if "warning" in l]
            if warn: print("   warnings:", warn[:2])

# 5. quiz machinery with a temporary fixture bank (the real bank is empty)
m1 = next(m for m in syl["modules"] if m["n"] == 1)
sub = m1["topics"][0]["subtopics"][0]
fx = [{"module": 1, "topic": m1["topics"][0]["id"], "subtopic": sub["id"], "bloom": b, "question": f"Q{i}",
       "options": ["w1", "w2", "right", "w3"], "answer": 2, "explanation": "", "source": "fixture"}
      for i, b in enumerate(["Remember", "Apply", "Analyze", "Create", "Understand", "Evaluate"])]
orig = appmod.bank
appmod.bank = lambda: fx
page = c.get("/quiz").get_data(as_text=True)
check('class="ps"' in page and "Bloom levels" in page, "quiz setup renders with fixture")
r = c.post("/quiz/start", data={"sub": [sub["id"]], "bloom": ["Remember", "Apply", "Analyze", "Create", "Understand", "Evaluate"], "count": "4", "back": "1"})
check(r.status_code == 200 and "window.QUIZ" in r.get_data(as_text=True), "POST /quiz/start renders the quiz")
qs = json.loads(re.search(r"window\.QUIZ=(\{.*?\});\s*window\.META", r.get_data(as_text=True).replace("\n", ""), re.S).group(1))["questions"]
check(len(qs) == 4, "count honoured (4 sampled)")
check(all(q["options"][q["answer"]] == "right" for q in qs), "answer index remapped correctly after shuffle")
r2 = c.post("/quiz/start", data={"sub": [sub["id"]], "count": "99"})
n2 = len(json.loads(re.search(r"window\.QUIZ=(\{.*?\});\s*window\.META", r2.get_data(as_text=True).replace("\n", ""), re.S).group(1))["questions"])
check(n2 == 6, "count capped by availability (6)")
orders = {tuple(q["options"]) for _ in range(12) for q in json.loads(re.search(r"window\.QUIZ=(\{.*?\});\s*window\.META", c.post("/quiz/start", data={"sub": [sub["id"]], "count": "1"}).get_data(as_text=True).replace("\n", ""), re.S).group(1))["questions"]}
check(len(orders) > 1, "options are shuffled between attempts")
r3 = c.post("/quiz/start", data={"sub": ["nope"], "count": "3"})
check(r3.status_code == 302, "empty selection redirects back to setup")
appmod.bank = orig
# 6. the real bundled question bank
real = appmod.bank()
if real:
    per = {}
    for q in real: per.setdefault(q["subtopic"], []).append(q)
    all_subs = [s_["id"] for m in syl["modules"] if m["n"] <= 5 for t in m["topics"] for s_ in t["subtopics"]]
    check(set(per) == set(all_subs), f"real bank covers all {len(all_subs)} Module 1-5 subtopics")
    check(all(len(per[s_]) >= 10 for s_ in all_subs), "at least 10 questions per subtopic (two sets of 5)")
    check(all(len(q["options"]) == 4 and 0 <= q["answer"] < 4 and len(set(q["options"])) == 4 for q in real), "every question has 4 distinct options and a valid key")
    check({q.get("set") for q in real} == {"Set 1", "Set 2"}, "both sets are present")
    check(all(q["bloom"] in ("Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create") for q in real), "all Bloom levels valid")
    page = c.get("/quiz").get_data(as_text=True)
    check('class="pset"' in page and "Question sets" in page, "quiz setup offers the set filter")
    r = c.post("/quiz/start", data={"sub": [all_subs[0]], "set": ["Set 2"], "count": "5"})
    got = json.loads(re.search(r"window\.QUIZ=(\{.*?\});\s*window\.META", r.get_data(as_text=True).replace("\n", ""), re.S).group(1))["questions"]
    check(len(got) == 5 and all(q["set"] == "Set 2" for q in got), "set filter works in /quiz/start")
print("\nRESULT:", "ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
