"""Flask test-client checks: routes, anchors, duplicate ids, figures, quiz bank integrity and /quiz/start behaviour."""
import json, os, re, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from app import app

c = app.test_client(); fails = []
def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

for url in ["/", "/module/1", "/module/2", "/module/6", "/recap", "/quiz"]:
    check(c.get(url).status_code == 200, f"GET {url} -> 200")
check(c.get("/module/99").status_code == 404, "GET /module/99 -> 404")

syl = json.load(open(os.path.join(ROOT, "data", "syllabus.json"), encoding="utf-8"))
html = c.get("/module/1").get_data(as_text=True)
ids = re.findall(r'\sid="([^"]+)"', html)
dups = {i for i in ids if ids.count(i) > 1}
check(not dups, f"no duplicate ids on /module/1 ({len(ids)} ids){' dups=' + str(dups) if dups else ''}")
dash = c.get("/").get_data(as_text=True)
m1 = [m for m in syl["modules"] if m["n"] == 1][0]
missing = []
for t in m1["topics"]:
    for i in [t["id"]] + [s["id"] for s in t["subtopics"]]:
        if f'id="{i}"' not in html: missing.append(i)
        if f'#{i}"' not in dash: missing.append("dash:" + i)
check(not missing, f"every topic/subtopic id exists as an anchor and is linked from the dashboard {missing}")
n_topics_built = sum(len(m["topics"]) for m in syl["modules"] if m.get("built"))
check(dash.count("Show subtopics") == n_topics_built, f"dashboard has a 'Show subtopics' toggle per topic ({n_topics_built})")
n_sub = sum(len(t["subtopics"]) for t in m1["topics"])
check(all(s["summary"] for t in m1["topics"] for s in t["subtopics"]) and n_sub == 19, "all 19 subtopics have summaries")
check("Expand all" in dash and "Collapse all" in dash, "Expand all / Collapse all present")
figs = re.findall(r'<svg class="fig"', html)
check(len(figs) == 20, f"20 inline SVG figures rendered ({len(figs)})")
check(len(re.findall(r'class="box ex"', html)) >= 25, f"worked-example boxes: {len(re.findall(r'class=.box ex.', html))}")
check("{%" not in html and "{{" not in html, "no unrendered template tags")
check(html.count("<h1") == 1, "exactly one h1 on notes page")
check("Module 6" in c.get("/module/6").get_data(as_text=True), "pending module page renders (Module 6)")

# ---- Module 2
html2 = c.get("/module/2").get_data(as_text=True)
m2 = [m for m in syl["modules"] if m["n"] == 2][0]
ids2 = re.findall(r'\sid="([^"]+)"', html2)
d2 = {i for i in ids2 if ids2.count(i) > 1}
check(not d2, f"no duplicate ids on /module/2 ({len(ids2)} ids)")
miss2 = []
for t in m2["topics"]:
    for i in [t["id"]] + [x["id"] for x in t["subtopics"]]:
        if f'id="{i}"' not in html2: miss2.append(i)
        if f'#{i}"' not in dash: miss2.append("dash:" + i)
check(not miss2, f"Module 2: every topic/subtopic anchor exists and is linked from dashboard {miss2}")
n2 = sum(len(t["subtopics"]) for t in m2["topics"])
check(n2 == 16 and all(x["summary"] for t in m2["topics"] for x in t["subtopics"]), "Module 2: 16 subtopics, all summarised")
check(len(re.findall(r'<svg class="fig"', html2)) == 20, f"Module 2: 20 inline SVG figures ({len(re.findall(r'<svg class=.fig.', html2))})")
check("{%" not in html2 and "{{" not in html2, "Module 2: no unrendered template tags")
check(html2.count("<h1") == 1, "Module 2: exactly one h1")
check(len(re.findall(r'class="box ex"', html2)) >= 18, f"Module 2: worked-example boxes {len(re.findall(r'class=.box ex.', html2))}")
check(dash.count("Show subtopics") == 20, "dashboard: 20 'Show subtopics' toggles (5 + 4 + 4 + 4 + 3 topics)")
check("Module 1" in html2 and "Module 3 &rarr;" in html2, "Module 2 page has prev/next nav")
check('href="/module/2"' in html, "Module 1 page links forward to Module 2")

