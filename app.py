"""Study Dashboards: a parent site that lists every study dashboard, adds cross-subject features
(search, mixed quiz, progress) and mounts each dashboard under its own URL prefix
(/evs, /be, /baeng101, /phy) inside ONE web service.

Why one service?  Render gives each web service a single public port, so the dashboards that ran
on 4000/4001/4002/4005 locally are mounted side by side here.  Their own code still runs standalone.

Local:   python app.py            -> http://127.0.0.1:3000
Render:  gunicorn app:app
"""
import importlib.util
import json
import os
import re
import sys
import threading
from pathlib import Path

from flask import Flask, abort, jsonify, make_response, redirect, render_template, request, send_from_directory
from werkzeug.middleware.dispatcher import DispatcherMiddleware

from banks import build_bank
from search import NoteIndex
from subjects import SUBJECTS

ROOT = Path(__file__).resolve().parent
SELF_GRADED = {"bamat101"}  # open-ended problem banks: no marking scheme
SECRET = os.environ.get("SECRET_KEY", "dev-only-change-me")

# Small additions made to every dashboard page when served through the hub (standalone runs are unaffected).
HUB_PILL = (
    '<a id="hub-home-pill" href="/" title="Back to all subjects" '
    'style="position:fixed;left:12px;bottom:12px;z-index:2147483000;display:flex;align-items:center;gap:6px;'
    'padding:7px 12px;border-radius:999px;background:#fff;color:#1c2420;border:1px solid #d9d3c2;'
    'font:600 12px/1 system-ui,sans-serif;text-decoration:none;box-shadow:0 2px 8px rgba(0,0,0,.15)">'
    '<span aria-hidden="true">&#8962;</span> All subjects</a>'
)
FAVICON = '<link rel="icon" type="image/svg+xml" href="/static/favicon.svg"><link rel="alternate icon" href="/favicon.ico">'
_BODY_END = re.compile(r"</body\s*>", re.I)
_HEAD_END = re.compile(r"</head\s*>", re.I)
_HAS_ICON = re.compile(r'rel=["\']?(?:shortcut )?icon', re.I)


_SUBJ = {s["slug"]: s for s in SUBJECTS}
_NOTE_RX = {s["slug"]: re.compile(s["note_pattern"]) for s in SUBJECTS}


