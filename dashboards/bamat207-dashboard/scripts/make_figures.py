"""Generate the Module 1 SVG diagrams into templates/m1/fig/*.svg.

Every curve, bar and point is computed from the same formulas used in the notes, so the pictures match
the maths next to them. Re-run:  python scripts/make_figures.py
"""
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "templates", "m1", "fig")
os.makedirs(OUT, exist_ok=True)

INK = "#1d2433"; MUTE = "#6b7280"; ACC = "#1f6f8b"; ACC_L = "#cfe6ee"; WARM = "#c2410c"; WARM_L = "#fde3d3"
GREEN = "#2e7d4f"; GREEN_L = "#d6efe0"; PURP = "#7a3e9d"; PURP_L = "#eadcf3"; GRID = "#d9d4c7"; PAPER = "#fbf8f1"
FONT = "Segoe UI, Helvetica, Arial, sans-serif"


class Fig:
    def __init__(self, name, w, h, title):
        self.name, self.w, self.h, self.title = name, w, h, title
        self.parts = []
        self.defs = [
            f'<marker id="{name}-ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>',
            f'<marker id="{name}-arw" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{WARM}"/></marker>',
        ]

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill="none", stroke=INK, sw=1.2, rx=0, op=1, dash=None, extra=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" fill-opacity="{op}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d} {extra}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None, arrow=None, op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = ""
        if arrow == "end":
            m = f' marker-end="url(#{self.name}-ar)"'
        elif arrow == "warm":
            m = f' marker-end="url(#{self.name}-arw)"'
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-opacity="{op}"{d}{m}/>')

    def circle(self, x, y, r, fill="none", stroke=INK, sw=1.2, op=1):
        self.add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')

    def poly(self, pts, fill="none", stroke=INK, sw=1.6, op=1, close=False):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        self.add(f'<{tag} points="{p}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')

    def text(self, x, y, s, size=13, anchor="middle", fill=INK, weight="normal", italic=False, rot=None):
        st = ' font-style="italic"' if italic else ""
        r = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ""
        s = s.replace("&", "&amp;").replace("<", "&lt;")
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" '
                 f'font-weight="{weight}"{st}{r}>{s}</text>')

    def render(self):
        return (f'<svg class="fig" viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-label="{self.title}" font-family="{FONT}">\n<defs>{"".join(self.defs)}</defs>\n'
                f'<rect width="{self.w}" height="{self.h}" fill="{PAPER}"/>\n' + "\n".join(self.parts) + "\n</svg>\n")

    def save(self):
        with open(os.path.join(OUT, self.name + ".svg"), "w", encoding="utf-8") as f:
            f.write(self.render())


