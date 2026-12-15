"""Generate the Module 2 SVG diagrams into templates/m2/fig/*.svg (all curves/bars computed with scipy).
Re-run:  python scripts/make_figures_m2.py
"""
import math
import os
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_figures as mf  # noqa: E402
from make_figures import Fig, Ax, INK, MUTE, ACC, ACC_L, WARM, WARM_L, GREEN, GREEN_L, PURP, PURP_L, GRID, PAPER  # noqa: E402

ROOT = os.path.dirname(HERE)
mf.OUT = os.path.join(ROOT, "templates", "m2", "fig")
os.makedirs(mf.OUT, exist_ok=True)
PAL = [ACC, WARM, GREEN, PURP]


def bars(f, a, xs, ys, color, w=0.7, op=0.6):
    for x, y in zip(xs, ys):
        if y <= 0:
            continue
        f.rect(a.px(x - w / 2), a.py(y), a.px(x + w / 2) - a.px(x - w / 2), a.py(0) - a.py(y), color, color, 1, op=op)


def curve(f, a, fn, x0, x1, color, sw=2.6, n=200, fill=None, clip_y=None):
    xs = np.linspace(x0, x1, n)
    ys = [fn(x) for x in xs]
    if clip_y is not None:
        ys = [min(y, clip_y) for y in ys]
    pts = [(a.px(x), a.py(y)) for x, y in zip(xs, ys)]
    if fill:
        f.poly([(a.px(x0), a.py(0))] + pts + [(a.px(x1), a.py(0))], fill, fill, 0, 0.18, True)
    f.poly(pts, stroke=color, sw=sw)


def legend(f, x, y, items, dy=18):
    for i, (c, t) in enumerate(items):
        f.line(x, y + i * dy, x + 22, y + i * dy, c, 3)
        f.text(x + 28, y + i * dy + 4, t, 12.5, "start", INK)


