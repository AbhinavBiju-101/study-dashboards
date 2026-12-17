"""Normalise the four dashboards' quiz banks into one shape for the mixed quiz.

Section labels are built exactly like each dashboard's own quiz-result screen builds them
("W1 · topic", "T1 · topic", ...) so progress recorded from a dashboard quiz and from the
mixed quiz lands on the same row of the Progress page.
"""
import json
import re
import unicodedata
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _read(slug, name):
    return json.loads((ROOT / "dashboards" / f"{slug}-dashboard" / "data" / name).read_text("utf-8"))


def _by_unit_bank(slug, prefix, unit_word, titles):
    """EVS / BE layout: {unit: {sid: {label, questions}}}."""
    sections, questions = [], []
    for unit, secs in _read(slug, "quiz_bank.json").items():
        for sid, sec in secs.items():
            label = f"{prefix}{unit} · {sec['label']}"
            sections.append({"id": f"{slug}:{unit}:{sid}", "group": f"{unit_word} {unit} · {titles.get(int(unit), '')}".strip(" ·"),
                             "label": label, "n": len(sec["questions"])})
            for q in sec["questions"]:
                questions.append((f"{slug}:{unit}:{sid}", q["level"], q["q"], q["options"], q["answer"]))
    return sections, questions


def _baeng():
    sections, questions = [], []
    for sid, sec in _read("baeng101", "quiz_bank.json").items():
        sections.append({"id": f"baeng101:{sid}", "group": sec["module"], "label": sec["label"], "n": len(sec["questions"])})
        for q in sec["questions"]:
            questions.append((f"baeng101:{sid}", q["level"], q["q"], q["options"], q["answer"]))
    return sections, questions


def _flat(slug):
    """Syllabus-driven layout: {questions:[{module,topic,subtopic,bloom,question,options,answer}]} (phy, bacse104, bamat207 ...)."""
    syl = _read(slug, "syllabus.json")["modules"]
    mod_title = {m["n"]: m["title"] for m in syl}
    sub_title = {s["id"]: s["title"] for m in syl for t in m["topics"] for s in t["subtopics"]}
    top_title = {t["id"]: t["title"] for m in syl for t in m["topics"]}
    secs, questions = {}, []
    for q in _read(slug, "quiz_bank.json")["questions"]:
        sid = q.get("subtopic") or q["topic"]
        title = sub_title.get(sid) or top_title.get(q["topic"], sid)
        key = f"{slug}:{sid}"
        if key not in secs:
            secs[key] = {"id": key, "group": f"Module {q['module']} · {mod_title.get(int(q['module']), '')}",
                         "label": title, "n": 0}
        secs[key]["n"] += 1
        questions.append((key, q["bloom"], q["question"], q["options"], q["answer"]))
    return list(secs.values()), questions


def _norm(t):
    t = unicodedata.normalize("NFKC", "" if t is None else str(t)).lower()
    return re.sub(r" +", " ", "".join(ch if unicodedata.category(ch)[0] in "LN" else " " for ch in t)).strip()


def _cyrb53(s):
    """Same hash as static/hub-qid.js (cyrb53 over UTF-16 code units)."""
    M = 0xFFFFFFFF
    h1, h2 = 0xDEADBEEF, 0x41C6CE57
    b = s.encode("utf-16-le")
    for i in range(0, len(b), 2):
        ch = b[i] | (b[i + 1] << 8)
        h1 = ((h1 ^ ch) * 2654435761) & M
        h2 = ((h2 ^ ch) * 1597334677) & M
    h1 = ((h1 ^ (h1 >> 16)) * 2246822507) & M
    h1 ^= ((h2 ^ (h2 >> 13)) * 3266489909) & M
    h2 = ((h2 ^ (h2 >> 16)) * 2246822507) & M
    h2 ^= ((h1 ^ (h1 >> 13)) * 3266489909) & M
    return 4294967296 * (2097151 & h2) + (h1 & M)


def _b36(n):
    d = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = ""
    while n:
        n, r = divmod(n, 36)
        out = d[r] + out
    return out or "0"


def qid(slug, stem, options):
    """Stable question id, identical to HubQid.id() in the browser: options order and punctuation do not change it."""
    return f"{slug}:{_b36(_cyrb53(_norm(stem) + '|' + '|'.join(sorted(_norm(o) for o in options))))}"