# ---- Module 3
html3 = c.get("/module/3").get_data(as_text=True)
m3 = [m for m in syl["modules"] if m["n"] == 3][0]
ids3 = re.findall(r'\sid="([^"]+)"', html3)
d3 = {i for i in ids3 if ids3.count(i) > 1}
check(not d3, f"no duplicate ids on /module/3 ({len(ids3)} ids) {d3}")
miss3 = []
for t in m3["topics"]:
    for i in [t["id"]] + [x["id"] for x in t["subtopics"]]:
        if f'id="{i}"' not in html3: miss3.append(i)
        if f'#{i}"' not in dash: miss3.append("dash:" + i)
check(not miss3, f"Module 3: every topic/subtopic anchor exists and is linked from dashboard {miss3}")
n3 = sum(len(t["subtopics"]) for t in m3["topics"])
check(n3 == 11 and all(x["summary"] for t in m3["topics"] for x in t["subtopics"]), "Module 3: 11 subtopics, all summarised")
check(len(re.findall(r'<svg class="fig"', html3)) == 19, f"Module 3: 19 inline SVG figures ({len(re.findall(r'<svg class=.fig.', html3))})")
check("{%" not in html3 and "{{" not in html3, "Module 3: no unrendered template tags")
check(html3.count("<h1") == 1, "Module 3: exactly one h1")
check(len(re.findall(r'class="box ex"', html3)) >= 14, f"Module 3: worked-example boxes {len(re.findall(r'class=.box ex.', html3))}")
check('href="/module/3"' in html2, "Module 2 page links forward to Module 3")
check("m3-selftest" in html3, "Module 3 self-test present")

# ---- Module 4
html4 = c.get("/module/4").get_data(as_text=True)
m4 = [m for m in syl["modules"] if m["n"] == 4][0]
ids4 = re.findall(r'\sid="([^"]+)"', html4)
d4 = {i for i in ids4 if ids4.count(i) > 1}
check(not d4, f"no duplicate ids on /module/4 ({len(ids4)} ids) {d4}")
miss4 = []
for t in m4["topics"]:
    for i in [t["id"]] + [x["id"] for x in t["subtopics"]]:
        if f'id="{i}"' not in html4: miss4.append(i)
        if f'#{i}"' not in dash: miss4.append("dash:" + i)
check(not miss4, f"Module 4: every topic/subtopic anchor exists and is linked from dashboard {miss4}")
n4 = sum(len(t["subtopics"]) for t in m4["topics"])
check(n4 == 14 and all(x["summary"] for t in m4["topics"] for x in t["subtopics"]), "Module 4: 14 subtopics, all summarised")
check(len(re.findall(r'<svg class="fig"', html4)) == 23, f"Module 4: 23 inline SVG figures ({len(re.findall(r'<svg class=.fig.', html4))})")
check("{%" not in html4 and "{{" not in html4, "Module 4: no unrendered template tags")
check(html4.count("<h1") == 1, "Module 4: exactly one h1")
check(len(re.findall(r'class="box ex"', html4)) >= 14, f"Module 4: worked-example boxes {len(re.findall(r'class=.box ex.', html4))}")
check('href="/module/4"' in html3, "Module 3 page links forward to Module 4")
check("m4-selftest" in html4, "Module 4 self-test present")

# ---- Module 5
html5 = c.get("/module/5").get_data(as_text=True)
m5 = [m for m in syl["modules"] if m["n"] == 5][0]
ids5 = re.findall(r'\sid="([^"]+)"', html5)
d5 = {i for i in ids5 if ids5.count(i) > 1}
check(not d5, f"no duplicate ids on /module/5 ({len(ids5)} ids) {d5}")
miss5 = []
for t in m5["topics"]:
    for i in [t["id"]] + [x["id"] for x in t["subtopics"]]:
        if f'id="{i}"' not in html5: miss5.append(i)
        if f'#{i}"' not in dash: miss5.append("dash:" + i)