# ------------------------------------------------------------------ map of distributions
def dist_map():
    f = Fig("dist_map", 780, 340, "Map of how the named distributions are related")
    W, H = 125, 52
    cx = [10, 225, 440, 650]
    ry = [30, 135, 240]
    def box(c, r, t, sub, col, cl):
        x, y = cx[c], ry[r]
        f.rect(x, y, W, H, cl, col, 1.6, rx=8); f.text(x + W / 2, y + 22, t, 13, weight="bold", fill=col); f.text(x + W / 2, y + 40, sub, 11, fill=INK)
    box(0, 0, "Bernoulli(p)", "one trial", ACC, ACC_L)
    box(1, 0, "Binomial(n,p)", "successes in n trials", ACC, ACC_L)
    box(2, 0, "Poisson(λ)", "events in an interval", ACC, ACC_L)
    box(3, 0, "Normal(μ,σ²)", "the bell curve", GREEN, GREEN_L)
    box(1, 1, "Geometric(p)", "trials to 1st success", ACC, ACC_L)
    box(2, 1, "Neg. binomial", "trials to r-th success", ACC, ACC_L)
    box(3, 1, "Uniform(a,b)", "all values equal", PURP, PURP_L)
    box(0, 2, "Weibull(k,s)", "lifetime, any hazard", WARM, WARM_L)
    box(1, 2, "Exponential(λ)", "wait for 1st event", WARM, WARM_L)
    box(2, 2, "Gamma(α,λ)", "wait for α-th event", WARM, WARM_L)
    def harr(c1, r, t):
        x1, x2, y = cx[c1] + W + 2, cx[c1 + 1] - 2, ry[r] + H / 2
        f.line(x1, y, x2, y, INK, 1.6, arrow="end"); f.text((x1 + x2) / 2, y - 7, t, 10.5, "middle", MUTE, italic=True)
    harr(0, 0, "sum of n"); harr(1, 0, "n big, p small"); harr(2, 0, "λ large"); harr(1, 1, "sum of r")
    f.line(cx[2] - 2, ry[2] + H / 2, cx[1] + W + 2, ry[2] + H / 2, INK, 1.6, arrow="end") if False else None
    f.line(cx[1] - 2, ry[2] + H / 2, cx[0] + W + 2, ry[2] + H / 2, INK, 1.6, arrow="end"); f.text((cx[0] + W + cx[1]) / 2, ry[2] + H / 2 - 7, "k = 1", 10.5, "middle", MUTE, italic=True)
    f.line(cx[1] + W + 2, ry[2] + H / 2, cx[2] - 2, ry[2] + H / 2, INK, 1.6, arrow="end"); f.text((cx[1] + W + cx[2]) / 2, ry[2] + H / 2 - 7, "sum of α", 10.5, "middle", MUTE, italic=True)
    f.line(cx[1] + W / 2, ry[0] + H + 2, cx[1] + W / 2, ry[1] - 2, INK, 1.6, arrow="end"); f.text(cx[1] + W / 2 + 8, 118, "same trials, new question", 10.5, "start", MUTE, italic=True)
    f.rect(cx[3], ry[2] - 2, 125, H + 4, "none", MUTE, 1.3, rx=8, dash="4 3")
    for i, t in enumerate(["events in time:", "counts are Poisson,", "gaps are exponential"]):
        f.text(cx[3] + 62, ry[2] + 14 + i * 15, t, 10.5, fill=MUTE, italic=True)
    f.text(390, 322, "Blue: counts (discrete).  Orange: waiting times and lifetimes.  Green: the limit shape of sums.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ discrete
def binom_shapes():
    f = Fig("binom_shapes", 780, 285, "Binomial PMFs for n=10 with p=0.2, 0.5 and 0.8")
    for i, p in enumerate((0.2, 0.5, 0.8)):
        a = Ax(45 + i * 255, 40, 210, 150, (-0.7, 10.7), (0, 0.4))
        a.frame(f, xt=[0, 2, 4, 6, 8, 10], yt=[0, 0.1, 0.2, 0.3, 0.4], xl="k", yfmt=lambda v: f"{v:g}")
        f.text(a.x0 + a.w / 2, 26, f"p = {p}", 13.5, weight="bold", fill=PAL[i])
        ks = np.arange(11); bars(f, a, ks, stats.binom(10, p).pmf(ks), PAL[i], 0.75)
        f.text(a.x0 + a.w / 2, 246, f"mean np = {10*p:g}   var = {10*p*(1-p):.2f}", 12, fill=INK)
    f.text(390, 272, "p controls the lean; p = 0.5 is symmetric. All three have n = 10 and heights that sum to 1.", 12, fill=MUTE)
    f.save()


def binom_paths():
    f = Fig("binom_paths", 700, 300, "Lattice of paths for four trials; the number of paths to each level counts the sequences with that many successes")
    # row r (trials done), position j successes
    x0, y0, dx, dy = 320, 30, 62, 52
    counts = {}
    for r in range(5):
        for j in range(r + 1):
            counts[(r, j)] = math.comb(r, j)
    pos = lambda r, j: (x0 + (j - r / 2) * dx, y0 + r * dy)
    for r in range(4):
        for j in range(r + 1):
            xa, ya = pos(r, j)
            for jj, c in ((j, GRID), (j + 1, GREEN)):
                xb, yb = pos(r + 1, jj)
                f.line(xa, ya, xb, yb, c if jj == j else GREEN, 1.6, op=.9)
    for (r, j), c in counts.items():
        x, y = pos(r, j)
        hl = (r == 4 and j == 2)
        f.circle(x, y, 15, WARM_L if hl else ACC_L, WARM if hl else ACC, 1.6); f.text(x, y + 5, str(c), 13, weight="bold")
    f.text(60, y0 + 4, "start", 12, "start", MUTE); f.text(60, y0 + 4 * dy + 4, "after 4 trials", 12, "start", MUTE)
    f.text(pos(4, 0)[0], pos(4, 4)[1] + 34, "0 successes", 11.5, fill=MUTE); f.text(pos(4, 4)[0], pos(4, 4)[1] + 34, "4 successes", 11.5, fill=MUTE)
    f.text(pos(4, 2)[0], pos(4, 2)[1] + 34, "2 successes: 6 paths", 12, fill=WARM, weight="bold")
    f.text(520, 80, "green step = success", 12, "start", GREEN, weight="bold"); f.text(520, 98, "grey step = failure", 12, "start", MUTE, weight="bold")
    f.text(520, 130, "each circle holds the", 12, "start"); f.text(520, 146, "number of paths that", 12, "start"); f.text(520, 162, "reach it: C(n, k)", 12, "start")
    f.text(350, 290, "Row 4 reads 1, 4, 6, 4, 1 = C(4,k): these are the “choose” coefficients in the binomial PMF.", 12, fill=MUTE)
    f.save()


def geom_nb():
    f = Fig("geom_nb", 780, 270, "Geometric PMF with p=0.2 and negative binomial PMF with r=3, p=0.4")
    a = Ax(55, 40, 300, 150, (0, 21.5), (0, 0.24))
    a.frame(f, xt=[1, 5, 10, 15, 20], yt=[0, 0.1, 0.2], xl="x = trial of first success", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 26, "Geometric, p = 0.2   (mean 5)", 13.5, weight="bold", fill=ACC)
    ks = np.arange(1, 21); bars(f, a, ks, stats.geom(.2).pmf(ks), ACC, 0.7)
    f.line(a.px(5), a.py(0), a.px(5), a.py(0.22), WARM, 1.4, dash="4 3"); f.text(a.px(5) + 5, a.py(0.22) + 2, "mean = 5", 12, "start", WARM, weight="bold")
    b = Ax(440, 40, 300, 150, (0, 21.5), (0, 0.24))
    b.frame(f, xt=[3, 5, 10, 15, 20], yt=[0, 0.1, 0.2], xl="x = trial of third success", yfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 26, "Negative binomial, r = 3, p = 0.4   (mean 7.5)", 13.5, weight="bold", fill=GREEN)
    ks = np.arange(3, 21); bars(f, b, ks, [math.comb(k - 1, 2) * .4**3 * .6**(k - 3) for k in ks], GREEN, 0.7)
    f.line(b.px(7.5), b.py(0), b.px(7.5), b.py(0.22), WARM, 1.4, dash="4 3"); f.text(b.px(7.5) + 5, b.py(0.22) + 2, "mean = 7.5", 12, "start", WARM, weight="bold")
    f.text(390, 258, "Geometric: the tallest bar is always at x = 1 (the first try). Negative binomial: starts at r and humps.", 12, fill=MUTE)
    f.save()


def pois_shapes():
    f = Fig("pois_shapes", 780, 285, "Poisson PMFs for lambda=1, 4 and 10")
    for i, lam in enumerate((1, 4, 10)):
        a = Ax(45 + i * 255, 40, 210, 150, (-0.7, 20.7), (0, 0.4))
        a.frame(f, xt=[0, 5, 10, 15, 20], yt=[0, 0.2, 0.4], xl="k", yfmt=lambda v: f"{v:g}")
        f.text(a.x0 + a.w / 2, 26, f"λ = {lam}", 13.5, weight="bold", fill=PAL[i])
        ks = np.arange(0, 21); bars(f, a, ks, stats.poisson(lam).pmf(ks), PAL[i], 0.75)
        f.text(a.x0 + a.w / 2, 246, f"mean = variance = {lam}", 12)
    f.text(390, 272, "As λ grows the shape moves right, widens (sd = √λ) and becomes symmetric and bell-like.", 12, fill=MUTE)
    f.save()


def pois_approx():
    f = Fig("pois_approx", 700, 270, "Binomial n=100 p=0.04 bars against the Poisson lambda=4 bars")
    a = Ax(60, 35, 560, 160, (-0.8, 12.8), (0, 0.22))
    a.frame(f, xt=list(range(0, 13)), yt=[0, 0.1, 0.2], xl="k", yfmt=lambda v: f"{v:g}")
    ks = np.arange(0, 13)
    for k in ks:
        pb = stats.binom(100, .04).pmf(k); pp = stats.poisson(4).pmf(k)
        f.rect(a.px(k) - 14, a.py(pb), 14, a.py(0) - a.py(pb), ACC, ACC, 1, op=.65)
        f.rect(a.px(k), a.py(pp), 14, a.py(0) - a.py(pp), WARM, WARM, 1, op=.65)
    legend(f, 430, 55, [(ACC, "Binomial(100, 0.04)"), (WARM, "Poisson(4)")])
    f.text(a.x0 + a.w / 2, 258, "n = 100 and p = 0.04 give np = 4; the two sets of bars are almost the same height (k = 3: 0.1973 vs 0.1954).", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ continuous
def unif():
    f = Fig("unif", 760, 262, "Uniform density on 2 to 8 with area 3 to 5 shaded and its CDF ramp")
    a = Ax(60, 35, 300, 150, (0, 10), (0, 0.4))
    a.frame(f, xt=[0, 2, 3, 5, 8, 10], yt=[0, 1 / 6, 0.4], xl="x", yfmt=lambda v: "1/6" if abs(v - 1 / 6) < 1e-9 else f"{v:g}")
    f.text(a.x0 + a.w / 2, 24, "PDF  f(x) = 1/(b−a) = 1/6 on [2, 8]", 13.5, weight="bold")
    f.poly([(a.px(3), a.py(0)), (a.px(3), a.py(1 / 6)), (a.px(5), a.py(1 / 6)), (a.px(5), a.py(0))], WARM, WARM, 0, .35, True)
    f.line(a.px(0), a.py(0), a.px(2), a.py(0), ACC, 2.8); f.line(a.px(2), a.py(0), a.px(2), a.py(1 / 6), ACC, 2.8)
    f.line(a.px(2), a.py(1 / 6), a.px(8), a.py(1 / 6), ACC, 2.8); f.line(a.px(8), a.py(1 / 6), a.px(8), a.py(0), ACC, 2.8); f.line(a.px(8), a.py(0), a.px(10), a.py(0), ACC, 2.8)
    f.text(a.px(4), a.py(0.215), "area = 2 × 1/6 = 1/3", 12.5, fill=WARM, weight="bold")
    b = Ax(440, 35, 280, 150, (0, 10), (0, 1.1))
    b.frame(f, xt=[0, 2, 5, 8, 10], yt=[0, 0.5, 1], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 24, "CDF: a straight ramp from 0 to 1", 13.5, weight="bold")
    f.poly([(b.px(0), b.py(0)), (b.px(2), b.py(0)), (b.px(8), b.py(1)), (b.px(10), b.py(1))], stroke=ACC, sw=2.8)
    f.circle(b.px(5), b.py(0.5), 4, WARM, WARM); f.text(b.px(5) + 8, b.py(0.5) + 14, "mean = median = 5", 12, "start", WARM, weight="bold")
    f.text(380, 254, "constant density ⇒ probability is proportional to length: P(3 < X < 5) = (5−3)/(8−2) = 1/3", 12, fill=MUTE)
    f.save()


def norm_rule():
    f = Fig("norm_rule", 760, 300, "Standard bell curve with the 68, 95 and 99.7 percent regions marked and the effect of mu and sigma")
    a = Ax(40, 40, 400, 180, (-4, 4), (0, 0.45))
    a.frame(f, xt=[-3, -2, -1, 0, 1, 2, 3], xl="z  (number of standard deviations from the mean)", xfmt=lambda v: f"{v:+d}σ".replace("+0σ", "μ"))
    f.text(a.x0 + a.w / 2, 26, "the 68 – 95 – 99.7 rule", 13.5, weight="bold")
    nz = stats.norm.pdf
    for k, c, op in ((3, PURP, .15), (2, GREEN, .22), (1, ACC, .35)):
        xs = np.linspace(-k, k, 80)
        f.poly([(a.px(-k), a.py(0))] + [(a.px(x), a.py(nz(x))) for x in xs] + [(a.px(k), a.py(0))], c, c, 0, op, True)
    curve(f, a, nz, -4, 4, INK, 2.6)
    f.text(a.px(0), a.py(0.2), "68.3%", 15, weight="bold", fill=ACC); f.text(a.px(0), a.py(0.12), "within ±1σ", 11.5, fill=ACC)
    f.text(a.px(1.3), a.py(0.33), "95.4% within ±2σ", 12, "start", GREEN, weight="bold"); f.text(a.px(1.3), a.py(0.28), "99.7% within ±3σ", 12, "start", PURP, weight="bold")
    b = Ax(520, 40, 220, 180, (-6, 14), (0, 0.45))
    b.frame(f, xt=[-4, 0, 4, 8, 12], xl="x", yt=[])
    f.text(b.x0 + b.w / 2, 26, "μ shifts, σ stretches", 13.5, weight="bold")
    curve(f, b, lambda x: stats.norm.pdf(x, 0, 1), -6, 14, ACC); curve(f, b, lambda x: stats.norm.pdf(x, 0, 2), -6, 14, GREEN)
    curve(f, b, lambda x: stats.norm.pdf(x, 8, 1), -6, 14, WARM)
    f.text(b.px(0), b.py(0.41) - 4, "N(0,1)", 11.5, fill=ACC, weight="bold"); f.text(b.px(-3.6), b.py(0.15), "N(0,4)", 11.5, "end", GREEN, weight="bold"); f.text(b.px(8), b.py(0.41) - 4, "N(8,1)", 11.5, fill=WARM, weight="bold")
    f.text(380, 290, "Total area is always 1 – a larger σ lowers and widens the bell; a different μ slides it sideways without changing its shape.", 12, fill=MUTE)
    f.save()


def norm_z():
    f = Fig("norm_z", 780, 300, "Standardising a normal tensile strength to Z and shading the right tail beyond 530")
    sc = lambda x: stats.norm.pdf(x, 500, 20)
    a = Ax(50, 40, 300, 170, (440, 560), (0, 0.025))
    a.frame(f, xt=[460, 480, 500, 520, 540], xl="strength x (MPa)")
    f.text(a.x0 + a.w / 2, 26, "X ~ N(500, 20²)", 13.5, weight="bold")
    xs = np.linspace(530, 560, 40); f.poly([(a.px(530), a.py(0))] + [(a.px(x), a.py(sc(x))) for x in xs] + [(a.px(560), a.py(0))], WARM, WARM, 0, .4, True)
    curve(f, a, sc, 440, 560, ACC); f.line(a.px(530), a.py(0), a.px(530), a.py(sc(530)), WARM, 1.4, dash="4 3")
    f.text(a.px(545), a.py(0.0075) - 22, "P(X > 530)", 12, fill=WARM, weight="bold"); f.text(a.px(500), a.py(0.0135), "sd = 20", 11.5, fill=MUTE)
    f.line(a.px(500), a.py(0.0125), a.px(520), a.py(0.0125), MUTE, 1.2, arrow="end")
    b = Ax(450, 40, 300, 170, (-4, 4), (0, 0.45))
    b.frame(f, xt=[-3, -2, -1, 0, 1, 1.5, 2, 3], xl="z", xfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 26, "Z = (X − 500)/20 ~ N(0, 1)", 13.5, weight="bold")
    xs = np.linspace(1.5, 4, 40); f.poly([(b.px(1.5), b.py(0))] + [(b.px(x), b.py(stats.norm.pdf(x))) for x in xs] + [(b.px(4), b.py(0))], WARM, WARM, 0, .4, True)
    curve(f, b, stats.norm.pdf, -4, 4, ACC); f.line(b.px(1.5), b.py(0), b.px(1.5), b.py(stats.norm.pdf(1.5)), WARM, 1.4, dash="4 3")
    f.text(b.px(2.6), b.py(0.17), "P(Z > 1.5)", 12, fill=WARM, weight="bold"); f.text(b.px(2.6), b.py(0.13), "= 0.0668", 12, fill=WARM, weight="bold")
    f.line(a.px(560) + 6, 125, b.x0 - 12, 125, INK, 1.8, arrow="end"); f.text((a.px(560) + b.x0) / 2 - 2, 115, "z = (530−500)/20", 11.5, fill=INK) if False else None
    f.text(390, 268, "Subtracting μ slides the bell to 0; dividing by σ rescales it to width 1. Same shaded area, now readable from one table.", 12, fill=MUTE)
    f.text(390, 286, "x = 530 is z = 1.5 standard deviations above the mean.", 12, fill=MUTE)
    f.save()


def exp_pdf():
    f = Fig("exp_pdf", 700, 270, "Exponential densities for rate 0.5, 1 and 2 and the CDF for rate 0.5")
    a = Ax(55, 35, 280, 160, (0, 6), (0, 2.1))
    a.frame(f, xt=[0, 1, 2, 3, 4, 5, 6], yt=[0, 0.5, 1, 1.5, 2], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 24, "PDF  f(x) = λe^(−λx)", 13.5, weight="bold")
    for lam, c in ((0.5, ACC), (1, GREEN), (2, WARM)):
        curve(f, a, lambda x, l=lam: l * math.exp(-l * x), 0, 6, c)
    legend(f, 215, 50, [(ACC, "λ = 0.5"), (GREEN, "λ = 1"), (WARM, "λ = 2")], 17)
    b = Ax(420, 35, 250, 160, (0, 6), (0, 1.05))
    b.frame(f, xt=[0, 2, 4, 6], yt=[0, 0.5, 1], xl="x (hours)", yfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 24, "CDF for λ = 0.5:  1 − e^(−0.5x)", 13.5, weight="bold")
    curve(f, b, lambda x: 1 - math.exp(-.5 * x), 0, 6, ACC)
    f.line(b.px(2 * math.log(2)), b.py(0), b.px(2 * math.log(2)), b.py(.5), WARM, 1.3, dash="4 3"); f.line(b.px(0), b.py(.5), b.px(2 * math.log(2)), b.py(.5), WARM, 1.3, dash="4 3")
    f.text(b.px(1.45), b.py(.5) - 30 if False else b.py(.5) + 22, "median = 2 ln 2 ≈ 1.39", 12, "start", WARM, weight="bold") if False else f.text(b.px(1.5), b.py(0.5) + 22, "median 1.39", 12, "start", WARM, weight="bold")
    f.text(360, 258, "All start at height λ. Bigger rate ⇒ events come sooner ⇒ the curve starts higher and drops faster; mean = 1/λ.", 12, fill=MUTE)
    f.save()


def exp_memoryless():
    f = Fig("exp_memoryless", 760, 296, "Exponential tail beyond 2 hours rescaled looks identical to the original curve")
    a = Ax(55, 40, 300, 160, (0, 8), (0, 0.55))
    a.frame(f, xt=[0, 2, 4, 6, 8], yt=[0, 0.25, 0.5], xl="hours", yfmt=lambda v: f"{v:g}")
    fx = lambda x: .5 * math.exp(-.5 * x)
    f.text(a.x0 + a.w / 2, 26, "X ~ Exp(0.5): has already lasted 2 h", 13.5, weight="bold")
    xs = np.linspace(2, 8, 80); f.poly([(a.px(2), a.py(0))] + [(a.px(x), a.py(fx(x))) for x in xs] + [(a.px(8), a.py(0))], ACC, ACC, 0, .3, True)
    xs0 = np.linspace(0, 2, 40); f.poly([(a.px(0), a.py(0))] + [(a.px(x), a.py(fx(x))) for x in xs0] + [(a.px(2), a.py(0))], "#9aa0a8", "#9aa0a8", 0, .3, True)
    curve(f, a, fx, 0, 8, INK, 2.4); f.line(a.px(2), a.py(0), a.px(2), a.py(fx(2)), WARM, 1.5, dash="4 3")
    f.text(a.px(1), a.py(.1), "gone", 12, fill=MUTE, italic=True); f.text(a.px(4.8), a.py(.17), "remaining tail", 12, fill=ACC, weight="bold")
    b = Ax(440, 40, 300, 160, (0, 6), (0, 1.1))
    b.frame(f, xt=[0, 1, 2, 3, 4, 5, 6], yt=[0, 0.5, 1], xl="additional hours from now", yfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 26, "P(lasts t more | already 2 h) = e^(−0.5t)", 13, weight="bold")
    sv = lambda t: math.exp(-.5 * t)
    curve(f, b, sv, 0, 6, ACC, 3); curve(f, b, lambda t: math.exp(-.5 * t), 0, 6, WARM, 1.4)
    f.circle(b.px(3), b.py(sv(3)), 4.5, WARM, WARM); f.text(b.px(3) + 8, b.py(sv(3)) - 8, "0.2231", 12.5, "start", WARM, weight="bold")
    f.text(380, 266, "The shaded tail on the left, rescaled to start at 0, is the same curve as a brand-new part (right panel):", 12, fill=MUTE)
    f.text(380, 284, "P(X > 5 | X > 2) = P(X > 3) = e^(−1.5) = 0.2231. The past does not matter.", 12, fill=MUTE)
    f.save()


def gamma_pdf():
    f = Fig("gamma_pdf", 760, 270, "Gamma densities with rate 1 and shape 1, 2, 5 and the idea of waiting for the third event")
    a = Ax(55, 35, 300, 165, (0, 12), (0, 1.05))
    a.frame(f, xt=[0, 2, 4, 6, 8, 10, 12], yt=[0, 0.5, 1], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 24, "Gamma(α, rate 1)", 13.5, weight="bold")
    for al, c in ((1, ACC), (2, GREEN), (5, WARM)):
        curve(f, a, lambda x, al=al: stats.gamma.pdf(x, al), 0.0, 12, c, clip_y=1.0)
    legend(f, 215, 45, [(ACC, "α = 1 (exponential)"), (GREEN, "α = 2"), (WARM, "α = 5")], 17)
    # timeline of events
    f.text(560, 52, "Waiting for the 3rd event", 13.5, weight="bold")
    y = 120; f.line(430, y, 740, y, INK, 1.6, arrow="end")
    ev = [470, 530, 600, 685] ;
    f.circle(430, y, 4, INK, INK); f.text(430, y + 20, "0", 11.5, fill=MUTE)
    for i, x in enumerate(ev[:3]):
        f.circle(x, y, 6, WARM, WARM); f.text(x, y - 12, f"event {i+1}", 11.5, fill=WARM)
    for (x1, x2, lab) in ((430, 470, "T₁"), (470, 530, "T₂"), (530, 600, "T₃")):
        f.line(x1 + 2, y + 24, x2 - 2, y + 24, ACC, 2.2); f.text((x1 + x2) / 2, y + 42, lab, 12, fill=ACC, weight="bold")
    f.line(430, y + 62, 600, y + 62, GREEN, 2.6); f.text(515, y + 80, "X = T₁ + T₂ + T₃ ~ Gamma(3, λ)", 12, fill=GREEN, weight="bold")
    f.text(380, 255, "each gap T is exponential; adding α independent gaps gives a gamma – rises, peaks near (α−1)/λ, then tails off.", 12, fill=MUTE)
    f.save()


def weibull():
    f = Fig("weibull", 780, 305, "Weibull densities and hazard rates for shapes 0.5, 1, 2 and 3 with scale 1")
    a = Ax(55, 40, 300, 165, (0, 2.5), (0, 1.6))
    a.frame(f, xt=[0, 0.5, 1, 1.5, 2, 2.5], yt=[0, 0.5, 1, 1.5], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 26, "PDF", 13.5, weight="bold")
    ks = ((0.5, PURP), (1, ACC), (2, GREEN), (3, WARM))
    for k, c in ks:
        curve(f, a, lambda x, k=k: stats.weibull_min.pdf(x, k), 0.07 if k < 1 else 0.001, 2.5, c)
    b = Ax(440, 40, 300, 165, (0, 2.5), (0, 4))
    b.frame(f, xt=[0, 0.5, 1, 1.5, 2, 2.5], yt=[0, 1, 2, 3, 4], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 26, "hazard  h(x) = k x^(k−1)", 13.5, weight="bold")
    for k, c in ks:
        xmax = 2.5 if k <= 1 else min(2.5, (4 / k) ** (1 / (k - 1)))
        curve(f, b, lambda x, k=k: k * x**(k - 1), 0.04, xmax, c)
    for i, (c, t) in enumerate([(PURP, "k = 0.5 (falling)"), (ACC, "k = 1 (constant)"), (GREEN, "k = 2 (linear rise)"), (WARM, "k = 3 (steep rise)")]):
        legend(f, 45 + i * 185, 244, [(c, t)])
    f.text(390, 274, "Hazard = instantaneous failure rate of a part that has survived so far. k < 1: early-life failures.", 12, fill=MUTE)
    f.text(390, 292, "k = 1: no ageing (exponential). k > 1: wear-out.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ CLT
def clt_exp():
    f = Fig("clt_exp", 780, 320, "Distribution of the mean of n exponential observations for n=1, 2, 5, 30 with the normal curve overlaid")
    for i, n in enumerate((1, 2, 5, 30)):
        a = Ax(28 + i * 190, 55, 160, 150, (0, 3), (0, 2.3 if n < 30 else 2.3))
        f.text(a.x0 + a.w / 2, 38, f"n = {n}   (skew {2/math.sqrt(n):.2f})", 13, weight="bold", fill=PAL[i])
        a.frame(f, xt=[0, 1, 2, 3], xl="sample mean", yt=[])
        g = stats.gamma(n, scale=1 / n)
        curve(f, a, g.pdf, 0.001, 3, PAL[i], 2.6, fill=PAL[i], clip_y=2.3)
        curve(f, a, lambda x, n=n: stats.norm.pdf(x, 1, 1 / math.sqrt(n)), 0.001, 3, INK, 1.4, clip_y=2.3)
    f.text(390, 268, "Coloured: the exact distribution of the average (a Gamma). Thin black: the normal with the same mean 1 and sd 1/√n.", 12, fill=MUTE)
    f.text(390, 288, "The population (n = 1) is strongly skewed, yet by n = 30 the average is close to a bell shape and much narrower.", 12, fill=MUTE)
    f.save()


def clt_cc():
    f = Fig("clt_cc", 700, 280, "Binomial n=20 p=0.5 bars with a normal curve and the area up to 12.5 shaded to represent probability of at most 12")
    a = Ax(55, 40, 590, 170, (2.5, 17.5), (0, 0.2))
    a.frame(f, xt=list(range(3, 18)), yt=[0, 0.1, 0.2], xl="k", yfmt=lambda v: f"{v:g}")
    ks = np.arange(3, 18)
    for k in ks:
        y = stats.binom(20, .5).pmf(k); col = WARM if k <= 12 else ACC
        f.rect(a.px(k - .5), a.py(y), a.px(k + .5) - a.px(k - .5), a.py(0) - a.py(y), col, col, 1, op=.35 if k <= 12 else .12)
    curve(f, a, lambda x: stats.norm.pdf(x, 10, math.sqrt(5)), 2.5, 17.5, INK, 2.4)
    f.line(a.px(12.5), a.py(0), a.px(12.5), a.py(0.19), WARM, 1.8, dash="5 3"); f.text(a.px(12.5) + 5, a.py(0.19) + 4, "12.5", 12.5, "start", WARM, weight="bold")
    f.line(a.px(12), a.py(0), a.px(12), a.py(0.0), MUTE, 1)
    f.text(a.px(3), a.py(0.195), "P(X ≤ 12) = area of the bars 3…12", 12.5, "start", WARM, weight="bold")
    f.text(a.px(3), a.py(0.18), "≈ normal area up to 12.5, not 12", 12.5, "start", WARM, weight="bold")
    f.text(350, 262, "Bar 12 occupies [11.5, 12.5]. Cutting the curve at 12 chops its bar in half; cutting at 12.5 includes the whole bar.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ sampling distributions
def samp_idea():
    f = Fig("samp_idea", 760, 262, "Draw many samples, compute a statistic from each, and the histogram of statistics is its sampling distribution")
    def box(x, y, w, h, t, c, cl, sub=""):
        f.rect(x, y, w, h, cl, c, 1.6, rx=8); f.text(x + w / 2, y + 24, t, 13.5, weight="bold", fill=c)
        if sub: f.text(x + w / 2, y + 42, sub, 11.5, fill=INK)
    box(15, 90, 130, 60, "Population", ACC, ACC_L, "mean μ, sd σ")
    for i, (y, lab) in enumerate(((20, "sample 1"), (90, "sample 2"), (160, "sample 3"))):
        box(200, y, 120, 54, lab, GREEN, GREEN_L, f"n values")
        f.line(145, 120, 200, y + 27, INK, 1.4, arrow="end")
        f.line(320, y + 27, 380, 120, INK, 1.4, arrow="end")
        f.text(350 if False else 340, y + 22, "x̄" + "₁₂₃"[i], 13, "start", WARM, weight="bold")
    box(380, 90, 130, 60, "Statistic", WARM, WARM_L, "x̄, s², t, …")
    # histogram
    a = Ax(560, 60, 170, 110, (-3, 3), (0, 0.45)); a.frame(f, xt=[], yt=[])
    f.text(645, 50, "sampling distribution", 12.5, weight="bold", fill=WARM)
    curve(f, a, stats.norm.pdf, -3, 3, WARM, 2.4, fill=WARM)
    f.line(512, 120, 558, 120, INK, 1.4, arrow="end")
    f.text(380, 232, "The sampling distribution says how a statistic varies from sample to sample.", 12, fill=MUTE)
    f.text(380, 250, "Chi-square, t and F are the three reference curves used in Module 3.", 12, fill=MUTE)
    f.save()


def chi2_pdf():
    f = Fig("chi2_pdf", 760, 275, "Chi-square densities for 1, 2, 4 and 9 degrees of freedom and the upper 5 percent tail for 5 degrees")
    a = Ax(55, 35, 320, 165, (0, 16), (0, 0.55))
    a.frame(f, xt=[0, 4, 8, 12, 16], yt=[0, 0.25, 0.5], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 24, "χ² with ν degrees of freedom", 13.5, weight="bold")
    for nu, c in ((1, PURP), (2, ACC), (4, GREEN), (9, WARM)):
        curve(f, a, lambda x, nu=nu: stats.chi2.pdf(x, nu), 0.4 if nu == 1 else 0.001, 16, c, clip_y=.53)
    legend(f, 250, 45, [(PURP, "ν = 1"), (ACC, "ν = 2"), (GREEN, "ν = 4"), (WARM, "ν = 9")], 16)
    b = Ax(450, 35, 290, 165, (0, 20), (0, 0.17))
    b.frame(f, xt=[0, 5, 11.07, 15, 20], yt=[0, 0.05, 0.1, 0.15], xl="x", yfmt=lambda v: f"{v:g}", xfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 24, "ν = 5: upper 5% tail starts at 11.07", 13.5, weight="bold")
    xs = np.linspace(11.07, 20, 40); f.poly([(b.px(11.07), b.py(0))] + [(b.px(x), b.py(stats.chi2.pdf(x, 5))) for x in xs] + [(b.px(20), b.py(0))], WARM, WARM, 0, .4, True)
    curve(f, b, lambda x: stats.chi2.pdf(x, 5), 0.001, 20, ACC)
    f.text(b.px(15), b.py(0.045), "area 0.05", 12, fill=WARM, weight="bold")
    f.text(380, 262, "Only positive values; right-skewed; mean ν and variance 2ν. Skew fades and the bump moves right as ν grows.", 12, fill=MUTE)
    f.save()


def t_pdf():
    f = Fig("t_pdf", 760, 300, "Student t densities with 1, 3 and 10 degrees of freedom against the standard normal, and the tails zoomed")
    a = Ax(55, 35, 320, 165, (-5, 5), (0, 0.45))
    a.frame(f, xt=[-4, -2, 0, 2, 4], xl="t", yt=[])
    f.text(a.x0 + a.w / 2, 24, "t distribution vs normal", 13.5, weight="bold")
    curve(f, a, stats.norm.pdf, -5, 5, INK, 1.6)
    for nu, c in ((1, WARM), (3, GREEN), (10, ACC)):
        curve(f, a, lambda x, nu=nu: stats.t.pdf(x, nu), -5, 5, c, 2.4)
    legend(f, 258, 45, [(INK, "normal"), (ACC, "t, ν = 10"), (GREEN, "t, ν = 3"), (WARM, "t, ν = 1")], 16)
    b = Ax(450, 35, 290, 165, (1.5, 4.5), (0, 0.15))
    b.frame(f, xt=[2, 3, 4], xl="t (right tail)", yt=[], xfmt=lambda v: f"{v:g}")
    f.text(b.x0 + b.w / 2, 24, "tails: the t keeps more probability out here", 12.5, weight="bold")
    curve(f, b, stats.norm.pdf, 1.5, 4.5, INK, 1.6)
    for nu, c in ((1, WARM), (3, GREEN), (10, ACC)):
        curve(f, b, lambda x, nu=nu: stats.t.pdf(x, nu), 1.5, 4.5, c, 2.4)
    f.text(380, 270, "Same bell shape and symmetry about 0, but heavier tails (extra uncertainty from estimating σ by s). ν → ∞ gives the normal.", 12, fill=MUTE)
    f.text(380, 288, "95% two-sided critical values: ν = 1: 12.71, ν = 3: 3.18, ν = 10: 2.23, ν = 9: 2.26, normal: 1.96.", 12, fill=MUTE)
    f.save()


def f_pdf():
    f = Fig("f_pdf", 760, 290, "F densities for several degrees of freedom and the upper 5 percent tail for 5 and 10 degrees of freedom")
    a = Ax(55, 35, 320, 165, (0, 5), (0, 1.05))
    a.frame(f, xt=[0, 1, 2, 3, 4, 5], yt=[0, 0.5, 1], xl="x", yfmt=lambda v: f"{v:g}")
    f.text(a.x0 + a.w / 2, 24, "F(ν₁, ν₂)", 13.5, weight="bold")
    for (d1, d2), c in (((2, 10), PURP), ((5, 10), ACC), ((10, 10), GREEN), ((10, 50), WARM)):
        curve(f, a, lambda x, d1=d1, d2=d2: stats.f.pdf(x, d1, d2), 0.02, 5, c, clip_y=1.02)
    legend(f, 250, 45, [(PURP, "(2, 10)"), (ACC, "(5, 10)"), (GREEN, "(10, 10)"), (WARM, "(10, 50)")], 16)
    b = Ax(450, 35, 290, 165, (0, 6), (0, 0.75))
    b.frame(f, xt=[0, 1, 2, 3.33, 4, 5, 6], yt=[0, 0.25, 0.5], xl="x", yfmt=lambda v: f"{v:g}", xfmt=lambda v: "3.33" if abs(v - 3.33) < 1e-9 else f"{v:g}")
    f.text(b.x0 + b.w / 2, 24, "F(5, 10): upper 5% tail starts at 3.33", 13.5, weight="bold")
    xs = np.linspace(3.3258, 6, 40); f.poly([(b.px(3.3258), b.py(0))] + [(b.px(x), b.py(stats.f.pdf(x, 5, 10))) for x in xs] + [(b.px(6), b.py(0))], WARM, WARM, 0, .4, True)
    curve(f, b, lambda x: stats.f.pdf(x, 5, 10), 0.01, 6, ACC)
    f.text(b.px(4.6), b.py(0.11), "area 0.05", 12, fill=WARM, weight="bold")
    f.text(380, 270, "Positive, right-skewed, and built from two degrees of freedom: numerator ν₁ (top) and denominator ν₂ (bottom). Order matters.", 12, fill=MUTE)
    f.save()


def samp_relations():
    f = Fig("samp_relations", 760, 250, "How chi-square, t and F are built from standard normals")
    def box(x, y, w, h, t, sub, c, cl):
        f.rect(x, y, w, h, cl, c, 1.6, rx=8); f.text(x + w / 2, y + 23, t, 14, weight="bold", fill=c); f.text(x + w / 2, y + 41, sub, 11.5)
    box(20, 90, 130, 52, "Z ~ N(0,1)", "standard normal", GREEN, GREEN_L)
    box(250, 20, 190, 56, "χ²ν = Z₁²+…+Zν²", "sum of ν squares", PURP, PURP_L)
    box(250, 160, 190, 56, "χ² (another)", "independent copy", PURP, PURP_L)
    box(540, 20, 200, 56, "t = Z / √(χ²ν/ν)", "normal ÷ scaled chi", ACC, ACC_L)
    box(540, 160, 200, 56, "F = (χ²₁/ν₁)/(χ²₂/ν₂)", "ratio of scaled chis", WARM, WARM_L)
    f.line(150, 105, 248, 52, INK, 1.6, arrow="end"); f.text(185, 68, "square, add ν", 11, "middle", MUTE, italic=True)
    f.line(440, 48, 538, 48, INK, 1.6, arrow="end"); f.text(489, 40, "divide Z by it", 11, "middle", MUTE, italic=True)
    f.line(150, 130, 540, 52, MUTE, 1.2, dash="4 3")
    f.line(440, 62, 540, 180, INK, 1.4, arrow="end"); f.line(440, 188, 538, 188, INK, 1.6, arrow="end")
    f.text(489, 180, "ratio", 11, "middle", MUTE, italic=True)
    f.text(380, 240, "Take-away: every test in Module 3 compares a statistic to one of these three reference curves.", 12, fill=MUTE)
    f.save()


FIGS = [dist_map, binom_shapes, binom_paths, geom_nb, pois_shapes, pois_approx, unif, norm_rule, norm_z, exp_pdf, exp_memoryless,
        gamma_pdf, weibull, clt_exp, clt_cc, samp_idea, chi2_pdf, t_pdf, f_pdf, samp_relations]

if __name__ == "__main__":
    for fn in FIGS:
        fn()
    print("wrote", len(FIGS), "figures to", mf.OUT)
