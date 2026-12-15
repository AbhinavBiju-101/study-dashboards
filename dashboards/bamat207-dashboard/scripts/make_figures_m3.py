"""Generate the Module 3 SVG diagrams into templates/m3/fig/*.svg (curves computed with scipy, same numbers as check_numbers_m3.py).
Re-run:  python scripts/make_figures_m3.py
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
mf.OUT = os.path.join(ROOT, "templates", "m3", "fig")
os.makedirs(mf.OUT, exist_ok=True)
N = stats.norm


def shade(f, a, fn, x0, x1, color, op=0.35, n=80):
    xs = np.linspace(x0, x1, n)
    pts = [(a.px(x), a.py(fn(x))) for x in xs]
    f.poly([(a.px(x0), a.py(0))] + pts + [(a.px(x1), a.py(0))], color, color, 0, op, True)


def curve(f, a, fn, x0, x1, color=INK, sw=2.4, n=200):
    xs = np.linspace(x0, x1, n)
    f.poly([(a.px(x), a.py(fn(x))) for x in xs], stroke=color, sw=sw)


def box(f, x, y, w, h, t, sub, c, cl, ts=13.5):
    f.rect(x, y, w, h, cl, c, 1.6, rx=8)
    f.text(x + w / 2, y + (h / 2 - 2 if sub else h / 2 + 5), t, ts, weight="bold", fill=c)
    if sub:
        f.text(x + w / 2, y + h / 2 + 15, sub, 11.5, fill=INK)


def arrow(f, x1, y1, x2, y2, label=None, lx=None, ly=None):
    f.line(x1, y1, x2, y2, INK, 1.6, arrow="end")
    if label:
        f.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 - 7, label, 11, "middle", MUTE, italic=True)


# ------------------------------------------------------------------ 1. logic of a test
def logic_flow():
    f = Fig("logic_flow", 780, 200, "The logic of a hypothesis test: assume H0, look at the data, ask if it is too surprising")
    xs = [12, 168, 324, 480, 636]
    items = [("1. Assume H0", "'nothing new' claim", ACC, ACC_L), ("2. Collect data", "one random sample", ACC, ACC_L),
             ("3. Statistic", "one summary number", PURP, PURP_L), ("4. Surprised?", "rare if H0 true?", WARM, WARM_L),
             ("5. Decide", "reject H0 or not", GREEN, GREEN_L)]
    for x, (t, s, c, cl) in zip(xs, items):
        box(f, x, 40, 132, 62, t, s, c, cl)
    for i in range(4):
        arrow(f, xs[i] + 134, 71, xs[i + 1] - 2, 71)
    f.text(390, 135, "Very rare under H0  →  reject H0 (data support H1).     Not rare  →  fail to reject H0 (no evidence against it).", 12.5, fill=INK)
    f.text(390, 160, "Like a trial: the defendant is presumed innocent until the evidence is too unlikely under innocence.", 12, fill=MUTE, italic=True)
    f.save()


# ------------------------------------------------------------------ 2. one- and two-sided regions
def sides():
    f = Fig("sides", 780, 262, "Rejection regions for two-sided, right-tailed and left-tailed tests at 5 percent")
    pdf = N.pdf
    specs = [("Two-sided   H1: μ ≠ μ₀", [(-4, -1.96), (1.96, 4)], ["-1.96", "1.96"], [-1.96, 1.96], "0.025 each tail"),
             ("Right-tailed   H1: μ > μ₀", [(1.645, 4)], ["1.645"], [1.645], "0.05"),
             ("Left-tailed   H1: μ < μ₀", [(-4, -1.645)], ["-1.645"], [-1.645], "0.05")]
    for i, (ttl, regs, labs, cs, note) in enumerate(specs):
        a = Ax(35 + i * 255, 50, 215, 120, (-4, 4), (0, 0.45))
        a.frame(f, xt=[-3, -2, -1, 0, 1, 2, 3], xl="z")
        f.text(a.x0 + a.w / 2, 30, ttl, 13, weight="bold", fill=INK)
        for lo, hi in regs:
            shade(f, a, pdf, lo, hi, WARM, 0.5)
        curve(f, a, pdf, -4, 4)
        for c in cs:
            f.line(a.px(c), a.py(0), a.px(c), a.py(0.2), WARM, 1.6, dash="4 3")
        f.text(a.x0 + a.w / 2, 232, note, 12, fill=WARM, weight="bold")
    f.text(390, 255, "Orange = reject H0. The direction of H1 decides which tail(s) hold the rejection region.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 3. error matrix
def err_matrix():
    f = Fig("err_matrix", 760, 290, "The four outcomes of a test: truth against decision")
    f.text(440, 28, "Our decision", 13.5, weight="bold")
    f.text(70, 150, "Truth", 13.5, weight="bold", rot=-90)
    f.text(325, 62, "Reject H0", 12.5, fill=INK, weight="bold"); f.text(565, 62, "Fail to reject H0", 12.5, fill=INK, weight="bold")
    f.text(170, 112, "H0 is true", 12.5, "end", INK, weight="bold"); f.text(170, 212, "H0 is false", 12.5, "end", INK, weight="bold")
    def cell(x, y, t, s, c, cl):
        f.rect(x, y, 230, 90, cl, c, 1.8, rx=8); f.text(x + 115, y + 36, t, 14.5, weight="bold", fill=c); f.text(x + 115, y + 58, s, 12)
    cell(210, 72, "Type I error", "prob = α (significance level)", WARM, WARM_L)
    cell(450, 72, "Correct", "prob = 1 − α", GREEN, GREEN_L)
    cell(210, 172, "Correct", "prob = 1 − β = power", GREEN, GREEN_L)
    cell(450, 172, "Type II error", "prob = β", WARM, WARM_L)
    f.text(325, 148, "false alarm", 11.5, fill=MUTE, italic=True); f.text(565, 248, "missed detection", 11.5, fill=MUTE, italic=True)
    f.save()


# ------------------------------------------------------------------ 4. alpha, beta, power pictures
def _ab_panel(f, x0, n, ttl):
    se = 10 / math.sqrt(n); crit = 100 + stats.norm.ppf(.95) * se
    a = Ax(x0, 55, 340, 150, (90, 114), (0, 0.34 if n == 25 else 0.34))
    a.frame(f, xt=[92, 96, 100, 104, 108, 112], xl="sample mean  x̄")
    f.text(a.x0 + a.w / 2, 30, ttl, 13, weight="bold")
    h0 = lambda x: N.pdf(x, 100, se); h1 = lambda x: N.pdf(x, 104, se)
    shade(f, a, h1, 90, crit, PURP, 0.35); shade(f, a, h0, crit, 114, WARM, 0.5); shade(f, a, h1, crit, 114, GREEN, 0.28)
    curve(f, a, h0, 90, 114, INK); curve(f, a, h1, 90, 114, PURP)
    f.line(a.px(crit), a.py(0), a.px(crit), a.py(0.34), INK, 1.4, dash="5 3")
    f.text(a.px(crit), a.y0 - 4, f"cut-off {crit:.2f}", 11.5, fill=INK)
    beta = stats.norm.cdf((crit - 104) / se)
    return a, crit, beta


def alpha_beta():
    f = Fig("alpha_beta", 780, 305, "H0 and H1 sampling distributions with alpha, beta and power shaded, n=25 and n=64")
    for x0, n in ((40, 25), (430, 64)):
        a, crit, beta = _ab_panel(f, x0, n, f"n = {n}   (σ/√n = {10/math.sqrt(n):g})")
        f.text(x0 + 170, 262, f"β = {beta:.3f}   |   power = {1-beta:.3f}", 12.5, fill=INK, weight="bold")
        f.text(a.px(94.6), a.py(0.12), "H0: μ=100", 11.5, "middle", INK)
        f.text(a.px(110.2), a.py(0.12), "H1: μ=104", 11.5, "middle", PURP)
    f.text(390, 293, "Orange α = 0.05 (right tail of H0).  Purple = β (H1 area left of the cut-off).  Green = power.  Larger n narrows both curves.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 5. power curves
def power_curves():
    f = Fig("power_curves", 640, 290, "Power as a function of the true mean for n=25 and n=64")
    a = Ax(60, 30, 520, 190, (100, 110), (0, 1.02))
    a.frame(f, xt=[100, 102, 104, 106, 108, 110], yt=[0, .25, .5, .75, 1.0], xl="true mean μ", yl="power", grid=True)
    for n, col in ((25, PURP), (64, GREEN)):
        se = 10 / math.sqrt(n); crit = 100 + stats.norm.ppf(.95) * se
        xs = np.linspace(100, 110, 100)
        f.poly([(a.px(x), a.py(stats.norm.sf((crit - x) / se))) for x in xs], stroke=col, sw=2.8)
    f.line(a.px(100), a.py(.05), a.px(110), a.py(.05), WARM, 1.3, dash="4 3")
    f.text(a.px(109.9), a.py(.05) - 6, "α = 0.05", 11.5, "end", WARM)
    f.circle(a.px(104), a.py(0.6388), 4.5, PURP, PURP); f.text(a.px(104) + 8, a.py(0.6388) + 18, "0.639", 12, "start", PURP, weight="bold")
    f.circle(a.px(104), a.py(0.9400), 4.5, GREEN, GREEN); f.text(a.px(104) - 8, a.py(0.94) - 8, "0.940", 12, "end", GREEN, weight="bold")
    f.line(a.x0 + 330, 58, a.x0 + 352, 58, PURP, 3); f.text(a.x0 + 358, 62, "n = 25", 12.5, "start")
    f.line(a.x0 + 330, 78, a.x0 + 352, 78, GREEN, 3); f.text(a.x0 + 358, 82, "n = 64", 12.5, "start")
    f.text(320, 276, "At μ = 100 (H0 true) the curve equals α. Power climbs with the size of the true effect and with n.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 6. five-step recipe
def recipe():
    f = Fig("recipe", 780, 235, "Five-step recipe for any hypothesis test")
    steps = [("1", "State", "H0 and H1, choose α"), ("2", "Choose", "the test statistic"), ("3", "Compute", "from the sample"),
             ("4", "Compare", "cut-off or p-value"), ("5", "Conclude", "in plain words")]
    for i, (n_, t, s) in enumerate(steps):
        x = 12 + i * 156
        f.rect(x, 30, 136, 100, ACC_L, ACC, 1.6, rx=8)
        f.circle(x + 22, 52, 14, ACC, ACC); f.text(x + 22, 57, n_, 14, fill="#fff", weight="bold")
        f.text(x + 82, 56, t, 14.5, weight="bold", fill=ACC); f.text(x + 68, 96, s, 11.5)
        if i < 4:
            arrow(f, x + 138, 80, x + 154, 80)
    f.text(390, 165, "Decision rules (they always agree):", 12.5, weight="bold")
    f.text(390, 187, "statistic falls in the rejection region   ⇔   p-value ≤ α   ⇔   (for two-sided) the null value lies outside the confidence interval", 12.5)
    f.text(390, 215, "Decide α before looking at the data, otherwise the error rate you quote is not the error rate you ran.", 12, fill=MUTE, italic=True)
    f.save()


# ------------------------------------------------------------------ 7. p-value picture
def pvalue():
    f = Fig("pvalue", 700, 270, "p-value for z=2.1: both tails beyond 2.1 in absolute value")
    a = Ax(50, 40, 600, 170, (-4, 4), (0, 0.45))
    a.frame(f, xt=[-3, -2, -1, 0, 1, 2, 3], xl="z")
    shade(f, a, N.pdf, 2.1, 4, WARM, 0.55); shade(f, a, N.pdf, -4, -2.1, WARM, 0.55)
    curve(f, a, N.pdf, -4, 4)
    f.line(a.px(2.1), a.py(0), a.px(2.1), a.py(0.28), WARM, 2); f.text(a.px(2.1) + 6, a.py(0.28), "observed z = 2.1", 12, "start", WARM, weight="bold")
    f.line(a.px(-2.1), a.py(0), a.px(-2.1), a.py(0.28), WARM, 2, dash="4 3"); f.text(a.px(-2.1) - 6, a.py(0.28), "−2.1", 12, "end", WARM)
    f.text(a.px(3.05), a.py(0.1), "0.0179", 12, fill=WARM, weight="bold"); f.text(a.px(-3.05), a.py(0.1), "0.0179", 12, fill=WARM, weight="bold")
    f.text(a.px(-3.9), a.py(0.43), "p = 0.0179 + 0.0179 = 0.0357", 14, "start", INK, weight="bold")
    f.text(a.px(-3.9), a.py(0.385), "chance of a result at least", 12, "start", MUTE, italic=True); f.text(a.px(-3.9), a.py(0.345), "this extreme, if H0 is true", 12, "start", MUTE, italic=True)
    f.text(350, 258, "A p-value is a statement about the data given H0, not the probability that H0 is true.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 8. which test
def chooser():
    f = Fig("chooser", 780, 330, "Which parametric test: a decision guide for z, t and F")
    box(f, 290, 8, 200, 44, "What is being tested?", "", INK, "#efe9da", 13)
    cols = [(95, "Mean(s)", ACC, ACC_L), (390, "Proportion", GREEN, GREEN_L), (685, "Variances", WARM, WARM_L)]
    for cx, t, c, cl in cols:
        box(f, cx - 80, 85, 160, 40, t, "", c, cl)
        f.line(390, 52, cx, 85, INK, 1.4, arrow="end")
    # means branch
    box(f, 10, 165, 170, 48, "σ known or n large", "→ Z-test", ACC, ACC_L, 12.5)
    box(f, 10, 235, 170, 48, "σ unknown, n small", "→ t-test", ACC, ACC_L, 12.5)
    f.line(60, 125, 60, 163, INK, 1.4, arrow="end"); f.line(30, 214, 30, 233, INK, 1.2, arrow="end")
    f.text(192, 186, "one sample, or", 11, "start", MUTE, italic=True); f.text(192, 200, "two independent", 11, "start", MUTE, italic=True)
    f.text(192, 256, "paired data: t-test", 11, "start", MUTE, italic=True); f.text(192, 270, "on the differences", 11, "start", MUTE, italic=True)
    box(f, 310, 165, 160, 48, "np₀ and n(1−p₀) ≥ 10", "→ Z-test for p", GREEN, GREEN_L, 12.5)
    f.line(390, 125, 390, 163, INK, 1.4, arrow="end")
    f.text(390, 235, "small counts: use exact binomial test", 11, "middle", MUTE, italic=True)
    box(f, 600, 165, 170, 48, "σ₁² = σ₂² ?", "→ F-test", WARM, WARM_L, 12.5)
    f.line(685, 125, 685, 163, INK, 1.4, arrow="end")
    f.text(685, 235, "needs normal populations", 11, "middle", MUTE, italic=True)
    f.text(685, 252, "(sensitive to non-normality)", 11, "middle", MUTE, italic=True)
    f.text(390, 318, "Counts in categories (goodness of fit, independence) use the chi-square test, in Section 3.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 9. t critical values converge
def t_crit():
    f = Fig("t_crit", 640, 280, "Two-sided 5 percent t critical value against degrees of freedom, approaching 1.96")
    a = Ax(60, 30, 540, 180, (0, 60), (1.8, 4.5))
    a.frame(f, xt=[0, 10, 20, 30, 40, 50, 60], yt=[2, 2.5, 3, 3.5, 4, 4.5], xl="degrees of freedom  ν", yl="critical value", grid=True)
    xs = np.arange(2, 61)
    f.poly([(a.px(x), a.py(min(stats.t.isf(.025, x), 4.5))) for x in xs], stroke=ACC, sw=2.8)
    f.line(a.px(0), a.py(1.96), a.px(60), a.py(1.96), WARM, 1.6, dash="5 3"); f.text(a.px(58), a.py(1.96) - 8, "z = 1.96 (ν → ∞)", 12, "end", WARM, weight="bold")
    for v in (4, 9, 16, 30):
        c = stats.t.isf(.025, v); f.circle(a.px(v), a.py(c), 4, ACC, ACC)
        f.text(a.px(v) + 8, a.py(c) - 6, f"ν={v}: {c:.3f}", 11.5, "start", ACC)
    f.text(320, 268, "Small samples pay a penalty because s is itself uncertain; by ν ≈ 30 the penalty is small.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 10. paired vs independent
def paired():
    f = Fig("paired", 700, 300, "Paired data: before and after for six people, lines show the pairing")
    before = [84, 91, 78, 88, 95, 82]; after = [80, 85, 77, 82, 90, 79]
    a = Ax(110, 30, 200, 200, (0, 1), (70, 100))
    f.line(a.px(0), a.py(70), a.px(0), a.py(100), INK, 1.4); f.line(a.px(1), a.py(70), a.px(1), a.py(100), INK, 1.4)
    f.text(a.px(0), a.py(70) + 20, "Before", 13, weight="bold", fill=ACC); f.text(a.px(1), a.py(70) + 20, "After", 13, weight="bold", fill=WARM)
    for v in (70, 80, 90, 100):
        f.text(a.px(0) - 10, a.py(v) + 4, str(v), 11.5, "end", MUTE)
    for b_, a_ in zip(before, after):
        f.line(a.px(0), a.py(b_), a.px(1), a.py(a_), MUTE, 1.5)
        f.circle(a.px(0), a.py(b_), 4.5, ACC, ACC); f.circle(a.px(1), a.py(a_), 4.5, WARM, WARM)
    # right: differences
    d = np.array(before) - np.array(after)
    b = Ax(430, 30, 230, 200, (0, 8), (0, 1))
    f.line(b.px(0), b.py(0), b.px(8), b.py(0), INK, 1.4, arrow="end")
    for v in range(0, 9, 2):
        f.line(b.px(v), b.py(0), b.px(v), b.py(0) + 4, INK, 1); f.text(b.px(v), b.py(0) + 17, str(v), 11.5, fill=MUTE)
    f.text(b.px(4), b.py(0) + 36, "difference d = before − after", 12.5, italic=True)
    for i, v in enumerate(sorted(d)):
        f.circle(b.px(v), b.py(0.12) - 0, 6, GREEN, GREEN, op=0.8) if False else None
    counts = {}
    for v in d:
        k = counts.get(v, 0); counts[v] = k + 1
        f.circle(b.px(v), b.py(0) - 12 - 15 * k, 6, GREEN, GREEN, op=0.85)
    m = d.mean(); f.line(b.px(m), b.py(0), b.px(m), b.py(0.9), WARM, 2, dash="4 3")
    f.text(b.px(m), b.y0 + 6, "mean of d = 4.17", 12.5, fill=WARM, weight="bold")
    f.text(b.px(0.1), b.py(0.55), "all six d ≥ 1", 11.5, "start", MUTE, italic=True)
    f.text(350, 285, "People differ a lot from each other (70s to 90s) but every one dropped. Pairing removes that person-to-person noise.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 11. F test regions
def f_regions():
    f = Fig("f_regions", 700, 285, "F distribution with 9 and 7 degrees of freedom, observed F=2.34 and the two-sided critical values")
    d1, d2 = 9, 7
    pdf = lambda x: stats.f.pdf(x, d1, d2)
    a = Ax(50, 40, 600, 170, (0, 7), (0, 0.8))
    a.frame(f, xt=[0, 1, 2, 3, 4, 5, 6, 7], xl="F", yt=[])
    lo, hi = stats.f.ppf(.025, d1, d2), stats.f.isf(.025, d1, d2)
    shade(f, a, pdf, 0.001, lo, WARM, 0.5); shade(f, a, pdf, hi, 7, WARM, 0.5)
    curve(f, a, pdf, 0.02, 7)
    f.line(a.px(2.342), a.py(0), a.px(2.342), a.py(0.6), GREEN, 2.2); f.text(a.px(2.342) + 6, a.py(0.62), "observed F = 2.34", 12.5, "start", GREEN, weight="bold")
    f.text(a.px(lo), a.py(0) - 24 - 4, f"{lo:.3f}", 11.5, "start", WARM, weight="bold"); f.text(a.px(hi), a.py(0.12), f"{hi:.3f}", 11.5, "middle", WARM, weight="bold")
    f.text(a.px(5.5), a.py(0.3), "reject if F falls", 12, fill=MUTE, italic=True); f.text(a.px(5.5), a.py(0.25), "in an orange tail", 12, fill=MUTE, italic=True)
    f.text(350, 272, "2.34 sits well inside the middle: no evidence the variances differ (two-sided p = 0.275).", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 12. GOF bars
def gof_bars():
    f = Fig("gof_bars", 700, 290, "Observed and expected counts for 120 rolls of a die")
    obs = [25, 17, 15, 23, 24, 16]
    a = Ax(60, 30, 590, 190, (0.4, 6.6), (0, 30))
    a.frame(f, xt=[1, 2, 3, 4, 5, 6], yt=[0, 10, 20, 30], xl="face", yl="count", grid=True)
    for i, o in enumerate(obs):
        x = i + 1
        f.rect(a.px(x - 0.32), a.py(o), a.px(x) - a.px(x - 0.32) - 1, a.py(0) - a.py(o), ACC, ACC, 1, op=0.65)
        f.text(a.px(x - 0.16), a.py(o) - 5, str(o), 12, fill=ACC, weight="bold")
    f.line(a.px(0.4), a.py(20), a.px(6.6), a.py(20), WARM, 2.2, dash="6 4"); f.text(a.px(6.6), a.py(20) - 6, "expected 20 each", 12, "end", WARM, weight="bold")
    f.rect(a.px(1) - 0, 0, 0, 0)
    f.line(a.x0 + 330, 40, a.x0 + 352, 40, ACC, 8); f.text(a.x0 + 358, 44, "observed O", 12.5, "start")
    f.text(350, 278, "χ² = Σ (O − E)²/E = 5.0. The gaps look noticeable by eye, but chance alone produces gaps this big often.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 13. chi-square curves with stat
def chi_curves():
    f = Fig("chi_curves", 780, 305, "Chi-square reference curves: df 5 with statistic 5.0, and df 2 with statistic 7.26")
    for i, (df, stat, crit, ttl, xmax, p) in enumerate(((5, 5.0, 11.07, "Die example, df = 5", 18, 0.416), (2, 7.262, 5.991, "Independence example, df = 2", 12, 0.0265))):
        a = Ax(40 + i * 385, 50, 320, 150, (0, xmax), (0, 0.5 if df == 2 else 0.17))
        a.frame(f, xt=list(range(0, xmax + 1, 2)), xl="χ²")
        f.text(a.x0 + a.w / 2, 28, ttl, 13, weight="bold")
        pdf = lambda x, df=df: stats.chi2.pdf(x, df) if x > 0 else (0.5 if df == 2 else 0)
        shade(f, a, pdf, crit, xmax, WARM, 0.5); curve(f, a, pdf, 0.02, xmax)
        f.line(a.px(crit), a.py(0), a.px(crit), a.py(0.12 if df == 5 else 0.3), WARM, 1.8, dash="4 3")
        f.text(a.px(crit) + 5, a.py(0.115 if df == 5 else 0.29), f"5% cut-off {crit:g}", 11.5, "start", WARM)
        col = GREEN if stat < crit else WARM
        f.line(a.px(stat), a.py(0), a.px(stat), a.py(0.1 if df == 5 else 0.2), col, 2.6)
        f.text(a.px(stat) + (-6 if df == 5 else 6), a.py(0.03 if df == 5 else 0.21) - 6, f"observed {stat:g}", 12, "end" if df == 5 else "start", col, weight="bold")
        f.text(a.x0 + a.w / 2, 255, f"p = {p:g}", 13, weight="bold", fill=col)
    f.text(390, 292, "Always the right tail: a big χ² means the counts are far from what H0 predicts. Green: stays inside. Orange: lands in the tail.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 14. contingency table
def contingency():
    f = Fig("contingency", 760, 290, "Observed and expected counts in a 2 by 3 contingency table")
    obs = [[90, 30, 10], [70, 40, 20]]; E = [[80, 35, 15], [80, 35, 15]]
    cols = ["Low", "Medium", "High"]; rows = ["Group A", "Group B"]
    f.text(200, 28, "Observed O", 13.5, weight="bold", fill=ACC); f.text(570, 28, "Expected E = (row total × column total) / n", 13.5, weight="bold", fill=WARM)
    for t, x0, vals, col, cl in ((0, 70, obs, ACC, ACC_L), (1, 440, E, WARM, WARM_L)):
        for j, c in enumerate(cols):
            f.text(x0 + 70 + j * 70 + 35 - 35 + 25, 56, c, 12, fill=MUTE)
        for i, r in enumerate(rows):
            f.text(x0 - 6, 100 + i * 50, r, 12, "end", MUTE)
            for j in range(3):
                f.rect(x0 + 40 + j * 70, 70 + i * 50, 66, 44, cl, col, 1.4, rx=5)
                f.text(x0 + 40 + j * 70 + 33, 98 + i * 50, f"{vals[i][j]:g}", 16, weight="bold", fill=col)
    f.text(380, 120, "→", 24, fill=MUTE)
    f.text(380, 190, "Row totals: A 130, B 130.  Column totals: 160, 70, 30.  n = 260.", 12.5)
    f.text(380, 212, "E for Group A, Low = 130 × 160 / 260 = 80.", 12.5)
    f.text(380, 234, "χ² = Σ (O − E)²/E = 7.262,   df = (2−1)(3−1) = 2,   p = 0.0265", 13.5, weight="bold", fill=INK)
    f.text(380, 264, "H0 says the group does not matter: every group has the same mix, so E comes from the margins alone.", 12, fill=MUTE, italic=True)
    f.save()


# ------------------------------------------------------------------ 15. df bookkeeping
def df_rules():
    f = Fig("df_rules", 760, 220, "How degrees of freedom are counted for the two chi-square tests")
    f.rect(20, 25, 340, 100, ACC_L, ACC, 1.6, rx=8); f.text(190, 48, "Goodness of fit", 15, weight="bold", fill=ACC)
    f.text(190, 80, "df = k − 1 − m", 16, weight="bold", fill=INK)
    f.text(190, 104, "k categories, m parameters estimated from the data", 11.5)
    f.rect(400, 25, 340, 100, WARM_L, WARM, 1.6, rx=8); f.text(570, 48, "Independence", 15, weight="bold", fill=WARM)
    f.text(570, 80, "df = (r − 1)(c − 1)", 16, weight="bold", fill=INK)
    f.text(570, 104, "r rows, c columns in the table", 11.5)
    f.text(190, 155, "Die: k = 6, m = 0 → df 5", 12.5); f.text(190, 175, "Poisson with λ estimated: k = 4, m = 1 → df 2", 12.5)
    f.text(570, 155, "2 × 3 table → df = 1 × 2 = 2", 12.5); f.text(570, 175, "Each free total is a constraint, hence the minus ones.", 12.5)
    f.text(380, 208, "Using the wrong df changes the cut-off and the p-value (Poisson example: p = 0.480 with df 2, 0.690 with df 3).", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 16. CI anatomy
def ci_anatomy():
    f = Fig("ci_anatomy", 760, 190, "Anatomy of a confidence interval: estimate, margin of error, endpoints")
    a = Ax(60, 60, 640, 60, (498, 508), (0, 1))
    f.line(a.px(498), 100, a.px(508), 100, INK, 1.4, arrow="end")
    for v in range(498, 509, 2):
        f.line(a.px(v), 100, a.px(v), 105, INK, 1); f.text(a.px(v), 120, str(v), 11.5, fill=MUTE)
    lo, hi, mid = 500.187, 505.413, 502.8
    f.rect(a.px(lo), 78, a.px(hi) - a.px(lo), 14, ACC_L, ACC, 1.6, rx=3)
    f.line(a.px(lo), 70, a.px(lo), 100, ACC, 2.4); f.line(a.px(hi), 70, a.px(hi), 100, ACC, 2.4)
    f.circle(a.px(mid), 85, 6, WARM, WARM)
    f.text(a.px(lo), 62, "500.19", 12.5, fill=ACC, weight="bold"); f.text(a.px(hi), 62, "505.41", 12.5, fill=ACC, weight="bold")
    f.text(a.px(mid), 62, "x̄ = 502.8", 12.5, fill=WARM, weight="bold")
    f.line(a.px(mid), 140, a.px(hi), 140, INK, 1.4, arrow="end"); f.line(a.px(mid), 140, a.px(lo), 140, INK, 1.4, arrow="end")
    f.text((a.px(mid) + a.px(hi)) / 2, 134, "margin 2.61", 11.5, fill=INK, italic=True); f.text((a.px(mid) + a.px(lo)) / 2, 134, "margin 2.61", 11.5, fill=INK, italic=True)
    f.text(380, 172, "interval = estimate ± (critical value × standard error) = 502.8 ± 1.96 × 8/√36", 13, weight="bold")
    f.save()


# ------------------------------------------------------------------ 17. coverage of 20 intervals
def ci_coverage():
    f = Fig("ci_coverage", 700, 442, "Twenty 95 percent confidence intervals from twenty samples; the true mean is 100")
    rng = np.random.default_rng(3); X = rng.normal(100, 10, (20, 25)); xb = X.mean(1); m = 1.96 * 2
    a = Ax(60, 52, 590, 330, (92, 109), (0, 21))
    f.line(a.px(92), a.py(0) + 8, a.px(109), a.py(0) + 8, INK, 1.4, arrow="end")
    for v in range(92, 109, 2):
        f.line(a.px(v), a.py(0) + 8, a.px(v), a.py(0) + 12, INK, 1); f.text(a.px(v), a.py(0) + 25, str(v), 11.5, fill=MUTE)
    f.line(a.px(100), a.py(0) + 4, a.px(100), a.py(21), WARM, 1.8, dash="5 3"); f.text(a.px(100), 40, "true μ = 100", 12.5, fill=WARM, weight="bold")
    miss = 0
    for i, v in enumerate(xb):
        y = a.py(i + 1); bad = abs(v - 100) > m; miss += bad
        col = WARM if bad else ACC
        f.line(a.px(v - m), y, a.px(v + m), y, col, 2.6 if bad else 2); f.circle(a.px(v), y, 3.4, col, col)
    f.text(640, 22, f"{20-miss} of 20 contain μ", 12.5, "end", ACC, weight="bold"); f.text(640, 40, f"{miss} miss (orange)", 12.5, "end", WARM, weight="bold")
    f.text(350, 433, "Each line is one sample's interval. About 1 in 20 misses; the method is 95 percent reliable, any single interval is hit or miss.", 11.5, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 18. width vs n and level
def ci_width():
    f = Fig("ci_width", 700, 280, "Margin of error against sample size for 90, 95 and 99 percent confidence, sigma = 8")
    a = Ax(65, 30, 580, 190, (0, 200), (0, 5))
    a.frame(f, xt=[0, 50, 100, 150, 200], yt=[0, 1, 2, 3, 4, 5], xl="sample size  n", yl="margin of error", grid=True)
    for lvl, col in ((.90, GREEN), (.95, ACC), (.99, WARM)):
        z = stats.norm.ppf(1 - (1 - lvl) / 2); xs = np.arange(18, 201)
        f.poly([(a.px(x), a.py(min(z * 8 / math.sqrt(x), 5))) for x in xs], stroke=col, sw=2.6)
        ly = {.90: 76, .95: 58, .99: 40}[lvl]; f.line(430, ly, 452, ly, col, 3); f.text(458, ly + 4, f"{int(lvl*100)}%  (z = {z:.3f})", 12, "start", col, weight="bold")
    f.circle(a.px(62), a.py(1.96 * 8 / math.sqrt(62)), 4.5, INK, INK); f.line(a.px(62), a.py(1.96 * 8 / math.sqrt(62)), a.px(92), a.py(3.0), MUTE, 1.2); f.text(a.px(92), a.py(3.0) - 6, "n = 62 gives margin 2 (for 95%)", 11.5, "start")
    f.text(350, 270, "Halving the margin needs four times the sample (margin ∝ 1/√n). Higher confidence costs width.", 12, fill=MUTE)
    f.save()


# ------------------------------------------------------------------ 19. duality
def duality():
    f = Fig("duality", 760, 230, "A two-sided test rejects exactly when the null value is outside the confidence interval")
    a = Ax(60, 40, 640, 60, (44, 54), (0, 1))
    lo, hi = 45.98, 50.42
    f.line(a.px(44), 100, a.px(54), 100, INK, 1.4, arrow="end")
    for v in range(44, 55, 2):
        f.line(a.px(v), 100, a.px(v), 105, INK, 1); f.text(a.px(v), 120, str(v), 11.5, fill=MUTE)
    f.rect(a.px(lo), 78, a.px(hi) - a.px(lo), 14, ACC_L, ACC, 1.6, rx=3); f.circle(a.px(48.2), 85, 5.5, ACC, ACC)
    f.text(a.px(48.2), 66, "95% CI for μ: 45.98 to 50.42   (x̄ = 48.2)", 12.5, fill=ACC, weight="bold")
    for v, ok in ((50, True), (52, False)):
        col = GREEN if ok else WARM
        f.line(a.px(v), 72, a.px(v), 100, col, 2.4, dash="4 3")
    f.text(a.px(50) - 6, 150, "H0: μ = 50", 12.5, "end", GREEN, weight="bold"); f.text(a.px(50) - 6, 168, "inside the interval", 12, "end", GREEN)
    f.text(a.px(50) - 6, 186, "→ fail to reject (p = 0.0996)", 12, "end", GREEN)
    f.text(a.px(52) + 6, 150, "H0: μ = 52", 12.5, "start", WARM, weight="bold"); f.text(a.px(52) + 6, 168, "outside the interval", 12, "start", WARM)
    f.text(a.px(52) + 6, 186, "→ reject at 5%", 12, "start", WARM)
    f.text(380, 218, "The interval is the set of all null values a 5% test would not reject.", 12, fill=MUTE, italic=True)
    f.save()


FIGS = [logic_flow, sides, err_matrix, alpha_beta, power_curves, recipe, pvalue, chooser, t_crit, paired, f_regions,
        gof_bars, chi_curves, contingency, df_rules, ci_anatomy, ci_coverage, ci_width, duality]

if __name__ == "__main__":
    for fn in FIGS:
        fn()
    print("wrote", len(FIGS), "figures to", mf.OUT)