def load_subapp(slug):
    """Import dashboards/<slug>-dashboard/app.py under a unique module name and return its Flask app."""
    path = ROOT / "dashboards" / f"{slug}-dashboard" / "app.py"
    spec = importlib.util.spec_from_file_location(f"dash_{slug}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    # a dashboard may import helper modules that sit beside its app.py (e.g. notes_loader): make them importable
    # while it loads, then forget them so two dashboards with same-named helpers never share a module object
    before = set(sys.modules)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.remove(str(path.parent))
        for name in set(sys.modules) - before:
            m = sys.modules.get(name)
            if getattr(m, "__file__", None) and str(path.parent) in str(m.__file__) and name != spec.name:
                sys.modules.pop(name, None)
    sub = mod.app

    # One origin now hosts every dashboard: keep their cookies/secrets apart.
    sub.secret_key = f"{SECRET}:{slug}"
    sub.config["SESSION_COOKIE_NAME"] = f"session_{slug}"
    sub.config["SESSION_COOKIE_PATH"] = f"/{slug}"

    @sub.after_request
    def decorate(resp):
        if (request.headers.get("X-Hub-Index") or resp.mimetype != "text/html" or resp.direct_passthrough
                or resp.status_code != 200 or "attachment" in resp.headers.get("Content-Disposition", "")):
            return resp
        page = resp.get_data(as_text=True)
        if "hub-home-pill" in page:
            return resp
        if not _HAS_ICON.search(page):
            page = _HEAD_END.sub(lambda m: FAVICON + m.group(0), page, count=1)
        tail = HUB_PILL + '<script src="/static/hub-search.js"></script>'
        selfgraded = slug in SELF_GRADED
        full = request.script_root + request.path                        # e.g. /evs/week/1
        if _NOTE_RX[slug].fullmatch(request.path):                       # a notes page: highlights, notes, resume position
            tail += ('<script src="/static/hub-auth.js"></script><script src="/static/hub-notes.js" data-page="' + full + '" data-slug="' + slug + '"></script>'
                     '<script src="/static/hub-reading.js" data-mode="track" data-slug="' + slug + '"></script>'
                     '<script src="/static/hub-readcheck.js"></script>')
        elif request.path == "/":                                        # the dashboard's front page: offer to continue reading
            tail += ('<script>window.HUB=window.HUB||{subjects:' + json.dumps({slug: {"code": _SUBJ[slug]["code"], "accent": _SUBJ[slug]["accent"]}}) + '};</script>'
                     '<script src="/static/hub-auth.js"></script><script src="/static/hub-reading.js" data-mode="popup" data-slug="' + slug + '"></script>')
        if request.path == "/quiz" and "quiz/start" in page and not selfgraded:  # quiz setup: marking-scheme panel
            tail += '<script src="/static/hub-marking.js" data-mode="setup"></script>'
        if request.path == "/quiz/start" or "hubRecord(" in page:  # quiz result screens call hubRecord() to save progress here
            tail += ('<script src="/static/hub-store.js"></script><script src="/static/hub-marking.js"></script><script src="/static/hub-auth.js"></script>'
                     f'<script src="/static/hub-qid.js"></script><script src="/static/hub-record.js" data-slug="{slug}"></script><script src="/static/hub-icons.js"></script><script src="/static/hub-animpat.js"></script><script src="/static/hub-chars.js"></script><script src="/static/hub-cos.js"></script><script src="/static/hub-critfx.js"></script><script src="/static/hub-rich.js"></script><script src="/static/hub-dashrich.js"></script><script src="/static/hub-cosfx.js"></script><script src="/static/hub-cosfx2.js"></script><script src="/static/hub-social.js"></script>')
        if not request.path.startswith("/quiz") and "hubRecord(" not in page:        # friend chat on dashboard pages, but never while taking a quiz
            if "hub-auth.js" not in tail:
                tail += '<script src="/static/hub-auth.js"></script>'
            if "hub-icons.js" not in tail:
                tail += '<script src="/static/hub-icons.js"></script><script src="/static/hub-animpat.js"></script><script src="/static/hub-chars.js"></script><script src="/static/hub-cos.js"></script><script src="/static/hub-critfx.js"></script><script src="/static/hub-rich.js"></script><script src="/static/hub-dashrich.js"></script><script src="/static/hub-cosfx.js"></script><script src="/static/hub-cosfx2.js"></script>'
            if "hub-social.js" not in tail:
                tail += '<script src="/static/hub-social.js"></script><script src="/static/hub-celebrate.js"></script>'
            tail += '<link rel="stylesheet" href="/static/hub-chat.css"><link rel="stylesheet" href="/static/hub-anim.css"><script src="/static/hub-chat.js"></script>'
        resp.set_data(_BODY_END.sub(lambda m: tail + m.group(0), page, count=1))
        return resp

    return sub


hub = Flask(__name__)
hub.config["TEMPLATES_AUTO_RELOAD"] = bool(os.environ.get("HUB_DEBUG"))

SUBAPPS = {}
for _s in SUBJECTS:
    SUBAPPS[_s["slug"]] = load_subapp(_s["slug"])

INDEX = NoteIndex(SUBAPPS, SUBJECTS)
from reader import CommonReader  # experimental: one reader for every dashboard's notes
READER = CommonReader(SUBAPPS, SUBJECTS, lambda: {c["slug"]: c["questions"] for c in subject_cards()})
threading.Thread(target=INDEX.ensure, daemon=True).start()  # warm the search index in the background

_bank_cache = {}


def bank():
    if "b" not in _bank_cache:
        _bank_cache["b"] = build_bank(SUBJECTS)
    return _bank_cache["b"]


def subject_cards():
    INDEX.ensure()
    counts = {s["slug"]: 0 for s in SUBJECTS}
    for q in bank()["questions"]:
        counts[q["s"]] += 1
    for s in SUBJECTS:
        if s.get("practice") == "problems":
            try:
                pj = json.loads((ROOT / "dashboards" / f"{s['slug']}-dashboard" / "data" / "problems.json").read_text("utf-8"))
                counts[s["slug"]] = sum(len(t["problems"]) for t in (pj["topics"] if isinstance(pj, dict) else pj))
            except Exception:
                counts[s["slug"]] = 0
    cards = []
    for s in SUBJECTS:
        c = dict(s)
        c["questions"] = counts[s["slug"]]
        c["qlabel"] = "problems" if s.get("practice") == "problems" else "questions"
        c["pages"] = INDEX.pages.get(s["slug"], [])
        c["units"] = len(c["pages"])
        c["sem"] = s.get("sem", 1)
        cards.append(c)
    return cards


@hub.context_processor
def shared():
    public = {s["slug"]: {"code": s["code"], "title": s["title"], "accent": s["accent"], "sem": s.get("sem", 1)} for s in SUBJECTS}
    return {"subjects_json": json.dumps(public), "nav": [
        ("dashboards", "/dashboards", "Dashboards"), ("analysis", "/analysis", "Analysis"), ("social", "/social", "Socials"),
        ("duel", "/duel", "Duel"), ("account", "/account", "Account")],
        "groups": GROUPS}


# the top bar shows one entry per group; pages inside a group get a second row of tabs
GROUPS = {
    "dashboards": [("subjects", "/subjects", "Subjects"), ("quiz", "/quiz", "Mixed quiz"), ("notes", "/notes", "My notes")],
    "analysis": [("progress", "/progress", "Progress"), ("review", "/review", "Review"), ("lectures", "/lectures", "Lectures"), ("insights", "/insights", "Insights")],
}
GROUP_OF = {k: g for g, items in GROUPS.items() for k, _, _ in items}


def page(template, active, **ctx):
    return render_template(template, active=active, section=GROUP_OF.get(active, active), **ctx)


@hub.route("/")
def home():
    cards = subject_cards()
    return page("home.html", "home", subjects=cards, total_q=sum(c["questions"] for c in cards if c["qlabel"] == "questions"))


@hub.route("/dashboards")
def dashboards_page():
    return page("dashboards.html", "dashboards", subjects=subject_cards())


@hub.route("/analysis")
def analysis_page():
    return page("analysis.html", "analysis")


@hub.route("/subjects")
def subjects():
    return page("subjects.html", "subjects", subjects=subject_cards())


@hub.route("/c")
def common_library():
    return redirect("/subjects")


@hub.route("/c/<slug>")
def common_course(slug):
    course = READER.course(slug)
    if not course:
        abort(404)
    return page("common_course.html", "subjects", c=course)


@hub.route("/c/<slug>/<int:n>")
def common_module(slug, n):
    course = READER.course(slug)
    mod = next((m for m in (course or {}).get("modules", []) if m["n"] == n), None)
    if not mod:
        abort(404)
    i = course["modules"].index(mod)
    ms = course["modules"]
    return page("common_read.html", "subjects", c=course, m=mod, prev=ms[i - 1] if i else None, nxt=ms[i + 1] if i + 1 < len(ms) else None)


@hub.route("/api/common/<slug>.json")
def common_json(slug):
    course = READER.course(slug)
    if not course:
        abort(404)
    return jsonify(course)


@hub.route("/quiz")
def quiz():
    return page("quiz.html", "quiz")


@hub.route("/progress")
def progress():
    return page("progress.html", "progress", subjects=subject_cards())


@hub.route("/lectures")
def lectures():
    return page("lectures.html", "lectures")


@hub.route("/insights")
def insights():
    return page("insights.html", "insights")


@hub.route("/review")
def review():
    return page("review.html", "review")


@hub.route("/search")
def search():
    return page("search.html", "search", q=request.args.get("q", ""), subject=request.args.get("subject", ""))


@hub.route("/healthz")
def healthz():
    resp = make_response("ok")
    resp.headers["Cache-Control"] = "no-store"
    return resp


@hub.route("/sw.js")
def service_worker():
    resp = send_from_directory(hub.static_folder, "sw.js", mimetype="text/javascript")
    resp.headers["Service-Worker-Allowed"] = "/"
    resp.headers["Cache-Control"] = "no-cache"
    return resp


@hub.route("/api/bank")
def api_bank():
    resp = jsonify(bank())
    resp.headers["Cache-Control"] = "public, max-age=300"
    return resp


@hub.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()[:100]
    subject = request.args.get("subject") or None
    if subject and subject not in SUBAPPS:
        subject = None
    try:
        limit = max(1, min(40, int(request.args.get("limit", 40))))
    except ValueError:
        limit = 40
    return jsonify(INDEX.search(q, subject, limit=limit))


@hub.route("/api/subjects.json")
def api_subjects():
    return jsonify({s["slug"]: {"code": s["code"], "title": s["title"], "accent": s["accent"]} for s in SUBJECTS})


@hub.route("/social")
def social():
    return page("social.html", "social")


@hub.route("/duel")
def duel_host():
    return page("duel_host.html", "duel")


@hub.route("/duel/<code>")
def duel_arena(code):
    return page("duel_arena.html", "duel", code=code.upper()[:12])


@hub.route("/notes")
def notes():
    return page("notes.html", "notes")


@hub.route("/account")
def account():
    return page("account.html", "account")


@hub.route("/api/config")
def api_config():
    """Public client config for optional sign-in. The anon key is designed to be public: row-level security protects the data."""
    url, key = os.environ.get("SUPABASE_URL", "").strip(), os.environ.get("SUPABASE_ANON_KEY", "").strip()
    resp = jsonify({"enabled": bool(url and key), "url": url, "anonKey": key})
    resp.headers["Cache-Control"] = "no-store"
    return resp


@hub.route("/favicon.ico")
def favicon_ico():
    return send_from_directory(hub.static_folder, "favicon.ico", mimetype="image/x-icon")


@hub.errorhandler(404)
def not_found(_):
    return page("404.html", "", ), 404


def _make_redirect(slug):
    # /evs -> /evs/ so relative navigation and the dispatcher both behave.
    hub.add_url_rule(f"/{slug}", endpoint=f"redir_{slug}", view_func=lambda: redirect(f"/{slug}/", 308))


for _slug in SUBAPPS:
    _make_redirect(_slug)

# Dispatcher strips the prefix and sets SCRIPT_NAME, so every url_for() in the dashboards keeps working.
app = DispatcherMiddleware(hub, {f"/{slug}": sub for slug, sub in SUBAPPS.items()})

if __name__ == "__main__":
    from werkzeug.serving import run_simple

    run_simple("127.0.0.1", int(os.environ.get("PORT", 3000)), app, use_reloader=False, threaded=True)
