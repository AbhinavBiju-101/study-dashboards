"""BAMAT207 Probability and Statistics - illustrated study dashboard (Module 1 built).

Run:  python app.py      (http://127.0.0.1:5007)
The hub can mount `app`. Only url_for / relative links are used, so a URL prefix works.
"""
import json
import os
import random

from flask import Flask, abort, render_template, request

ROOT = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)


def load_json(rel, default):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def syllabus():
    return load_json("data/syllabus.json", {"course": {}, "modules": []})


def bank():
    return load_json("data/quiz_bank.json", {"questions": []}).get("questions", [])


def built_modules():
    return [m for m in syllabus()["modules"] if m.get("built")]


@app.context_processor
def inject_globals():
    s = syllabus()
    return {"course": s["course"], "all_modules": s["modules"], "has_quiz": len(bank()) > 0}


@app.route("/")
def index():
    counts = {}
    for q in bank():
        counts[q["subtopic"]] = counts.get(q["subtopic"], 0) + 1
    tcounts = {}
    for sid, c in counts.items():
        t = "-".join(sid.split("-")[:2])
        tcounts[t] = tcounts.get(t, 0) + c
    return render_template("index.html", counts=counts, tcounts=tcounts)


@app.route("/module/<int:n>")
def module(n):
    mods = {m["n"]: m for m in syllabus()["modules"]}
    if n not in mods:
        abort(404)
    m = mods[n]
    built = [x["n"] for x in built_modules()]
    prev_n = max([b for b in built if b < n], default=None)
    next_n = min([b for b in built if b > n], default=None)
    tpl = f"module{n}.html" if m.get("built") else "module_pending.html"
    return render_template(tpl, m=m, prev_n=prev_n, next_n=next_n)


@app.route("/practice")
def practice():
    data = load_json("data/practice.json", {"problems": []})
    mods = {m["n"]: m for m in syllabus()["modules"]}
    groups = []
    for n in sorted({p["module"] for p in data["problems"]}):
        groups.append({"n": n, "title": mods.get(n, {}).get("title", ""), "items": [p for p in data["problems"] if p["module"] == n]})
    return render_template("practice.html", groups=groups, total=len(data["problems"]))


@app.route("/recap")
def recap():
    return render_template("recap.html")


@app.route("/quiz")
def quiz_setup():
    qs = bank()
    counts = {}
    for q in qs:
        counts[q["subtopic"]] = counts.get(q["subtopic"], 0) + 1
    blooms = sorted({q.get("bloom", "") for q in qs if q.get("bloom")})
    pre = {k: request.args.get(k, "") for k in ("module", "topic", "subtopic")}
    return render_template("quiz_setup.html", counts=counts, blooms=blooms, total=len(qs), pre=pre)


@app.route("/quiz/start", methods=["POST"])
def quiz_start():
    qs = bank()
    subs = set(request.form.getlist("sub"))
    blooms = set(request.form.getlist("bloom"))
    pool = [q for q in qs if (not subs or q["subtopic"] in subs) and (not blooms or q.get("bloom") in blooms)]
    try:
        n = int(request.form.get("count", "10"))
    except ValueError:
        n = 10
    n = max(1, min(n, len(pool))) if pool else 0
    picked = random.sample(pool, n) if n else []
    out = []
    for i, q in enumerate(picked):
        order = list(range(len(q["options"])))
        random.shuffle(order)  # shuffled per attempt; the client reshuffles every time a question is shown
        out.append({
            "id": i, "module": q["module"], "topic": q["topic"], "subtopic": q["subtopic"], "bloom": q.get("bloom", ""),
            "question": q["question"], "options": [q["options"][j] for j in order],
            "answer": order.index(q["answer"]), "explanation": q.get("explanation", ""),
        })
    back = request.form.get("back") == "1"
    titles = {}
    for m in syllabus()["modules"]:
        for t in m["topics"]:
            titles[t["id"]] = t["title"]
            for sb in t["subtopics"]:
                titles[sb["id"]] = sb["title"]
    return render_template("quiz_run.html", questions=out, back=back, titles=titles)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5007, debug=False)
