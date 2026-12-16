import json, pathlib, random, collections
from flask import Flask, render_template, abort, request

BASE = pathlib.Path(__file__).parent
app = Flask(__name__)
_cache = {}

def _load(name):
    p = BASE / "data" / name
    mt = p.stat().st_mtime if p.exists() else 0
    if _cache.get(name, (None,))[0] != mt:
        _cache[name] = (mt, json.loads(p.read_text(encoding="utf-8")) if p.exists() else {})
    return _cache[name][1]

def load():
    return _load("syllabus.json")

def bank():
    return _load("quiz_bank.json").get("questions", [])

def counts():
    sub, top, mod = collections.Counter(), collections.Counter(), collections.Counter()
    for q in bank():
        sub[q["subtopic"]] += 1; top[q["topic"]] += 1; mod[q["module"]] += 1
    return sub, top, mod

@app.context_processor
def inject():
    s = load()
    qs, qt, qm = counts()
    return dict(course=s, modules=s["modules"], qs=qs, qt=qt, qm=qm, has_quiz=bool(bank()))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/module/<int:n>")
def module(n):
    mods = load()["modules"]
    m = next((x for x in mods if x["n"] == n), None)
    if not m:
        abort(404)
    prev_m = next((x for x in mods if x["n"] == n - 1), None)
    next_m = next((x for x in mods if x["n"] == n + 1), None)
    tpl = f"module{n}.html" if m["built"] else "module_stub.html"
    return render_template(tpl, m=m, prev_m=prev_m, next_m=next_m)

@app.route("/quiz")
def quiz():
    qs = bank()
    if not qs:
        return render_template("quiz_none.html")
    syl = load()
    sets = sorted({q["source"] for q in qs})
    blooms = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
    # counts[sub][bloom][set]
    cnt = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(int)))
    for q in qs:
        cnt[q["subtopic"]][q["bloom"]][q["source"]] += 1
    tree = []
    for m in syl["modules"]:
        topics = []
        for t in m["topics"]:
            subs = [dict(id=s["id"], title=s["title"]) for s in t["subtopics"] if s["id"] in cnt]
            if subs:
                topics.append(dict(id=t["id"], title=t["title"], subs=subs))
        if topics:
            tree.append(dict(n=m["n"], title=m["title"], topics=topics))
    return render_template("quiz_setup.html", tree=tree, counts=cnt, sets=sets, blooms=blooms, total=len(qs))

@app.route("/quiz/start", methods=["POST"])
def quiz_start():
    qs = bank()
    subs = set(request.form.getlist("sub"))
    blooms = set(request.form.getlist("bloom"))
    sets = set(request.form.getlist("qset"))
    pool = [q for q in qs if q["subtopic"] in subs and q["bloom"] in blooms and q["source"] in sets]
    if not pool:
        return render_template("quiz_none.html", empty=True)
    try:
        n = int(request.form.get("n", 20))
    except ValueError:
        n = 20
    n = max(1, min(n, len(pool)))
    back = request.form.get("back") == "on"
    syl = load()
    titles = {}
    for m in syl["modules"]:
        for t in m["topics"]:
            for s in t["subtopics"]:
                titles[s["id"]] = (m["n"], t["title"], s["title"])
    picked = random.sample(pool, n)
    out = []
    for q in picked:
        order = list(range(4)); random.shuffle(order)
        mn, tt, st = titles[q["subtopic"]]
        out.append(dict(q=q["question"], o=[q["options"][i] for i in order], a=order.index(q["answer"]),
                        mod=mn, top=tt, sub=q["subtopic"], subt=st, bloom=q["bloom"], set=q["source"],
                        ex=q.get("explanation", "")))
    return render_template("quiz_run.html", qdata=out, back=back)

if __name__ == "__main__":
    app.run(debug=True, port=5105)
