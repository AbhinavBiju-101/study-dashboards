"""BAHUM101 India Studies - illustrated notes dashboard (Module 1).

Exposes `app` so a study hub can mount it. All links use url_for / relative paths
so it works under a URL prefix.
"""
import json
import os
import random

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False


def _load(name, default):
    path = os.path.join(BASE, "data", name)
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


SYLLABUS = _load("syllabus.json", {"course": {}, "modules": []})
BANK = _load("quiz_bank.json", {"questions": []})
QUESTIONS = BANK.get("questions", [])


def _has_notes(n):
    return os.path.exists(os.path.join(BASE, "templates", f"module{n}.html"))


for _m in SYLLABUS["modules"]:
    _m["has_notes"] = _has_notes(_m["n"])


def module_or_404(n):
    for m in SYLLABUS["modules"]:
        if m["n"] == n and m["has_notes"]:
            return m
    abort(404)


def question_counts():
    """Counts of questions per module / topic / subtopic id."""
    counts = {}
    for q in QUESTIONS:
        for key in (f"m{q['module']}", q.get("topic"), q.get("subtopic")):
            if key:
                counts[key] = counts.get(key, 0) + 1
    return counts


@app.context_processor
def inject_globals():
    avail = [m for m in SYLLABUS["modules"] if m["has_notes"]]
    return {
        "course": SYLLABUS.get("course", {}),
        "modules": SYLLABUS["modules"],
        "upcoming": SYLLABUS.get("upcoming", []),
        "avail_modules": avail,
        "has_quiz": len(QUESTIONS) > 0,
    }


@app.route("/")
def index():
    return render_template("index.html", counts=question_counts())


@app.route("/module/<int:n>")
def module(n):
    m = module_or_404(n)
    avail = [x["n"] for x in SYLLABUS["modules"] if x["has_notes"]]
    i = avail.index(n)
    prev_n = avail[i - 1] if i > 0 else None
    next_n = avail[i + 1] if i < len(avail) - 1 else None
    prev_m = next((x for x in SYLLABUS["modules"] if x["n"] == prev_n), None)
    next_m = next((x for x in SYLLABUS["modules"] if x["n"] == next_n), None)
    return render_template(f"module{n}.html", m=m, prev_m=prev_m, next_m=next_m)


@app.route("/recap")
def recap():
    return render_template("recap.html")


@app.route("/quiz")
def quiz_setup():
    return render_template(
        "quiz_setup.html",
        counts=question_counts(),
        blooms=sorted({q.get("bloom", "") for q in QUESTIONS if q.get("bloom")}),
        qtotal=len(QUESTIONS),
        pre={k: request.args.get(k, "") for k in ("module", "topic", "subtopic")},
    )


@app.route("/quiz/api/count", methods=["POST"])
def quiz_count():
    sel = _select(request.get_json(silent=True) or {})
    return jsonify({"available": len(sel)})


def _select(spec):
    """Filter the bank by the setup spec: lists of module ints, topic ids, subtopic ids, blooms."""
    mods = {int(x) for x in spec.get("modules", []) if str(x).isdigit()}
    topics = set(spec.get("topics", []))
    subs = set(spec.get("subtopics", []))
    blooms = set(spec.get("blooms", []))
    out = []
    for q in QUESTIONS:
        if subs or topics or mods:
            hit = (
                q.get("subtopic") in subs
                or q.get("topic") in topics
                or q["module"] in mods
            )
            # most specific selection wins: a subtopic pick narrows its topic
            if subs and q.get("topic") in topics and q.get("subtopic") not in subs:
                # topic ticked wholesale -> keep; subtopic list only adds
                hit = True
            if not hit:
                continue
        if blooms and q.get("bloom") not in blooms:
            continue
        out.append(q)
    return out


@app.route("/quiz/start", methods=["POST"])
def quiz_start():
    f = request.form
    spec = {
        "modules": f.getlist("modules"),
        "topics": f.getlist("topics"),
        "subtopics": f.getlist("subtopics"),
        "blooms": f.getlist("blooms"),
    }
    pool = _select(spec)
    if not pool:
        return redirect(url_for("quiz_setup"))
    try:
        want = int(f.get("count", "10"))
    except ValueError:
        want = 10
    want = max(1, min(want, len(pool)))
    picked = random.sample(pool, want)
    qs = []
    for q in picked:
        opts = list(q["options"])
        order = list(range(len(opts)))
        random.shuffle(order)
        qs.append({
            "question": q["question"],
            "options": [opts[i] for i in order],
            "answer": order.index(q["answer"]),  # remap keyed index after shuffle
            "bloom": q.get("bloom", ""),
            "explanation": q.get("explanation", ""),
            "section": _section_label(q),
            "topic": q.get("topic", ""),
            "subtopic": q.get("subtopic", ""),
            "module": q["module"],
        })
    cfg = {
        "back": f.get("back", "on") == "on",
        "minutes": int(f.get("minutes", "0") or 0),
    }
    return render_template("quiz_run.html", qs=qs, cfg=cfg)


def _section_label(q):
    sub = q.get("subtopic")
    if sub:
        for m in SYLLABUS["modules"]:
            for t in m["topics"]:
                for s in t["subtopics"]:
                    if s["id"] == sub:
                        return s["title"]
    return q.get("topic", "General")


@app.errorhandler(404)
def not_found(_e):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True, port=5107)
