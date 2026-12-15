"""Tiny SVG helper used to generate the labelled diagrams in notes/diagrams/."""
from html import escape

INK = "#2b2a28"; ACC = "#b4532a"; BLUE = "#2f6f8f"; GREEN = "#2e7d5b"; AMB = "#a67c00"
PUR = "#6a4c93"; GREY = "#8a857c"; RED = "#b3261e"
F_ACC = "#fbe9df"; F_BLUE = "#e3eef4"; F_GREEN = "#e1f0e8"; F_AMB = "#f7efd0"
F_PUR = "#ece5f3"; F_GREY = "#efece4"; F_RED = "#f9dedc"; PAPER = "#fffdf8"
SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
MONO = "ui-monospace, 'SFMono-Regular', Menlo, Consolas, monospace"


class Svg:
    def __init__(self, name, w, h, label):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.parts, self.markers = [], {}

    def _marker(self, color):
        if color not in self.markers:
            self.markers[color] = f"ah-{self.name}-{len(self.markers)}"
        return self.markers[color]

    def add(self, s):
        self.parts.append(s)
        return self

    def rect(self, x, y, w, h, fill=PAPER, stroke=INK, rx=6, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        return self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                        f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=13, anchor="middle", fill=INK, weight="normal", mono=False, italic=False, lh=1.25):
        fam = f' font-family="{MONO}"' if mono else ""
        st = ' font-style="italic"' if italic else ""
        lines = str(s).split("\n")
        out = []
        for i, ln in enumerate(lines):
            ln = ln.replace('  ', '\u00a0\u00a0')
            out.append(f'<text x="{x}" y="{round(y + i * size * lh, 1)}" font-size="{size}" text-anchor="{anchor}" '
                       f'fill="{fill}" font-weight="{weight}"{fam}{st}>{escape(ln)}</text>')
        return self.add("".join(out))

    def line(self, x1, y1, x2, y2, color=INK, sw=1.6, dash=None, arrow=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{self._marker(color)})"' if arrow else ""
        return self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}{m}/>')

    def path(self, d, color=INK, sw=1.6, fill="none", dash=None, arrow=False):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{self._marker(color)})"' if arrow else ""
        return self.add(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{da}{m}/>')

    def diamond(self, cx, cy, w, h, fill=F_AMB, stroke=AMB, sw=1.5):
        pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
        return self.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def oval(self, cx, cy, w, h, fill=F_GREY, stroke=GREY, sw=1.5):
        return self.add(f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" '
                        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def box(self, x, y, w, h, label, fill=PAPER, stroke=INK, size=13, mono=False, weight="normal", rx=6, color=INK):
        self.rect(x, y, w, h, fill, stroke, rx)
        n = str(label).count("\n") + 1
        ty = y + h / 2 + size * 0.35 - (n - 1) * size * 0.62
        return self.text(x + w / 2, ty, label, size, "middle", color, weight, mono)

    def cell_row(self, x, y, vals, w=48, h=36, fill=F_BLUE, stroke=BLUE, size=14, mono=True, fills=None):
        for i, v in enumerate(vals):
            f = fills[i] if fills else fill
            self.box(x + i * w, y, w, h, v, f, stroke, size, mono, rx=0)
        return self

    def render(self):
        defs = "".join(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for c, mid in self.markers.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img" '
                f'aria-label="{escape(self.label, quote=True)}" font-family="{SANS}">'
                f'<defs>{defs}</defs>' + "".join(self.parts) + "</svg>")
