"""CommonReader (experimental): one reader for every notes dashboard.

Each dashboard is built differently.  CommonReader reads each one the way a person would: open the dashboard, follow its notes-page
links (`note_pattern` in subjects.py), and read the page.  It strips the dashboard-specific chrome and keeps the real content
(headings, text, tables, callout boxes, inline SVG, images, KaTeX maths), producing ONE normalised model:

    Course { slug, code, title, accent, stats, modules[ Module ] }
    Module { id, n, title, url, orig, summary, words, minutes, topics[ Topic ], html, math }
    Topic  { id, title, url, summary, words, minutes, subtopics[ Topic ] }

The sub-apps are read in-process through Flask's test client (no network, no change to the dashboards).
"""
import re
import threading
from html import unescape
from html.parser import HTMLParser

from search import clean_tex

HEADINGS = {"h1": 1, "h2": 2, "h3": 3, "h4": 4}
WPM = 200
MIN_WORDS = 150  # notes pages shorter than this are placeholders for modules not yet written
KEEP_CLASS = {"box", "def", "ex", "mis", "why", "terms", "formula", "caption", "cap", "diagram", "intuition", "check", "step",
              "box-title", "box-body", "n", "l", "sc", "fwd", "note", "tip", "warn", "key", "example", "try"}
DROP_CLASS = re.compile(r"(^|[\s-])(nav|topnav|modnav|toc|pager|pills|breadcrumb|topbar|kicker|hero|site-nav|actions|quiz-cta)([\s-]|$)")
DROP_TAGS = {"script", "style", "noscript", "template", "nav", "footer", "button", "form", "select", "option", "input", "textarea", "header", "iframe"}
TEXT_TAGS = {"p", "ul", "ol", "li", "table", "thead", "tbody", "tfoot", "tr", "th", "td", "caption", "strong", "b", "em", "i", "u", "sub", "sup", "code",
             "pre", "blockquote", "br", "hr", "h5", "figure", "figcaption", "div", "section", "span", "dl", "dt", "dd", "small", "mark", "details", "summary", "img", "a"}
VOID = {"br", "hr", "img", "input", "meta", "link", "col", "source", "path", "circle", "rect", "line", "ellipse", "polygon", "polyline", "stop", "use"}
SVG_CASE = {"viewbox": "viewBox", "preserveaspectratio": "preserveAspectRatio", "markerwidth": "markerWidth", "markerheight": "markerHeight",
            "refx": "refX", "refy": "refY", "gradientunits": "gradientUnits", "gradienttransform": "gradientTransform", "patternunits": "patternUnits",
            "textlength": "textLength", "markerunits": "markerUnits", "lineargradient": "linearGradient", "radialgradient": "radialGradient",
            "clippath": "clipPath", "textpath": "textPath", "foreignobject": "foreignObject"}
ATTR_OK = {"colspan", "rowspan", "alt", "title", "open", "aria-label", "role"}


def _clean(text):
    return re.sub(r"\s+", " ", clean_tex(text)).strip()


def _esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _first_sentence(text, limit=170):
    text = text.strip()
    if not text:
        return ""
    m = re.match(r"(.{40,%d}?[.!?])(\s|$)" % limit, text)
    out = m.group(1) if m else text[:limit]
    return out + ("…" if not m and len(text) > limit else "")