class Ax:
    """Pixel mapping for a plot box."""
    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h, self.xr, self.yr = x0, y0, w, h, xr, yr

    def px(self, x):
        return self.x0 + (x - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def py(self, y):
        return self.y0 + self.h - (y - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def frame(self, f, xt=(), yt=(), xl="", yl="", xfmt=str, yfmt=lambda v: f"{v:g}", grid=False, box=False):
        if grid:
            for v in yt:
                f.line(self.x0, self.py(v), self.x0 + self.w, self.py(v), GRID, 0.8)
        f.line(self.x0, self.y0 + self.h, self.x0 + self.w + 6, self.y0 + self.h, INK, 1.4, arrow="end")
        f.line(self.x0, self.y0 + self.h, self.x0, self.y0 - 6, INK, 1.4, arrow="end")
        for v in xt:
            f.line(self.px(v), self.y0 + self.h, self.px(v), self.y0 + self.h + 4, INK, 1)
            f.text(self.px(v), self.y0 + self.h + 17, xfmt(v), 11.5, fill=MUTE)
        for v in yt:
            f.line(self.x0 - 4, self.py(v), self.x0, self.py(v), INK, 1)
            f.text(self.x0 - 7, self.py(v) + 4, yfmt(v), 11.5, "end", MUTE)
        if xl:
            f.text(self.x0 + self.w / 2, self.y0 + self.h + 34, xl, 12.5, fill=INK, italic=True)
        if yl:
            f.text(self.x0 - 38, self.y0 + self.h / 2, yl, 12.5, fill=INK, italic=True, rot=-90)


def frac(num, den):
    return f"{num}/{den}"


# ---------------------------------------------------------------------------------------------------
def venn_ops():
    f = Fig("venn_ops", 760, 190, "Venn diagrams of union, intersection, complement and difference")
    pw = 180
    r = 40

    def circ(cx, cy, rr):
        return f"M{cx-rr},{cy} a{rr},{rr} 0 1,0 {2*rr},0 a{rr},{rr} 0 1,0 {-2*rr},0 Z"

    titles = ["A ∪ B  (A or B)", "A ∩ B  (A and B)", "Aᶜ  (not A)", "A − B  (A not B)"]
    for i, ttl in enumerate(titles):
        x0 = 15 + i * (pw + 8)
        y0 = 12
        sw, sh = pw - 10, 118
        ax_, bx_ = x0 + sw / 2 - 25, x0 + sw / 2 + 25
        cy = y0 + sh / 2
        rect_path = f"M{x0},{y0} h{sw} v{sh} h{-sw} Z"
        f.rect(x0, y0, sw, sh, fill="#ffffff", stroke=INK, sw=1.4)
        cid = f"{f.name}-c{i}"
        if i == 0:
            f.circle(ax_, cy, r, ACC, ACC, 1, 0.55); f.circle(bx_, cy, r, ACC, ACC, 1, 0.55)
        elif i == 1:
            f.defs.append(f'<clipPath id="{cid}"><circle cx="{bx_}" cy="{cy}" r="{r}"/></clipPath>')
            f.add(f'<circle cx="{ax_}" cy="{cy}" r="{r}" fill="{WARM}" fill-opacity="0.65" clip-path="url(#{cid})"/>')
        elif i == 2:
            f.add(f'<path d="{rect_path} {circ(ax_, cy, r)}" fill="{ACC}" fill-opacity="0.45" fill-rule="evenodd"/>')
        else:
            f.defs.append(f'<clipPath id="{cid}"><path d="{rect_path} {circ(bx_, cy, r)}" clip-rule="evenodd"/></clipPath>')
            f.add(f'<circle cx="{ax_}" cy="{cy}" r="{r}" fill="{GREEN}" fill-opacity="0.55" clip-path="url(#{cid})"/>')
        f.circle(ax_, cy, r, "none", INK, 1.6); f.circle(bx_, cy, r, "none", INK, 1.6)
        f.text(ax_ - 22, cy + 5, "A", 15, weight="bold"); f.text(bx_ + 22, cy + 5, "B", 15, weight="bold")
        f.text(x0 + sw - 8, y0 + 15, "S", 12.5, "end", MUTE, italic=True)
        f.text(x0 + sw / 2, y0 + sh + 24, ttl, 13.5, weight="bold")
    f.save()


def incl_excl():
    f = Fig("incl_excl", 560, 255, "Two overlapping failure events with probabilities of each region")
    cx1, cx2, cy, r = 218, 282, 130, 62
    f.rect(40, 20, 480, 190, "#ffffff", INK, 1.4)
    f.text(505, 38, "S  (total = 1)", 12.5, "end", MUTE, italic=True)
    f.circle(cx1, cy, r, ACC, ACC, 1, 0.35); f.circle(cx2, cy, r, WARM, WARM, 1, 0.35)
    f.circle(cx1, cy, r, "none", INK, 1.6); f.circle(cx2, cy, r, "none", INK, 1.6)
    f.text(cx1 - 40, 42, "A: part 1 fails", 13, weight="bold", fill=ACC)
    f.text(cx2 + 40, 42, "B: part 2 fails", 13, weight="bold", fill=WARM)
    f.text(cx1 - 22, cy + 5, "0.03", 16, weight="bold"); f.text(cx1 - 22, cy + 23, "A only", 11.5, fill=MUTE)
    f.text((cx1 + cx2) / 2, cy + 5, "0.01", 16, weight="bold"); f.text((cx1 + cx2) / 2, cy + 23, "both", 11.5, fill=MUTE)
    f.text(cx2 + 22, cy + 5, "0.02", 16, weight="bold"); f.text(cx2 + 22, cy + 23, "B only", 11.5, fill=MUTE)
    f.text(95, cy + 5, "0.94", 16, weight="bold"); f.text(95, cy + 23, "neither fails", 11.5, fill=MUTE)
    f.text(130, 235, "P(A) = 0.03 + 0.01 = 0.04", 12.5, fill=ACC, weight="bold")
    f.text(300, 235, "P(B) = 0.02 + 0.01 = 0.03", 12.5, fill=WARM, weight="bold")
    f.text(470, 235, "P(A ∪ B) = 0.06", 12.5, fill=INK, weight="bold")
    f.save()


def dice_grid():
    f = Fig("dice_grid", 740, 335, "36-outcome grid for two dice with events A and B and the restricted sample space")
    cs = 34

    def panel(x0, y0, restrict):
        f.text(x0 + 3 * cs, y0 - 28, "restrict to B: only 11 cells remain" if restrict else "all 36 equally likely outcomes", 13.5, weight="bold")
        f.text(x0 + 3 * cs, y0 - 10, "second die →", 11.5, fill=MUTE)
        f.text(x0 - 22, y0 + 3 * cs, "first die ↓", 11.5, fill=MUTE, rot=-90)
        for i in range(1, 7):
            f.text(x0 + (i - 0.5) * cs, y0 + 6 * cs + 15, str(i), 11.5, fill=MUTE)
            f.text(x0 - 8, y0 + (i - 0.5) * cs + 4, str(i), 11.5, "end", MUTE)
            for j in range(1, 7):
                inA = i + j == 7; inB = i == 6 or j == 6
                if inA and inB: fill, op = PURP, 0.85
                elif inA: fill, op = WARM, 0.55
                elif inB: fill, op = ACC, 0.45
                else: fill, op = "#ffffff", 1
                if restrict and not inB: fill, op = "#ece8dc", 1
                f.rect(x0 + (j - 1) * cs, y0 + (i - 1) * cs, cs, cs, fill, "#8a8f98", 0.8, op=op)
                if restrict and inA and inB:
                    f.text(x0 + (j - 0.5) * cs, y0 + (i - 0.5) * cs + 4, "★", 14, fill="#ffffff")

    panel(60, 52, False)
    panel(430, 52, True)
    # legend
    lx, ly = 60, 318
    for k, (c, o, s) in enumerate([(WARM, 0.55, "A: sum = 7 (6 cells)"), (ACC, 0.45, "B: at least one six (11 cells)"), (PURP, 0.85, "A ∩ B (2 cells)")]):
        f.rect(lx + k * 215, ly - 11, 14, 14, c, "#8a8f98", 0.8, op=o); f.text(lx + k * 215 + 20, ly, s, 12, "start")
    f.save()


def partition_total():
    f = Fig("partition_total", 640, 290, "Sample space partitioned into three suppliers with the defective part of each shaded")
    x0, y0, W, H = 70, 40, 500, 170
    widths = [0.5, 0.3, 0.2]; rates = [0.02, 0.03, 0.05]; names = ["B₁  supplier 1", "B₂  supplier 2", "B₃  supplier 3"]
    cols = [ACC, GREEN, PURP]
    f.rect(x0, y0, W, H, "#ffffff", INK, 1.6)
    x = x0
    for k in range(3):
        w = widths[k] * W
        f.rect(x, y0, w, H, cols[k], cols[k], 0.8, op=0.10)
        if k: f.line(x, y0, x, y0 + H, INK, 1.2, dash="5 3")
        hh = rates[k] * 10 * H  # vertical scale exaggerated x10
        f.rect(x, y0 + H - hh, w, hh, WARM, WARM, 1, op=0.55)
        f.text(x + w / 2, y0 - 8 if False else y0 + H + 18, names[k], 13, weight="bold", fill=cols[k])
        f.text(x + w / 2, y0 + H + 35, f"P(B)={widths[k]:g}", 12, fill=INK)
        f.text(x + w / 2, y0 + H - hh - 6, f"P(A|B)={rates[k]:g}", 12, fill=WARM, weight="bold")
        f.text(x + w / 2, y0 + H - hh / 2 + 4, f"{widths[k]*rates[k]:.3f}", 12.5, fill="#ffffff", weight="bold")
        x += w
    f.text(x0 + W / 2, 22, "S  (width = probability of supplier, shaded height = defect rate, drawn ×10 for visibility)", 12.5, fill=MUTE)
    f.text(x0 + W / 2, 270, "P(A) = 0.010 + 0.009 + 0.010 = 0.029   (A = chip is defective)", 14, weight="bold", fill=WARM)
    f.save()


def bayes_tree():
    f = Fig("bayes_tree", 700, 330, "Probability tree for a fault sensor: fault or not, then alarm or not")
    rx, ry = 40, 150
    n1 = [(230, 80, "Fault", "0.01"), (230, 220, "No fault", "0.99")]
    leaves = [(470, 40, "Alarm", "0.95", "0.0095", True), (470, 105, "No alarm", "0.05", "0.0005", False),
              (470, 195, "Alarm", "0.04", "0.0396", True), (470, 260, "No alarm", "0.96", "0.9504", False)]
    f.circle(rx, ry, 5, INK, INK)
    for (x, y, lab, p) in n1:
        f.line(rx + 5, ry, x - 38, y, INK, 1.6)
        f.text((rx + x - 38) / 2 - 22, (ry + y) / 2 + (-12 if y < ry else 22), p, 12.5, fill=ACC, weight="bold")
        f.rect(x - 38, y - 16, 76, 32, ACC_L, ACC, 1.4, rx=6); f.text(x, y + 5, lab, 13.5, weight="bold")
    for k, (x, y, lab, p, joint, al) in enumerate(leaves):
        sx, sy = (230, 80) if k < 2 else (230, 220)
        f.line(sx + 38, sy, x - 40, y, INK, 1.6)
        f.text((sx + 38 + x - 40) / 2 + 2, (sy + y) / 2 + (-7 if y < sy else 15), p, 12.5, fill=ACC, weight="bold")
        f.rect(x - 40, y - 15, 80, 30, WARM_L if al else "#ffffff", WARM if al else "#8a8f98", 1.4, rx=6)
        f.text(x, y + 5, lab, 13, weight="bold" if al else "normal")
        f.text(x + 52, y + 5, "= " + joint, 13, "start", WARM if al else INK, weight="bold" if al else "normal")
    f.text(560, 155, "← each leaf = product along its branches", 11.5, "middle", MUTE, italic=True)
    f.text(350, 300, "P(alarm) = 0.0095 + 0.0396 = 0.0491", 13.5, weight="bold", fill=WARM)
    f.text(350, 322, "P(fault | alarm) = 0.0095 / 0.0491 ≈ 0.193", 13.5, weight="bold", fill=WARM)
    f.save()


def bayes_bars():
    f = Fig("bayes_bars", 700, 250, "Stacked bars showing the fraction of alarms that are real faults after one and after two alarms")
    x0, W = 120, 520
    rows = [("After 1 alarm", 95, 396), ("After 2 alarms", 9025, 1584)]
    # second bar uses units per 1,000,000 (0.95²·0.01 vs 0.04²·0.99) scaled: 9025 vs 1584
    for k, (lab, real, fake) in enumerate(rows):
        y = 55 + k * 85
        tot = real + fake
        wr = W * real / tot
        f.text(x0 - 10, y + 24, lab, 13, "end", weight="bold")
        f.rect(x0, y, wr, 36, WARM, WARM, 1.2, op=0.75); f.rect(x0 + wr, y, W - wr, 36, "#cfcabb", "#8a8f98", 1.2)
        rl, fl = f"real fault {real/tot*100:.1f}%", f"false alarms {fake/tot*100:.1f}%"
        if wr > 150: f.text(x0 + wr / 2, y + 23, rl, 13, fill="#ffffff", weight="bold")
        else: f.text(x0, y - 7, rl, 13, "start", WARM, weight="bold")
        if W - wr > 150: f.text(x0 + wr + (W - wr) / 2, y + 23, fl, 13, fill=INK)
        else: f.text(x0 + W, y - 7, fl, 13, "end", MUTE, weight="bold")
    f.text(x0 + W / 2, 28, "Of all units whose sensor raised the alarm, which fraction are really faulty?", 13.5, weight="bold")
    f.text(x0 + W / 2, 215, "Prior was only 1%. One alarm lifts it to 19.3%; a second independent alarm lifts it to 85.1%.", 13, fill=MUTE)
    # numbers for check
    assert abs(95 / 491 - 0.1934826) < 1e-6 and abs(9025 / 10609 - 0.85069) < 1e-5
    f.save()


def rv_mapping():
    f = Fig("rv_mapping", 640, 345, "A random variable maps the 8 outcomes of three coin tosses to the number of heads")
    outs = ["HHH", "HHT", "HTH", "THH", "HTT", "THT", "TTH", "TTT"]
    heads = [o.count("H") for o in outs]
    f.text(120, 24, "Sample space Ω", 13.5, weight="bold"); f.text(480, 24, "Real line (values of X)", 13.5, weight="bold")
    f.rect(70, 34, 100, 275, "#ffffff", INK, 1.4, rx=10)
    xs = {k: 330 + k * 0 for k in range(4)}
    ys = {0: 280, 1: 200, 2: 120, 3: 60}
    for k in range(4):
        f.circle(470, ys[k], 14, ACC_L, ACC, 1.6); f.text(470, ys[k] + 5, str(k), 14, weight="bold")
        f.text(505, ys[k] + 5, f"P(X={k}) = {[1,3,3,1][k]}/8", 12.5, "start", ACC, weight="bold")
    for i, o in enumerate(outs):
        y = 56 + i * 33
        f.text(120, y + 5, o, 13.5, fill=INK, weight="bold")
        f.line(150, y, 455, ys[heads[i]], WARM, 1.3, arrow="warm", op=0.85)
    f.text(320, 335, "X(ω) = number of heads in ω   —   several outcomes can land on the same number", 12.5, fill=MUTE)
    f.save()


def pmf_cdf_coins():
    f = Fig("pmf_cdf_coins", 760, 270, "PMF bars and CDF staircase for the number of heads in three tosses")
    vals = [1 / 8, 3 / 8, 3 / 8, 1 / 8]
    a = Ax(60, 35, 270, 170, (-0.7, 3.7), (0, 0.5))
    a.frame(f, xt=[0, 1, 2, 3], yt=[0, 0.125, 0.25, 0.375, 0.5], xl="x (heads)", yfmt=lambda v: {0: "0", .125: "1/8", .25: "2/8", .375: "3/8", .5: "4/8"}[v])
    f.text(a.x0 + a.w / 2, 20, "PMF  p(x) = P(X = x)", 13.5, weight="bold")
    for k, v in enumerate(vals):
        f.rect(a.px(k) - 20, a.py(v), 40, a.py(0) - a.py(v), ACC, ACC, 1.2, op=0.55)
        f.text(a.px(k), a.py(v) - 6, ["1/8", "3/8", "3/8", "1/8"][k], 12.5, weight="bold")
    b = Ax(440, 35, 280, 170, (-1, 4), (0, 1.05))
    b.frame(f, xt=[0, 1, 2, 3], yt=[0, 0.125, 0.5, 0.875, 1], xl="x", yfmt=lambda v: {0: "0", .125: "1/8", .5: "4/8", .875: "7/8", 1: "1"}[v], grid=True)
    f.text(b.x0 + b.w / 2, 20, "CDF  F(x) = P(X ≤ x)", 13.5, weight="bold")
    cum = [0, 1 / 8, 4 / 8, 7 / 8, 1]
    xs = [-1, 0, 1, 2, 3, 4]
    for k in range(5):
        xa = xs[k]; xb = xs[k + 1]
        f.line(b.px(xa), b.py(cum[k]), b.px(xb), b.py(cum[k]), WARM, 2.4)
        if k > 0:
            f.line(b.px(xa), b.py(cum[k - 1]), b.px(xa), b.py(cum[k]), WARM, 1, dash="3 3")
            f.circle(b.px(xa), b.py(cum[k]), 4.2, WARM, WARM, 1)
            f.circle(b.px(xa), b.py(cum[k - 1]), 4.2, PAPER, WARM, 1.6)
    f.text(380, 262, "filled dot = value at the jump (F is right-continuous); open dot = value just before the jump", 11.5, fill=MUTE)
    f.save()


def pdf_area():
    f = Fig("pdf_area", 780, 290, "Density x squared over 9 on 0 to 3 with the area between 1 and 2 shaded, and its CDF")
    fx = lambda x: x * x / 9
    a = Ax(60, 38, 300, 190, (0, 3.6), (0, 1.1))
    a.frame(f, xt=[0, 1, 2, 3], yt=[0, 0.5, 1.0], xl="x", yl="f(x)")
    f.text(a.x0 + a.w / 2, 22, "PDF  f(x) = x²/9 on [0, 3]", 13.5, weight="bold")
    xs = np.linspace(0, 3, 121)
    f.poly([(a.px(1), a.py(0))] + [(a.px(x), a.py(fx(x))) for x in np.linspace(1, 2, 41)] + [(a.px(2), a.py(0))], WARM, WARM, 1, 0.45, True)
    f.poly([(a.px(x), a.py(fx(x))) for x in xs], stroke=ACC, sw=2.6)
    f.line(a.px(3), a.py(0), a.px(3), a.py(fx(3)), ACC, 2.6)
    f.text(a.px(0.1), a.py(0.78), "shaded area = P(1 < X < 2)", 12.5, "start", WARM, weight="bold")
    f.text(a.px(0.1), a.py(0.66), "= 7/27 ≈ 0.259", 12.5, "start", WARM, weight="bold")
    f.line(a.px(0.9), a.py(0.6), a.px(1.5), a.py(0.2), WARM, 1.2, arrow="warm")
    f.text(a.px(3.25), a.py(1.0) + 4, "f(3) = 1", 11.5, "start", MUTE)
    # CDF
    Fx = lambda x: x**3 / 27
    b = Ax(450, 38, 290, 190, (0, 3.6), (0, 1.1))
    b.frame(f, xt=[0, 1, 2, 3], yt=[1 / 27, 8 / 27, 1], xl="x", yfmt=lambda v: {1 / 27: "1/27", 8 / 27: "8/27", 1: "1"}[min({1 / 27: 1 / 27, 8 / 27: 8 / 27, 1: 1}, key=lambda k: abs(k - v))], grid=False)
    f.text(b.x0 + b.w / 2, 22, "CDF  F(x) = x³/27", 13.5, weight="bold")
    f.poly([(b.px(x), b.py(Fx(x))) for x in xs], stroke=ACC, sw=2.6)
    f.line(b.px(3), b.py(1), b.px(3.6), b.py(1), ACC, 2.6)
    for xv in (1, 2):
        f.line(b.px(xv), b.py(0), b.px(xv), b.py(Fx(xv)), WARM, 1.2, dash="4 3"); f.line(b.px(0), b.py(Fx(xv)), b.px(xv), b.py(Fx(xv)), WARM, 1.2, dash="4 3")
        f.circle(b.px(xv), b.py(Fx(xv)), 4, WARM, WARM)
    f.text(b.px(2.55), b.py(0.17), "7/27 = F(2) − F(1)", 12.5, "start", WARM, weight="bold")
    f.text(390, 275, "area under the PDF between two points  =  rise of the CDF between the same two points", 12.5, fill=MUTE)
    f.save()


def joint_table():
    f = Fig("joint_table", 600, 410, "Joint PMF table of X and Y with marginal totals in the margins")
    J = [[.12, .08, .00], [.10, .30, .10], [.03, .12, .15]]
    px_ = [sum(r) for r in J]; py_ = [sum(J[i][j] for i in range(3)) for j in range(3)]
    x0, y0, cs = 150, 80, 78
    f.text(x0 + 1.5 * cs, 36, "Y  (reworks)", 13.5, weight="bold"); f.text(x0 - 105, y0 + 1.5 * cs, "X  (defects)", 13.5, weight="bold", rot=-90)
    f.text(x0 + 3 * cs + 48, y0 - 10, "p_X(x)", 13, weight="bold", fill=WARM)
    f.text(x0 - 8, y0 + 3 * cs + 32, "p_Y(y)", 13, "end", WARM, weight="bold")
    for j in range(3): f.text(x0 + (j + .5) * cs, y0 - 10, f"y={j}", 12.5, fill=MUTE)
    for i in range(3): f.text(x0 - 8, y0 + (i + .5) * cs + 4, f"x={i}", 12.5, "end", MUTE)
    for i in range(3):
        for j in range(3):
            v = J[i][j]
            f.rect(x0 + j * cs, y0 + i * cs, cs, cs, ACC, "#8a8f98", 0.9, op=0.08 + 3.0 * v)
            f.text(x0 + (j + .5) * cs, y0 + (i + .5) * cs + 5, f"{v:.2f}", 15, weight="bold" if v >= .1 else "normal")
    for i in range(3):
        f.rect(x0 + 3 * cs + 8, y0 + i * cs, 70, cs, WARM_L, WARM, 1.2)
        f.text(x0 + 3 * cs + 43, y0 + (i + .5) * cs + 5, f"{px_[i]:.2f}", 15, weight="bold", fill=WARM)
    for j in range(3):
        f.rect(x0 + j * cs, y0 + 3 * cs + 8, cs, 36, WARM_L, WARM, 1.2)
        f.text(x0 + (j + .5) * cs, y0 + 3 * cs + 32, f"{py_[j]:.2f}", 15, weight="bold", fill=WARM)
    f.text(x0 + 3 * cs + 43, y0 + 3 * cs + 32, "1.00", 15, weight="bold")
    f.text(300, 392, "each margin = sum of the row (or column) of the table", 12, fill=MUTE)
    assert abs(sum(px_) - 1) < 1e-12 and [round(v, 2) for v in px_] == [.2, .5, .3] and [round(v, 2) for v in py_] == [.25, .5, .25]
    f.save()


def cond_slice():
    f = Fig("cond_slice", 720, 260, "Row X=2 of the joint table before and after renormalising to get P(Y | X=2)")
    raw = [.03, .12, .15]; cond = [r / .30 for r in raw]
    for pan, (vals, ttl, ymax, lab) in enumerate([(raw, "Slice of the joint: p(2, y)", 0.6, [".03", ".12", ".15"]),
                                                  (cond, "Divide by p_X(2) = 0.30:  p(y | X=2)", 0.6, ["0.1", "0.4", "0.5"])]):
        a = Ax(60 + pan * 370, 45, 250, 150, (-0.6, 2.6), (0, ymax))
        a.frame(f, xt=[0, 1, 2], yt=[0, 0.2, 0.4, 0.6], xl="y", yfmt=lambda v: f"{v:g}")
        f.text(a.x0 + a.w / 2, 26, ttl, 13.5, weight="bold")
        for k, v in enumerate(vals):
            f.rect(a.px(k) - 22, a.py(v), 44, a.py(0) - a.py(v), WARM if pan else ACC, WARM if pan else ACC, 1.2, op=0.55)
            f.text(a.px(k), a.py(v) - 6, lab[k], 13, weight="bold")
    f.text(360, 245, "same shape, new scale: the three bars now add to 1.   (0.03 + 0.12 + 0.15 = 0.30  →  0.1 + 0.4 + 0.5 = 1)", 12, fill=MUTE)
    f.save()


def joint_cont():
    f = Fig("joint_cont", 640, 380, "Heat map of f(x,y)=x+y on the unit square with marginal densities and the region x+y<1")
    x0, y0, S = 90, 95, 230
    n = 23
    for i in range(n):
        for j in range(n):
            x = (i + .5) / n; y = (j + .5) / n; v = (x + y) / 2
            lo, hi = (0xf3, 0xef, 0xe3), (0x1f, 0x6f, 0x8b)
            col = "#%02x%02x%02x" % tuple(int(lo[k] + (hi[k] - lo[k]) * (0.05 + 0.95 * v)) for k in range(3))
            f.rect(x0 + i * S / n, y0 + S - (j + 1) * S / n, S / n + .6, S / n + .6, col, col, 0, extra='shape-rendering="crispEdges"')
    f.rect(x0, y0, S, S, "none", INK, 1.6)
    f.poly([(x0, y0 + S), (x0 + S, y0 + S), (x0, y0)], "none", WARM, 2.4, close=True)
    f.text(x0 + 62, y0 + S - 45, "x + y < 1", 13, fill=WARM, weight="bold"); f.text(x0 + 62, y0 + S - 28, "prob = 1/3", 12.5, fill=WARM)
    for v in (0, 0.5, 1):
        f.text(x0 + v * S, y0 + S + 17, f"{v:g}", 11.5, fill=MUTE); f.text(x0 - 8, y0 + S - v * S + 4, f"{v:g}", 11.5, "end", MUTE)
    f.text(x0 + S / 2, y0 + S + 36, "x", 13, italic=True); f.text(x0 - 48, y0 + S / 2, "y", 13, italic=True)
    # top marginal f_X(x)=x+1/2
    ay = Ax(x0, 18, S, 62, (0, 1), (0, 1.6))
    f.poly([(ay.px(x), ay.py(x + 0.5)) for x in np.linspace(0, 1, 30)], stroke=WARM, sw=2.4)
    f.line(x0, 80, x0 + S, 80, INK, 1); f.text(x0 + S / 2, 15, "marginal  f_X(x) = x + ½", 12.5, fill=WARM, weight="bold")
    # right marginal
    bx = x0 + S + 22
    f.poly([(bx + (y + 0.5) / 1.6 * 62, y0 + S - y * S) for y in np.linspace(0, 1, 30)], stroke=WARM, sw=2.4)
    f.line(bx, y0, bx, y0 + S, INK, 1); f.text(bx + 36, y0 - 8, "f_Y(y) = y + ½", 12.5, fill=WARM, weight="bold")
    f.text(320, 372, "darker = taller surface. Not a product of the two margins, so X and Y are dependent.", 12, fill=MUTE)
    f.save()


def balance():
    f = Fig("balance", 640, 290, "PMF x/10 for x=1..4 drawn as weights on a beam balanced at E[X]=3")
    a = Ax(60, 30, 520, 120, (0.3, 4.9), (0, 0.5))
    base = a.py(0)
    f.line(a.px(0.4), base, a.px(4.8), base, INK, 5)
    for k in range(1, 5):
        v = k / 10
        f.rect(a.px(k) - 20, a.py(v), 40, base - a.py(v), ACC, ACC, 1.2, op=0.55)
        f.text(a.px(k), a.py(v) - 6, f"p({k}) = {k}/10", 12.5, weight="bold")
        f.text(a.px(k), base + 20, str(k), 13, fill=MUTE)
    f.poly([(a.px(3), base + 30), (a.px(3) - 18, base + 62), (a.px(3) + 18, base + 62)], WARM, WARM, 1, 0.9, True)
    f.line(a.px(3), base + 28, a.px(3), base + 30, WARM, 1.5, dash="3 3")
    f.text(a.px(3), base + 82, "E[X] = 1(.1) + 2(.2) + 3(.3) + 4(.4) = 3.0", 14, weight="bold", fill=WARM)
    f.text(320, 278, "the heavy weights at 3 and 4 pull the balance point above the plain average 2.5 of the values", 12, fill=MUTE)
    f.save()


def spread():
    f = Fig("spread", 700, 250, "Two bell-shaped distributions with the same mean and different standard deviations")
    a = Ax(50, 25, 600, 170, (-7, 7), (0, 0.45))
    a.frame(f, xt=[-6, -4, -2, 0, 2, 4, 6], xl="value of X")
    xs = np.linspace(-7, 7, 300)
    n = lambda x, s: np.exp(-x * x / (2 * s * s)) / (s * math.sqrt(2 * math.pi))
    f.poly([(a.px(x), a.py(n(x, 1))) for x in xs], ACC, ACC, 2.6, 0.18, True)
    f.poly([(a.px(x), a.py(n(x, 2.5))) for x in xs], WARM, WARM, 2.6, 0.18, True)
    f.text(a.px(1.25), a.py(0.37), "small variance (σ = 1)", 13, "start", ACC, weight="bold")
    f.text(a.px(3.6), a.py(0.13), "large variance (σ = 2.5)", 13, "start", WARM, weight="bold")
    f.line(a.px(0), a.py(0), a.px(0), a.py(0.43), INK, 1.2, dash="4 3"); f.text(a.px(0) - 6, a.py(0.43) - 3, "same mean μ", 12, "end")
    f.save()


def corr_gallery():
    f = Fig("corr_gallery", 800, 270, "Scatter plots with correlation near +0.9, near 0, near -0.8 and a perfect parabola with correlation near 0")
    n = 60
    for seed in range(1, 400):  # pick a seed whose sample correlations illustrate each case clearly
        rng = np.random.default_rng(seed)
        panels = []
        x = rng.normal(size=n); panels.append((x, 0.9 * x + math.sqrt(1 - .81) * rng.normal(size=n), ACC, "strong positive"))
        x = rng.normal(size=n); panels.append((x, rng.normal(size=n), GREEN, "independent cloud"))
        x = rng.normal(size=n); panels.append((x, -0.8 * x + math.sqrt(1 - .64) * rng.normal(size=n), WARM, "strong negative"))
        x = rng.uniform(-1.7, 1.7, size=n); panels.append((x, x * x + 0.05 * rng.normal(size=n), PURP, "y = x² (dependent!)"))
        rs = [float(np.corrcoef(p[0], p[1])[0, 1]) for p in panels]
        if 0.88 < rs[0] < 0.93 and abs(rs[1]) < 0.05 and -0.85 < rs[2] < -0.78 and abs(rs[3]) < 0.06:
            break
    print("corr_gallery seed", seed)
    for k, (xx, yy, c, ttl) in enumerate(panels):
        r = float(np.corrcoef(xx, yy)[0, 1])
        x0 = 20 + k * 195
        f.rect(x0, 40, 175, 175, "#ffffff", "#8a8f98", 1.2)
        xm, xs_ = xx.mean(), xx.std(); ym, ys_ = yy.mean(), yy.std()
        f.line(x0, 40 + 87.5, x0 + 175, 40 + 87.5, GRID, 1); f.line(x0 + 87.5, 40, x0 + 87.5, 215, GRID, 1)
        zx = (xx - xm) / xs_; zy = (yy - ym) / ys_
        for a_, b_ in zip(zx, zy):
            f.circle(x0 + 87.5 + a_ * 27, 40 + 87.5 - b_ * 27, 3.2, c, c, 0.8, 0.7)
        f.text(x0 + 87.5, 28, ttl, 12.5, weight="bold")
        f.text(x0 + 87.5, 238, f"r = {r:+.2f}", 14, weight="bold", fill=c)
        print("corr_gallery panel", k, ttl, round(r, 3))
    f.text(400, 262, "(r computed from these 60 plotted points)  —  the last panel is completely determined by x, yet r ≈ 0", 12, fill=MUTE)
    f.save()


def cov_quadrants():
    f = Fig("cov_quadrants", 560, 300, "Scatter plot split into four quadrants by the mean lines showing the sign of each product")
    rng = np.random.default_rng(3)
    n = 50
    x = rng.normal(size=n); y = 0.75 * x + 0.66 * rng.normal(size=n)
    x0, y0, S = 70, 30, 230
    f.rect(x0, y0, S, S, "#ffffff", INK, 1.4)
    f.rect(x0 + S / 2, y0, S / 2, S / 2, GREEN, GREEN, 0, op=0.16); f.rect(x0, y0 + S / 2, S / 2, S / 2, GREEN, GREEN, 0, op=0.16)
    f.rect(x0, y0, S / 2, S / 2, WARM, WARM, 0, op=0.16); f.rect(x0 + S / 2, y0 + S / 2, S / 2, S / 2, WARM, WARM, 0, op=0.16)
    f.line(x0 + S / 2, y0, x0 + S / 2, y0 + S, INK, 1.4, dash="5 3"); f.line(x0, y0 + S / 2, x0 + S, y0 + S / 2, INK, 1.4, dash="5 3")
    zx = (x - x.mean()) / x.std(); zy = (y - y.mean()) / y.std()
    for a_, b_ in zip(zx, zy):
        f.circle(x0 + S / 2 + a_ * 33, y0 + S / 2 - b_ * 33, 3.4, ACC, ACC, 0.8, 0.75)
    f.text(x0 + S * .75, y0 + 20, "(x−μₓ)(y−μᵧ) > 0", 12, fill=GREEN, weight="bold"); f.text(x0 + S * .25, y0 + S - 10, "> 0", 12, fill=GREEN, weight="bold")
    f.text(x0 + S * .25, y0 + 20, "< 0", 12, fill=WARM, weight="bold"); f.text(x0 + S * .75, y0 + S - 10, "< 0", 12, fill=WARM, weight="bold")
    f.text(x0 + S / 2 + 5, y0 - 8, "μₓ", 12, "start", MUTE); f.text(x0 + S + 6, y0 + S / 2 + 4, "μᵧ", 12, "start", MUTE)
    f.text(x0 + S / 2, y0 + S + 22, "x", 13, italic=True); f.text(x0 - 20, y0 + S / 2, "y", 13, italic=True)
    r = float(np.corrcoef(x, y)[0, 1])
    f.text(425, 110, "Most points sit in the", 13, "middle"); f.text(425, 128, "green quadrants,", 13, "middle", GREEN, weight="bold")
    f.text(425, 146, "so the average product", 13, "middle"); f.text(425, 164, "(the covariance) is", 13, "middle")
    f.text(425, 186, "positive", 16, "middle", GREEN, weight="bold")
    f.text(425, 212, f"(sample r = {r:+.2f})", 12, "middle", MUTE)
    print("cov_quadrants r", round(r, 3))
    f.save()


def discrete_collapse():
    f = Fig("discrete_collapse", 720, 300, "Masses of X at -2..2 are added together on the values of Y = X squared")
    xs = [-2, -1, 0, 1, 2]; px = [.10, .20, .30, .25, .15]
    ymap = {4: 70, 1: 150, 0: 230}
    f.text(110, 22, "X  and  p(x)", 13.5, weight="bold"); f.text(470, 22, "Y = X²  and  q(y)", 13.5, weight="bold")
    ypos = {-2: 55, -1: 105, 0: 155, 1: 205, 2: 255}
    tgt = {-2: 4, 2: 4, -1: 1, 1: 1, 0: 0}
    for x, p in zip(xs, px):
        f.circle(110, ypos[x], 16, ACC_L, ACC, 1.6); f.text(110, ypos[x] + 5, str(x), 14, weight="bold")
        f.text(80, ypos[x] + 5, f"{p:.2f}", 12.5, "end", ACC, weight="bold")
    yy = {4: 70, 1: 155, 0: 240}
    for y, lab in [(4, "0.10 + 0.15 = 0.25"), (1, "0.20 + 0.25 = 0.45"), (0, "0.30")]:
        f.circle(430, yy[y], 16, WARM_L, WARM, 1.6); f.text(430, yy[y] + 5, str(y), 14, weight="bold")
        f.text(460, yy[y] + 5, f"q({y}) = {lab}", 12.5, "start", WARM, weight="bold")
    for x in xs:
        f.line(128, ypos[x], 412, yy[tgt[x]], MUTE, 1.5, arrow="end")
    f.text(360, 290, "every x with the same x² sends its mass to the same y — masses add", 12, fill=MUTE)
    f.save()


def cdf_method():
    f = Fig("cdf_method", 780, 300, "Event Y at most y equals X between minus root y and root y for Y = X squared with X uniform on -1 to 1, and the resulting density")
    a = Ax(60, 35, 300, 195, (-1.25, 1.25), (0, 1.25))
    a.frame(f, xt=[-1, -0.7, 0, 0.7, 1], yt=[0, 0.49, 1], xl="x", yl="y = x²", xfmt=lambda v: f"{v:g}", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 20, "the event {Y ≤ 0.49}", 13.5, weight="bold")
    xs = np.linspace(-1, 1, 101)
    f.rect(a.px(-0.7), a.py(0) - 7, a.px(0.7) - a.px(-0.7), 7, WARM, WARM, 0, op=0.7)
    f.poly([(a.px(x), a.py(x * x)) for x in xs], stroke=ACC, sw=2.6)
    f.line(a.px(-1.2), a.py(0.49), a.px(1.2), a.py(0.49), WARM, 1.4, dash="5 3")
    for xv in (-0.7, 0.7): f.line(a.px(xv), a.py(0.49), a.px(xv), a.py(0), WARM, 1.2, dash="3 3")
    f.text(a.px(0), a.py(0.66), "−√y ≤ X ≤ √y", 12.5, fill=WARM, weight="bold")
    f.text(a.px(0), a.py(0.58), "(red band on the x-axis)", 11, fill=MUTE)
    b = Ax(450, 35, 290, 195, (0, 1.2), (0, 3.2))
    b.frame(f, xt=[0, 0.25, 0.49, 1], yt=[0, 1, 2, 3], xl="y", yl="f_Y(y)", xfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 20, "result: f_Y(y) = 1/(2√y),  0 < y < 1", 13.5, weight="bold")
    ys = np.linspace(0.0225, 1, 150)
    f.poly([(b.px(0.0225), b.py(0))] + [(b.px(y), b.py(1 / (2 * math.sqrt(y)))) for y in ys] + [(b.px(1), b.py(0))], WARM, WARM, 0, 0.12, True)
    f.poly([(b.px(y), b.py(min(3.2, 1 / (2 * math.sqrt(y))))) for y in ys], stroke=ACC, sw=2.6)
    f.text(b.px(0.55), b.py(2.3), "F_Y(0.49) = √0.49 = 0.7", 12.5, "start", WARM, weight="bold")
    f.text(b.px(0.55), b.py(2.0), "= area to the left of 0.49", 12, "start", MUTE)
    f.text(b.px(0.45), b.py(3.1) + 0, "(density → ∞ at 0, but area is finite)", 11.5, "start", MUTE)
    f.save()


def change_vars():
    f = Fig("change_vars", 700, 330, "Y = e to the X with X uniform on 0 to 1: equal probability in a narrow x-band and its y-band, so the density divides by the stretch")
    a = Ax(80, 25, 360, 240, (0, 1.05), (0.9, 3.0))
    a.frame(f, xt=[0, 0.5, 1], yt=[1, 2, math.e], xl="x", yl="y = eˣ", yfmt=lambda v: "e" if abs(v - math.e) < 1e-9 else f"{v:g}", xfmt=lambda v: f"{v:g}")
    xs = np.linspace(0, 1, 101)
    f.poly([(a.px(x), a.py(math.exp(x))) for x in xs], stroke=ACC, sw=2.8)
    bands = [(0.15, 0.25, GREEN), (0.75, 0.85, WARM)]
    for xa, xb, c in bands:
        ya, yb = math.exp(xa), math.exp(xb)
        f.rect(a.px(xa), a.py(0.9) - 9, a.px(xb) - a.px(xa), 9, c, c, 0, op=0.7)
        f.rect(a.x0 + 2, a.py(yb), 9, a.py(ya) - a.py(yb), c, c, 0, op=0.7)
        for xv, yv in ((xa, ya), (xb, yb)):
            f.line(a.px(xv), a.py(0.9), a.px(xv), a.py(yv), c, 1.2, dash="3 3"); f.line(a.px(xv), a.py(yv), a.x0, a.py(yv), c, 1.2, dash="3 3")
        print("band dy", round(yb - ya, 4))
    f.text(520, 80, "Same width 0.1 in x,", 13, "start"); f.text(520, 98, "different width in y:", 13, "start")
    dy1 = math.exp(.25) - math.exp(.15); dy2 = math.exp(.85) - math.exp(.75)
    f.text(520, 135, f"near x = 0.2:  Δy ≈ {dy1:.3f}", 13, "start", GREEN, weight="bold")
    f.text(520, 160, f"near x = 0.8:  Δy ≈ {dy2:.3f}", 13, "start", WARM, weight="bold")
    f.text(520, 200, "Probability in each band", 12.5, "start"); f.text(520, 218, "is 0.1 × f_X = 0.1, so", 12.5, "start")
    f.text(520, 240, "f_Y ≈ 0.1 / Δy", 14, "start", INK, weight="bold")
    f.text(520, 262, "= 0.82 vs 0.45  (= 1/y)", 12.5, "start", MUTE)
    f.text(350, 318, "wider y-band ⇒ same probability spread thinner ⇒ lower density: f_Y(y) = f_X(x)·|dx/dy| = 1/y", 12, fill=MUTE)
    f.save()



def skew():
    f = Fig("skew", 760, 270, "A symmetric density and a right-skewed density with their means and modes marked")
    a = Ax(50, 40, 300, 170, (-4, 4), (0, 0.45))
    a.frame(f, xt=[-4, -2, 0, 2, 4], xl="x")
    xs = np.linspace(-4, 4, 200)
    nrm = lambda x: np.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    f.text(a.x0 + a.w / 2, 24, "symmetric: 3rd central moment = 0", 13.5, weight="bold")
    f.poly([(a.px(-4), a.py(0))] + [(a.px(x), a.py(nrm(x))) for x in xs] + [(a.px(4), a.py(0))], ACC, ACC, 2.4, 0.18, True)
    f.line(a.px(0), a.py(0), a.px(0), a.py(0.43), WARM, 1.6, dash="4 3"); f.text(a.px(0) + 4, a.py(0.43) - 4, "mean = mode", 12, "start", WARM, weight="bold")
    b = Ax(430, 40, 300, 170, (0, 8), (0, 0.45))
    b.frame(f, xt=[0, 2, 4, 6, 8], xl="x")
    g = lambda x: x * math.exp(-x)   # gamma(2,1): mean 2, mode 1
    xs2 = np.linspace(0, 8, 200)
    f.text(b.x0 + b.w / 2, 24, "right-skewed: 3rd central moment > 0", 13.5, weight="bold")
    f.poly([(b.px(0), b.py(0))] + [(b.px(x), b.py(g(x))) for x in xs2] + [(b.px(8), b.py(0))], PURP, PURP, 2.4, 0.18, True)
    f.line(b.px(1), b.py(0), b.px(1), b.py(g(1)), GREEN, 1.6, dash="4 3"); f.text(b.px(1) - 4, b.py(g(1)) - 6, "mode = 1", 12, "end", GREEN, weight="bold")
    f.line(b.px(2), b.py(0), b.px(2), b.py(0.30), WARM, 1.6, dash="4 3"); f.text(b.px(2) + 5, b.py(0.30) - 2, "mean = 2", 12, "start", WARM, weight="bold")
    f.text(b.px(5.3), b.py(0.12), "long right tail", 12, "middle", MUTE, italic=True)
    f.line(b.px(4.3), b.py(0.09), b.px(6.8), b.py(0.02), MUTE, 1.2, arrow="end")
    f.text(380, 258, "cubes keep the sign of each deviation, so the long tail dominates E[(X − μ)³] and drags the mean toward it", 12, fill=MUTE)
    f.save()

FIGS = [skew, venn_ops, incl_excl, dice_grid, partition_total, bayes_tree, bayes_bars, rv_mapping, pmf_cdf_coins, pdf_area,
        joint_table, cond_slice, joint_cont, balance, spread, corr_gallery, cov_quadrants, discrete_collapse, cdf_method, change_vars]

if __name__ == "__main__":
    for fn in FIGS:
        fn()
    print("wrote", len(FIGS), "figures to", OUT)