def _jap():
    """BAJAP101 layout: questions.json = {structure:[{n,title,topics:[{id,title}]}], questions:[{m,t,s,lv,q,o,a}]}.
    Sections are per topic and labelled "M1 · topic", exactly as the dashboard's own quiz-result screen labels them."""
    data = _read("bajap101", "questions.json")
    mod_title, top = {}, {}
    for m in data["structure"]:
        mod_title[m["n"]] = m["title"]
        for t in m["topics"]:
            top[t["id"]] = (m["n"], t["title"])
    secs, questions = {}, []
    for q in data["questions"]:
        mod, title = top.get(q["t"], (q["m"], q["t"]))
        key = f"bajap101:{q['t']}"
        if key not in secs:
            secs[key] = {"id": key, "group": f"Module {mod} · {mod_title.get(mod, '')}".strip(" ·"), "label": f"M{mod} · {title}", "n": 0}
        secs[key]["n"] += 1
        questions.append((key, q["lv"], q["q"], q["o"], q["a"]))
    return list(secs.values()), questions



def _pick(d, *names, default=None):
    for n in names:
        if n in d and d[n] is not None:
            return d[n]
    return default


def _auto(slug):
    """Loader for a dashboard that has no hand-written loader: look at its data files and pick the matching layout.
    Supported: syllabus.json + quiz_bank.json {questions:[...]} (flat), questions.json {structure, questions} (jap-style),
    quiz_bank.json {unit:{sid:{label,questions}}} (EVS/BE style) and {sid:{module,label,questions}} (BAENG style).
    Question keys are matched loosely (question|q, options|o, answer|a, bloom|level|lv)."""
    base = ROOT / "dashboards" / f"{slug}-dashboard" / "data"
    if (base / "questions.json").exists() and not (base / "quiz_bank.json").exists():
        data = _read(slug, "questions.json")
        if isinstance(data, dict) and "structure" in data:
            return _jap_generic(slug, data)
    bank = _read(slug, "quiz_bank.json")
    if isinstance(bank, dict) and isinstance(bank.get("questions"), list):
        return _flat_generic(slug, bank["questions"])
    if isinstance(bank, list):
        return _flat_generic(slug, bank)
    if isinstance(bank, dict):
        first = next(iter(bank.values()), None)
        if isinstance(first, dict) and "questions" in first:      # {sid: {module, label, questions}}
            sections, questions = [], []
            for sid, sec in bank.items():
                sections.append({"id": f"{slug}:{sid}", "group": str(_pick(sec, "module", "group", default="")), "label": _pick(sec, "label", "title", default=sid), "n": len(sec["questions"])})
                for q in sec["questions"]:
                    questions.append((f"{slug}:{sid}", _pick(q, "level", "bloom", "lv", default=""), _pick(q, "q", "question"), _pick(q, "options", "o"), _pick(q, "answer", "a")))
            return sections, questions
        if isinstance(first, dict):                              # {unit: {sid: {label, questions}}}
            word, pre = _unit_word(slug)
            return _by_unit_bank(slug, pre, word, _module_titles(slug))
    raise ValueError("unrecognised quiz bank layout")


def _unit_word(slug):
    """'Week'/'W' for dashboards whose notes live under /week/N, otherwise 'Module'/'M'."""
    try:
        from subjects import SUBJECTS
        pat = next((x.get("note_pattern", "") for x in SUBJECTS if x["slug"] == slug), "")
    except Exception:
        pat = ""
    return ("Week", "W") if "week" in pat else ("Module", "M")


def _module_titles(slug):
    try:
        syl = _read(slug, "syllabus.json")
        syl = syl["modules"] if isinstance(syl, dict) else syl
        return {int(m["n"]): m.get("title", "") for m in syl}
    except (OSError, KeyError, ValueError, TypeError):
        return {}