class _Doc(HTMLParser):
    """One pass over a notes page: heading outline + a cleaned, dashboard-neutral copy of the body."""

    def __init__(self, slug):
        super().__init__(convert_charrefs=True)
        self.slug = slug
        self.items, self.page_title, self.intro = [], "", []
        self.out = []
        self._stack = []
        self._drop = 0
        self._svg = 0
        self._anchor = None
        self._h = None
        self._cur = None
        self._hn = 0
        self._a = 0

    def _classes(self, attrs):
        return [t for t in (dict(attrs).get("class") or "").split() if t in KEEP_CLASS]

    def _link(self, href):
        if not href:
            return None
        if href.startswith("#"):
            return href
        m = re.fullmatch(r"/(?:module|week)/(\d+)/?(#.*)?", href)
        return f"/c/{self.slug}/{m.group(1)}{m.group(2) or ''}" if m else None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        in_svg = self._svg > 0 or tag == "svg"
        drop = (tag in DROP_TAGS and not in_svg) or bool(cls and DROP_CLASS.search(cls) and tag in ("div", "section", "ul", "ol", "p", "span", "aside"))
        if tag not in VOID:
            self._stack.append((tag, drop or self._drop > 0))
        if drop or self._drop:
            if drop and tag not in VOID:
                self._drop += 1
            return
        if a.get("id"):
            self._anchor = a["id"]
        if tag in HEADINGS:
            if tag == "h1":
                self._h = [1, None, []]
                return
            self._hn += 1
            self._h = [HEADINGS[tag], a.get("id") or self._anchor or f"h{self._hn}", []]
            return
        if self._h:
            self._h[2].append(" ")
            return
        if tag == "svg":
            self._svg += 1
        if in_svg:
            name = SVG_CASE.get(tag, tag)
            at = " ".join(f'{SVG_CASE.get(k, k)}="{_esc(v or "")}"' for k, v in attrs if not k.startswith("on") and k not in ("id", "href", "xlink:href"))
            if tag == "svg":
                at = re.sub(r'\s*(width|height)="[^"]*"', "", at)
            self.out.append(f"<{name} {at}{'/' if tag in VOID else ''}>")
            return
        if tag not in TEXT_TAGS:
            return
        if tag == "img":
            src = a.get("src") or ""
            if src.startswith("/"):
                src = f"/{self.slug}{src}"
            elif src and not src.startswith(("http", "data:")):
                src = f"/{self.slug}/{src}"
            self.out.append(f'<img src="{_esc(src)}" alt="{_esc(a.get("alt") or "")}" loading="lazy">')
            return
        if tag == "a":
            href = self._link(a.get("href"))
            if href:
                self._a += 1
                self.out.append(f'<a href="{_esc(href)}">')
            return
        if tag == "table":
            self.out.append('<div class="cr-tw">')
        if tag in ("div", "section", "span", "p", "figure"):
            kept = self._classes(attrs)
            self.out.append(f"<{tag if tag != 'section' else 'div'}" + (f' class="cr-{" cr-".join(kept)}"' if kept else "") + ">")
            return
        extra = "".join(f' {k}="{_esc(v or "")}"' for k, v in attrs if k in ATTR_OK)
        self.out.append(f"<{tag}{extra}{'/' if tag in VOID else ''}>")

    def handle_endtag(self, tag):
        if tag in VOID and tag != "br":
            return
        idx = next((i for i in range(len(self._stack) - 1, -1, -1) if self._stack[i][0] == tag), None)
        if idx is None:
            return
        dropped_here = self._stack[idx][1]
        del self._stack[idx:]
        if dropped_here and not (self._stack and self._stack[-1][1]):
            self._drop = 0
            return
        if self._drop:
            return
        if tag in HEADINGS and self._h and HEADINGS[tag] == self._h[0]:
            title = re.sub(r"\b(\w{4,})\s+\1$", r"\1", _clean("".join(self._h[2])))
            if title:
                if self._h[0] == 1 and not self.page_title:
                    self.page_title = title
                if self._h[0] > 1:
                    self._cur = {"level": self._h[0], "anchor": self._h[1], "title": title, "text": []}
                    self.items.append(self._cur)
                    lv = min(self._h[0], 4)
                    self.out.append(f'<h{lv} id="{_esc(self._h[1])}">{_esc(title)}</h{lv}>')
                else:
                    self._cur = None
            self._h = None
            return
        if self._h:
            self._h[2].append(" ")
            return
        if tag == "svg" or self._svg:
            if tag == "svg":
                self._svg -= 1
            self.out.append(f"</{SVG_CASE.get(tag, tag)}>")
            return
        if tag == "a":
            if self._a:
                self._a -= 1
                self.out.append("</a>")
            return
        if tag not in TEXT_TAGS or tag == "img":
            return
        if tag == "section":
            tag = "div"
        self.out.append(f"</{tag}>" if tag != "br" else "<br>")
        if tag == "table":
            self.out.append("</div>")

    def handle_data(self, data):
        if self._drop:
            return
        if self._h:
            self._h[2].append(data)
            return
        if self._svg:
            self.out.append(_esc(data))
            return
        if self._cur is not None:
            self._cur["text"].append(data)
        elif not self.items:
            self.intro.append(data)
        self.out.append(_esc(data))


