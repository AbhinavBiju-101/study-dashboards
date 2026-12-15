"""Loads the hand-written notes partials (notes/m<n>/*.html).

Authoring conveniences (so C code never needs manual HTML escaping):
  <pre class="code"> ... </pre> and <pre class="out"> ... </pre>  -> contents are HTML-escaped
  <c>text</c>   -> <code>escaped text</code>  (entities such as &lt; written inside are decoded first, then escaped once)
  <!--svg:name-->                                                -> inlines notes/diagrams/name.svg
"""
import html
import pathlib
import re

from markupsafe import Markup

ROOT = pathlib.Path(__file__).resolve().parent
NOTES = ROOT / "notes"
PRE = re.compile(r'(<pre class="(?:code|out)[^"]*"[^>]*>)(.*?)(</pre>)', re.S)
INL = re.compile(r"<c>(.*?)</c>", re.S)
SVG = re.compile(r"<!--svg:([a-z0-9_]+)-->")


def render_partial(text):
    text = PRE.sub(lambda m: m.group(1) + html.escape(m.group(2).strip("\n"), quote=False) + m.group(3), text)
    text = INL.sub(lambda m: "<code>" + html.escape(html.unescape(m.group(1)), quote=False) + "</code>", text)
    text = SVG.sub(lambda m: (NOTES / "diagrams" / f"{m.group(1)}.svg").read_text(encoding="utf-8"), text)
    return text


def module_files(n):
    return sorted((NOTES / f"m{n}").glob("*.html"))


def module_notes(n):
    return Markup("\n".join(render_partial(f.read_text(encoding="utf-8")) for f in module_files(n)))
