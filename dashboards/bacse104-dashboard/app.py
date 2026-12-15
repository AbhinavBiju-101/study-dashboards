"""BACSE104 study dashboard (Flask). Exposes `app` so a hub can mount it under a URL prefix.
All links use url_for / relative paths."""
import json
import pathlib
import random

from flask import Flask, abort, redirect, render_template, request, url_for

from notes_loader import module_notes

ROOT = pathlib.Path(__file__).resolve().parent
app = Flask(__name__)


def syllabus():
    return json.loads((ROOT / "data" / "syllabus.json").read_text(encoding="utf-8"))


def bank():
    p = ROOT / "data" / "quiz_bank.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("questions", [])


def counts():
    """question counts per subtopic / topic / module"""
    c = {}
    for q in bank():
        for k in (q["subtopic"], q["topic"], f"m{q['module']}"):
            c[k] = c.get(k, 0) + 1
    return c


@app.context_processor
def inject():
    s = syllabus()
    return {"course": s["course"], "modules": s["modules"], "qcount": counts(), "has_quiz": bool(bank())}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/module/<int:n>")
def module(n):
    mods = syllabus()["modules"]
    m = next((x for x in mods if x["n"] == n), None)
    if not m:
        abort(404)
    prev_m = next((x for x in mods if x["n"] == n - 1), None)
    next_m = next((x for x in mods if x["n"] == n + 1), None)
    if not m["available"]:
        return render_template("pending.html", m=m, prev_m=prev_m, next_m=next_m)
    return render_template("module.html", m=m, prev_m=prev_m, next_m=next_m, body=module_notes(n))


@app.route("/recap")
def recap():
    return render_template("recap.html")


def meta():
    """id -> titles, used by the quiz pages for labels"""
    m = {"modules": {}, "topics": {}, "subs": {}}
    for mod in syllabus()["modules"]:
        m["modules"][str(mod["n"])] = mod["short"]
        for t in mod["topics"]:
            m["topics"][t["id"]] = t["title"]
            for sb in t["subtopics"]:
                m["subs"][sb["id"]] = sb["title"]
    return m


@app.route("/quiz")
def quiz_setup():
    qmeta = [{"s": q["subtopic"], "b": q["bloom"], "t": q.get("set", "")} for q in bank()]
    qsets = sorted({q.get("set", "") for q in bank() if q.get("set")})
    return render_template("quiz_setup.html", qmeta=qmeta, qsets=qsets, pre={
        "module": request.args.get("module", ""), "topic": request.args.get("topic", ""),
        "subtopic": request.args.get("subtopic", "")}, msg=request.args.get("msg", ""))


@app.route("/quiz/start", methods=["POST"])
def quiz_start():
    subs = set(request.form.getlist("sub"))
    blooms = set(request.form.getlist("bloom"))
    sets = set(request.form.getlist("set"))
    try:
        want = max(1, int(request.form.get("count", "10")))
    except ValueError:
        want = 10
    pool = [q for q in bank() if q["subtopic"] in subs and (not blooms or q["bloom"] in blooms) and (not sets or q.get("set") in sets)]
    if not pool:
        return redirect(url_for("quiz_setup", msg="No questions match that selection."))
    picked = random.sample(pool, min(want, len(pool)))
    out = []
    for q in picked:
        order = list(range(len(q["options"])))
        random.shuffle(order)
        out.append({**q, "options": [q["options"][i] for i in order], "answer": order.index(q["answer"])})
    return render_template("quiz_run.html", questions=out, back=request.form.get("back") == "1", meta=meta())


@app.errorhandler(404)
def nf(e):
    return render_template("pending.html", m=None, prev_m=None, next_m=None), 404


if __name__ == "__main__":
    app.run(debug=True, port=5004)