def _flat_generic(slug, items):
    try:
        syl = _read(slug, "syllabus.json")
        syl = syl["modules"] if isinstance(syl, dict) else syl
    except (OSError, KeyError, ValueError):
        syl = []
    mod_title = {m.get("n"): m.get("title", "") for m in syl}
    sub_title, top_title = {}, {}
    for m in syl:
        for t in m.get("topics", []):
            top_title[t.get("id")] = t.get("title")
            for sb in t.get("subtopics", []):
                sub_title[sb.get("id")] = sb.get("title")
    secs, questions = {}, []
    for q in items:
        topic = _pick(q, "topic", "t"); sid = _pick(q, "subtopic", "s") or topic
        mod = _pick(q, "module", "m", default="")
        title = sub_title.get(sid) or top_title.get(topic) or str(sid)
        key = f"{slug}:{sid}"
        if key not in secs:
            try:
                mt = mod_title.get(int(mod), "")
            except (TypeError, ValueError):
                mt = ""
            secs[key] = {"id": key, "group": f"Module {mod} · {mt}".strip(" ·"), "label": title, "n": 0}
        secs[key]["n"] += 1
        questions.append((key, _pick(q, "bloom", "level", "lv", default=""), _pick(q, "question", "q"), _pick(q, "options", "o"), _pick(q, "answer", "a")))
    return list(secs.values()), questions


def _jap_generic(slug, data):
    mod_title, top = {}, {}
    for m in data["structure"]:
        mod_title[m["n"]] = m["title"]
        for t in m["topics"]:
            top[t["id"]] = (m["n"], t["title"])
    secs, questions = {}, []
    for q in data["questions"]:
        mod, title = top.get(q["t"], (q.get("m"), q["t"]))
        key = f"{slug}:{q['t']}"
        if key not in secs:
            secs[key] = {"id": key, "group": f"Module {mod} · {mod_title.get(mod, '')}".strip(" ·"), "label": f"M{mod} · {title}", "n": 0}
        secs[key]["n"] += 1
        questions.append((key, q.get("lv", ""), q["q"], q["o"], q["a"]))
    return list(secs.values()), questions


SELF_GRADED_SLUGS = {"bamat101"}


def build_bank(subjects):
    """Return the JSON-serialisable payload for /api/bank."""
    evs = sys.modules.get("dash_evs")
    be = sys.modules.get("dash_be")
    evs_titles = {n: w["title"] for n, w in getattr(evs, "WEEKS", {}).items()}
    be_titles = {n: t["title"] for n, t in getattr(be, "TOPICS", {}).items()}
    loaders = {
        "evs": lambda: _by_unit_bank("evs", "W", "Week", evs_titles),
        "be": lambda: _by_unit_bank("be", "M", "Module", be_titles),
        "baeng101": _baeng,
        "phy": lambda: _flat("phy"),
        "bacse104": lambda: _flat("bacse104"),
        "bamat207": lambda: _flat("bamat207"),
        "bajap101": _jap,
    }
    out_subjects, out_questions, skipped = [], [], {}
    for s in subjects:
        if s["slug"] in SELF_GRADED_SLUGS:  # self-graded problem banks (e.g. bamat101) are not MCQ: kept out of the mixed quiz
            continue
        try:
            secs, qs = loaders.get(s["slug"], lambda slug=s["slug"]: _auto(slug))()
        except (OSError, KeyError, ValueError, TypeError) as exc:     # an older / partial dashboard copy: leave it out of the mixed quiz instead of breaking the hub
            print(f"[banks] {s['slug']}: quiz bank not loaded ({exc!r})", file=sys.stderr)
            skipped[s['slug']] = repr(exc)
            continue
        if not qs:  # bank file exists but holds no questions yet
            skipped[s['slug']] = 'no questions in bank'
            continue
        unit = "week" if "week" in s.get("note_pattern", "") else "module"
        for sec in secs:                       # which notes page covers this topic: "<slug>:<unit number>" (matches page_reads.page)
            m = re.search(r"(\d+)", str(sec.get("group", "")))
            if m and "page" not in sec:
                sec["page"] = f"{s['slug']}:{int(m.group(1))}"
        out_subjects.append({"slug": s["slug"], "code": s["code"], "title": s["title"], "accent": s["accent"], "unit": unit, "sem": s.get("sem", 1), "sections": secs})
        for sec_id, level, q, options, answer in qs:
            out_questions.append({"id": qid(s["slug"], q, options), "s": s["slug"], "c": sec_id, "l": level, "q": q, "o": options, "a": answer})
    return {"subjects": out_subjects, "questions": out_questions, "skipped": skipped}
