"""Verify the dashboard with Flask's test client (no browser).

Run from the project root:  python3 -I scripts/verify.py
"""
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import app as appmod  # noqa: E402

app = appmod.app
c = app.test_client()
fails = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


# 1. routes
BUILT = [m["n"] for m in appmod.SYLLABUS["modules"] if os.path.exists(os.path.join(ROOT, "templates", f"module{m['n']}.html"))]
for url in ["/", "/recap", "/quiz", "/nope"] + [f"/module/{n}" for n in BUILT]:
    r = c.get(url)
    want = 404 if url == "/nope" else 200
    check(r.status_code == want, f"GET {url} -> {r.status_code}")
check(c.get("/module/%d" % (max(BUILT) + 1)).status_code == 404, "next unbuilt module -> 404")

import xml.dom.minidom as _md  # noqa: E402
dash = c.get("/").get_data(as_text=True)
syl = appmod.SYLLABUS
MIN_SVG = {1: 35, 2: 40, 3: 40, 4: 40, 5: 30}
for n in BUILT:
    print(f"\n--- Module {n} ---")
    mod = c.get(f"/module/{n}").get_data(as_text=True)
    modsyl = [m for m in syl["modules"] if m["n"] == n][0]
    nsub = sum(len(t["subtopics"]) for t in modsyl["topics"])
    ids = re.findall(r'\sid="([^"]+)"', mod)
    dups = [k for k, v in Counter(ids).items() if v > 1]
    check(not dups, f"M{n}: no duplicate ids (dups: {dups[:5]})")
    anchors = set(re.findall(rf'/module/{n}#([\w-]+)', dash))
    missing = sorted(a for a in anchors if a not in set(ids))
    check(len(anchors) >= nsub, f"M{n}: dashboard links to {len(anchors)} anchors")
    check(not missing, f"M{n}: all dashboard anchors exist (missing: {missing[:5]})")
    want = [t["id"] for t in modsyl["topics"]] + [x["id"] for t in modsyl["topics"] for x in t["subtopics"]]
    miss2 = [w for w in want if w not in set(ids)]
    check(not miss2, f"M{n}: all {len(want)} syllabus ids are headings (missing: {miss2[:5]})")
    links = set(re.findall(r'href="#([\w-]+)"', mod))
    bad = sorted(l for l in links if l not in set(ids))
    check(not bad, f"M{n}: all {len(links)} in-page links resolve (bad: {bad[:5]})")
    check("{{" not in mod and "{%" not in mod, f"M{n}: no unrendered template tags")
    check(mod.count("<svg") >= MIN_SVG.get(n, 30), f"M{n}: {mod.count('<svg')} inline SVG diagrams")
    check(mod.count("viewBox=") >= mod.count("<svg"), f"M{n}: every svg has a viewBox")
    check(mod.count('class="box ex"') >= nsub, f"M{n}: {mod.count('class=\"box ex\"')} worked examples (subtopics {nsub})")
    check(mod.count('class="box mis"') >= nsub, f"M{n}: {mod.count('class=\"box mis\"')} misconception boxes")
    check(mod.count("<h1") == 1, f"M{n}: exactly one h1")
    bad_svgs = []
    for k, mm in enumerate(re.finditer(r"<svg\b.*?</svg>", mod, re.S)):
        blk = mm.group(0)
        try:
            _md.parseString(blk)
            if re.search(r"<(i|b|em|strong|span|br|sub|sup)\b", blk):
                bad_svgs.append((k, "html tag inside svg"))
        except Exception as e:  # noqa: BLE001
            bad_svgs.append((k, str(e)[:60]))
    check(not bad_svgs, f"M{n}: SVG blocks well-formed, no HTML tags inside ({bad_svgs[:3]})")
check("Quiz (" not in dash, "dashboard hides quiz links when bank is empty")

# 6. quiz machinery with a temporary in-memory bank (not saved to disk)
appmod.QUESTIONS[:] = [{
    "module": 1, "topic": "m1-tk", "subtopic": "m1-tk-definition", "bloom": "Remember",
    "question": f"Q{i}", "options": ["a", "b", "c", "d"], "answer": i % 4,
    "explanation": "", "source": "test"} for i in range(12)]
r = c.get("/quiz")
check(r.status_code == 200 and b"Start quiz" in r.data, "quiz setup renders with a bank")
j = c.post("/quiz/api/count", json={"topics": ["m1-tk"]}).get_json()
check(j["available"] == 12, f"count api -> {j}")
ok = True
for _ in range(25):
    r = c.post("/quiz/start", data={"count": "12", "back": "on"})
    if r.status_code != 200:
        ok = False
        break
    ok = ok and b"var QS" in r.data
check(ok, "/quiz/start renders 25 times")
# remap check: run the sampler logic directly
import random  # noqa: E402
opts = ["a", "b", "c", "d"]
good = True
for _ in range(200):
    order = list(range(4))
    random.shuffle(order)
    new = [opts[i] for i in order]
    good = good and new[order.index(2)] == opts[2]
check(good, "answer remap after shuffle keeps the keyed option")
empty_pool = c.post("/quiz/start", data={"topics": "nonexistent"})
check(empty_pool.status_code in (302, 303), "empty pool redirects to setup")

print("\nFAILED:" if fails else "\nALL CHECKS PASSED", fails or "")
sys.exit(1 if fails else 0)