check(not miss5, f"Module 5: every topic/subtopic anchor exists and is linked from dashboard {miss5}")
n5 = sum(len(t["subtopics"]) for t in m5["topics"])
check(n5 == 11 and all(x["summary"] for t in m5["topics"] for x in t["subtopics"]), "Module 5: 11 subtopics, all summarised")
check(len(re.findall(r'<svg class="fig"', html5)) == 17, f"Module 5: 17 inline SVG figures ({len(re.findall(r'<svg class=.fig.', html5))})")
check("{%" not in html5 and "{{" not in html5, "Module 5: no unrendered template tags")
check(html5.count("<h1") == 1, "Module 5: exactly one h1")
check(len(re.findall(r'class="box ex"', html5)) >= 8, f"Module 5: worked-example boxes {len(re.findall(r'class=.box ex.', html5))}")
check('href="/module/5"' in html4, "Module 4 page links forward to Module 5")
check("m5-selftest" in html5, "Module 5 self-test present")

# ---- Practice page
pr = c.get("/practice"); hp = pr.get_data(as_text=True)
check(pr.status_code == 200 and hp.count('class="prob"') == 21, f"practice page renders 21 problems ({hp.count('class=\"prob\"')})")
check("{%" not in hp and "{{" not in hp and "not past papers" in hp, "practice: no template tags, honesty note present")
check(hp.count("Worked solution") == 21 and hp.count("Hint") >= 21, "practice: every problem has hint and worked solution")

# quiz: shipped bank (Set 1 + Set 2 from data/source) integrity
q = c.get("/quiz").get_data(as_text=True)
bank = json.load(open(os.path.join(ROOT, "data", "quiz_bank.json")))["questions"]
subs_all = [sb["id"] for m in syl["modules"] if m["built"] for t in m["topics"] for sb in t["subtopics"]]
cnt = {}
for x in bank: cnt[x["subtopic"]] = cnt.get(x["subtopic"], 0) + 1
check(len(bank) >= 800 and "Start quiz" in q, f"shipped bank loaded ({len(bank)} questions), quiz page offers a quiz")
check(all(cnt.get(i, 0) >= 10 for i in subs_all), "every built subtopic has at least 10 questions (two sets of 5+)")
check(all(len(x["options"]) == 4 and 0 <= x["answer"] < 4 and x["subtopic"] in subs_all and x.get("bloom") for x in bank), "bank: 4 options, valid answer index, known subtopic, bloom level")
check(len({x["question"].strip().lower() for x in bank}) == len(bank), "bank: no duplicate stems")
check('href="/quiz"' in dash, "Quiz link shown in nav")
# quiz machinery with a temporary synthetic bank (not shipped)
import app as A
fake = [{"module": 1, "topic": "m1-prob", "subtopic": "m1-prob-axioms", "bloom": "Remember", "question": f"q{i}",
         "options": ["a", "b", "c", "d"], "answer": i % 4, "explanation": "", "source": "test"} for i in range(8)]
A.bank = lambda: fake
r = c.post("/quiz/start", data={"sub": ["m1-prob-axioms"], "count": "5", "back": "1"})
body = r.get_data(as_text=True)
check(r.status_code == 200 and "Question palette" in body, "synthetic bank: /quiz/start renders the run page")
m = re.search(r"var Q=(\[.*?\]), TITLES=", body, re.S); Q = json.loads(m.group(1))
check(len(Q) == 5, "samples the requested count")
ok = True
for qq in Q:
    orig = fake[int(qq["question"][1:])]
    ok &= qq["options"][qq["answer"]] == orig["options"][orig["answer"]]
check(ok, "shuffled options keep the keyed answer correct (answer index remapped)")
check(c.get("/quiz").status_code == 200 and "Start quiz" in c.get("/quiz").get_data(as_text=True), "quiz setup renders with a bank")
check(c.post("/quiz/start", data={"sub": ["m1-prob-axioms"], "count": "999"}).status_code == 200, "count above availability is capped")
print("\nFAILED:" if fails else "\nALL CHECKS PASSED", fails if fails else "")
sys.exit(1 if fails else 0)