def _natural(path):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", path)]


class CommonReader:
    def __init__(self, apps, subjects, bank_counts=None):
        self._apps, self._subjects = apps, {s["slug"]: s for s in subjects}
        self._order = [s["slug"] for s in subjects]
        self._counts = bank_counts or (lambda: {})
        self._cache, self._lock = {}, threading.Lock()

    def slugs(self):
        return list(self._order)

    def course(self, slug):
        if slug not in self._apps:
            return None
        with self._lock:
            if slug not in self._cache:
                self._cache[slug] = self._read(slug)
        return self._cache[slug]

    def library(self):
        return [self.course(s) for s in self._order if s in self._apps]

    def _read(self, slug):
        subj = self._subjects[slug]
        client = self._apps[slug].test_client()
        hdr = {"X-Hub-Index": "1"}
        home = client.get("/", headers=hdr).get_data(as_text=True)
        pattern = re.compile(subj["note_pattern"])
        paths = sorted({h for h in re.findall(r'href="([^"#?]+)', home) if pattern.fullmatch(h)}, key=_natural)
        modules = []
        for path in paths:
            resp = client.get(path, headers=hdr)
            if resp.status_code != 200 or "html" not in resp.mimetype:
                continue
            n = int(re.search(r"(\d+)$", path).group(1)) if re.search(r"(\d+)$", path) else len(modules) + 1
            mod = self._module(slug, n, path, resp.get_data(as_text=True))
            if mod["words"] >= MIN_WORDS:  # skip "not written yet" placeholder pages
                modules.append(mod)
        words = sum(m["words"] for m in modules)
        return {
            "slug": slug, "code": subj["code"], "title": subj["title"], "blurb": subj["blurb"], "accent": subj["accent"],
            "unit": subj.get("unit", "modules"), "url": f"/{slug}/",
            "quiz_url": f"/{slug}/quiz" if subj.get("has_quiz", True) else None, "questions": self._counts().get(slug, 0),
            "practice": subj.get("practice", "questions"),
            "stats": {"modules": len(modules), "sections": sum(len(m["topics"]) for m in modules),
                      "subsections": sum(len(t["subtopics"]) for m in modules for t in m["topics"]),
                      "words": words, "minutes": max(1, round(words / WPM))},
            "modules": modules,
        }

    def _module(self, slug, n, path, html):
        body = re.search(r"<body[^>]*>(.*)</body>", html, re.S)
        p = _Doc(slug)
        p.feed(body.group(1) if body else html)
        p.close()
        items = p.items
        freq = {}
        for it in items:
            freq[it["title"].lower()] = freq.get(it["title"].lower(), 0) + 1
        items = [it for it in items if len(it["title"]) > 2 and freq[it["title"].lower()] < 4]
        for it in items:
            it["text"] = _clean(" ".join(it["text"]))
            it["words"] = len(it["text"].split())
        top = min((it["level"] for it in items), default=2)
        topics, cur = [], None
        for it in items:
            node = {"id": it["anchor"], "title": it["title"], "summary": _first_sentence(it["text"]),
                    "url": f"/c/{slug}/{n}#{it['anchor']}", "words": it["words"],
                    "minutes": max(1, round(it["words"] / WPM)), "subtopics": []}
            if it["level"] <= top or cur is None:
                topics.append(node)
                cur = node
            else:
                cur["subtopics"].append(node)
                cur["words"] += node["words"]
                cur["minutes"] = max(1, round(cur["words"] / WPM))
        words = sum(t["words"] for t in topics)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
        if h1 and not p.page_title:
            p.page_title = _clean(unescape(re.sub(r"<[^>]+>", " ", h1.group(1))))
        title = re.sub(r"^(EVS\s+Week\s+\d+\s+[—-]\s+)", "", p.page_title) or f"Part {n}"
        intro = _first_sentence(_clean(" ".join(p.intro)), 200)
        content = "".join(p.out)
        return {"id": f"m{n}", "n": n, "title": title, "url": f"/c/{slug}/{n}", "orig": f"/{slug}{path}",
                "summary": intro or (topics[0]["summary"] if topics else ""), "words": words,
                "minutes": max(1, round(words / WPM)), "topics": topics, "html": content,
                "math": "\\(" in content or "\\[" in content}
