"""Generate the Module 4 SVG diagrams into templates/m4/fig/*.svg (all data/lines computed; same data and seeds as check_numbers_m4.py).
Re-run:  python scripts/make_figures_m4.py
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
mf.OUT = os.path.join(ROOT, "templates", "m4", "fig")
os.makedirs(mf.OUT, exist_ok=True)

# ---- data (identical to check_numbers_m4.py)
X_A = np.array([2, 3, 5, 6, 8, 9, 11, 12.]); Y_A = np.array([52, 55, 61, 60, 72, 70, 83, 88.])
B1 = 3.5; B0 = 43.125
X1 = np.array([3, 5, 4, 8, 6, 10, 7, 12, 9, 11, 14, 13.]); X2 = np.array([3, 3, 4, 6, 2, 4, 5, 6, 5, 5, 8, 7.]); Y_C = np.array([41, 52, 50, 65, 47, 62, 65, 80, 66, 70, 99, 86.])


def dots(f, a, xs, ys, col=ACC, r=4.2, op=0.9):
    for x, y in zip(xs, ys):
        f.circle(a.px(x), a.py(y), r, col, col, 1, op)


def seg(f, a, x0, y0, x1, y1, col=INK, sw=2.4, dash=None, arrow=None):
    f.line(a.px(x0), a.py(y0), a.px(x1), a.py(y1), col, sw, dash, arrow)


def box(f, x, y, w, h, t, sub, c, cl, ts=13.5):
    f.rect(x, y, w, h, cl, c, 1.6, rx=8)
    f.text(x + w / 2, y + (h / 2 - 2 if sub else h / 2 + 5), t, ts, weight="bold", fill=c)
    if sub:
        f.text(x + w / 2, y + h / 2 + 15, sub, 11.5, fill=INK)


def arrow(f, x1, y1, x2, y2, label=None, lx=None, ly=None):
    f.line(x1, y1, x2, y2, INK, 1.6, arrow="end")
    if label:
        f.text(lx if lx is not None else (x1 + x2) / 2, ly if ly is not None else (y1 + y2) / 2 - 7, label, 11, "middle", MUTE, italic=True)


def plain_axes(f, a, xl="", yl=""):
    """Axes without ticks (for schematic scatter panels)."""
    f.line(a.x0, a.y0 + a.h, a.x0 + a.w + 5, a.y0 + a.h, INK, 1.3, arrow="end"); f.line(a.x0, a.y0 + a.h, a.x0, a.y0 - 5, INK, 1.3, arrow="end")
    if xl:
        f.text(a.x0 + a.w / 2, a.y0 + a.h + 16, xl, 12, fill=INK, italic=True)
    if yl:
        f.text(a.x0 - 8, a.y0 + a.h / 2, yl, 12, fill=INK, italic=True, rot=-90)


def fit(xs, ys):
    b = np.polyfit(xs, ys, 1); return b[0], b[1]


# ================================================================== 1. correlation gallery
def corr_gallery():
    f = Fig("corr_gallery", 780, 420, "Six scatter plots with their Pearson correlations")
    rng = np.random.default_rng(21); n = 40
    z1 = rng.normal(size=n); z2 = rng.normal(size=n)
    xs = rng.uniform(-2, 2, n); out_x = np.append(rng.normal(0, 1, 24), 9.); out_y = np.append(rng.normal(0, 1, 24), 9.)
    panels = [("strong positive", z1, 0.92 * z1 + math.sqrt(1 - 0.92**2) * z2, ACC), ("moderate positive", z1, 0.5 * z1 + math.sqrt(1 - .25) * z2, ACC),
              ("no relationship", z1, z2, MUTE), ("strong negative", z1, -0.92 * z1 + math.sqrt(1 - 0.92**2) * z2, WARM),
              ("perfect curve, no line", xs, xs**2 + 0.05 * rng.normal(size=n), PURP), ("one far point creates r", out_x, out_y, GREEN)]
    for i, (ttl, xx, yy, col) in enumerate(panels):
        c, rw = i % 3, i // 3
        a = Ax(40 + c * 250, 36 + rw * 190, 190, 120, (xx.min() - 0.3, xx.max() + 0.3), (yy.min() - 0.3, yy.max() + 0.3))
        plain_axes(f, a); dots(f, a, xx, yy, col, 3.2, 0.75)
        f.text(a.x0 + a.w / 2, a.y0 - 14, ttl, 12.5, weight="bold", fill=INK)
        f.text(a.x0 + a.w / 2, a.y0 + a.h + 18, f"r = {np.corrcoef(xx, yy)[0, 1]:+.2f}", 13, weight="bold", fill=col)
    f.text(390, 410, "The number r alone cannot tell these apart from similar-looking summaries: always draw the scatter plot first.", 12, fill=MUTE)
    f.save()


# ================================================================== 2. quadrants
def quadrants():
    f = Fig("quadrants", 700, 345, "Scatter of study hours and marks split by the means: all points lie in the positive-product quadrants")
    a = Ax(60, 30, 580, 240, (0, 14), (45, 95)); a.frame(f, xt=[0, 2, 4, 6, 8, 10, 12, 14], yt=[50, 60, 70, 80, 90], xl="study hours  x", yl="marks  y")
    mx, my = X_A.mean(), Y_A.mean()
    f.rect(a.px(mx), a.y0, a.px(14) - a.px(mx), a.py(my) - a.y0, GREEN_L, GREEN, 0, 0, op=0.55)
    f.rect(a.x0, a.py(my), a.px(mx) - a.x0, a.y0 + a.h - a.py(my), GREEN_L, GREEN, 0, 0, op=0.55)
    f.rect(a.x0, a.y0, a.px(mx) - a.x0, a.py(my) - a.y0, WARM_L, WARM, 0, 0, op=0.45)
    f.rect(a.px(mx), a.py(my), a.px(14) - a.px(mx), a.y0 + a.h - a.py(my), WARM_L, WARM, 0, 0, op=0.45)
    f.line(a.px(mx), a.y0, a.px(mx), a.y0 + a.h, MUTE, 1.4, dash="5 3"); f.line(a.x0, a.py(my), a.x0 + a.w, a.py(my), MUTE, 1.4, dash="5 3")
    dots(f, a, X_A, Y_A, ACC, 5)
    f.text(a.px(mx) + 6, a.y0 + 14, "x̄ = 7", 11.5, "start", MUTE); f.text(a.x0 + a.w - 4, a.py(my) - 6, "ȳ = 67.6", 11.5, "end", MUTE)
    f.text(a.px(11), a.py(91), "(x−x̄)(y−ȳ) > 0", 12, fill=GREEN, weight="bold"); f.text(a.px(4.4), a.py(47.5), "(x−x̄)(y−ȳ) > 0", 12, fill=GREEN, weight="bold")
    f.text(a.px(3), a.py(91), "product < 0", 12, fill=WARM); f.text(a.px(11), a.py(50), "product < 0", 12, fill=WARM)
    f.text(350, 336, "r = Σ(x−x̄)(y−ȳ) / √(Σ(x−x̄)² Σ(y−ȳ)²) = 322 / √(92 × 1181.9) = 0.977", 12, fill=MUTE)
    f.save()


# ================================================================== 3. Anscombe
def anscombe():
    f = Fig("anscombe", 780, 440, "Anscombe's quartet: four data sets with identical r and identical fitted line but very different scatter plots")
    ya = [[8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68], [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74],
          [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73], [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]]
    xa = [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5]; x4 = [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8]
    names = ["I  roughly linear", "II  curved", "III  one outlier", "IV  one point decides"]
    cols = [ACC, PURP, WARM, GREEN]
    for i in range(4):
        xx = np.array(x4 if i == 3 else xa, float); yy = np.array(ya[i]); c, rw = i % 2, i // 2
        a = Ax(55 + c * 380, 38 + rw * 195, 300, 125, (2, 20), (2, 14)); a.frame(f, xt=[4, 8, 12, 16, 20], yt=[4, 8, 12], xl="x" if rw else "", yl="y" if c == 0 else "")
        sl, ic = fit(xx, yy); seg(f, a, 3, ic + sl * 3, 19.5, ic + sl * 19.5, MUTE, 1.6, "5 3"); dots(f, a, xx, yy, cols[i], 4.2)
        f.text(a.x0 + 10, a.y0 + 12, names[i], 12.5, "start", cols[i], weight="bold")
    f.text(390, 428, "All four: r = 0.816, line y = 3.0 + 0.5x, same means and spreads. Only the picture shows which line to trust.", 12, fill=MUTE)
    f.save()


# ================================================================== 4. Spearman on ranks
def spearman_ranks():
    f = Fig("spearman_ranks", 780, 318, "Monotone but curved data: Pearson r below 1 on raw values, Spearman exactly 1 on ranks")
    xs = np.array([1, 2, 3, 4, 5, 6.]); ys = np.array([2, 4, 9, 30, 60, 300.])
    a = Ax(60, 40, 280, 180, (0, 7), (0, 320)); a.frame(f, xt=[1, 2, 3, 4, 5, 6], yt=[0, 100, 200, 300], xl="x", yl="y")
    f.text(a.x0 + a.w / 2, 26, "raw values", 13, weight="bold"); dots(f, a, xs, ys, ACC, 5)
    sl, ic = fit(xs, ys); seg(f, a, 0.5, ic + sl * .5, 6.5, ic + sl * 6.5, WARM, 2, "5 3")
    f.text(a.x0 + a.w / 2, 274, f"Pearson r = {stats.pearsonr(xs, ys)[0]:.3f}  (a line fits poorly)", 12.5, fill=WARM, weight="bold")
    b = Ax(440, 40, 280, 180, (0, 7), (0, 7)); b.frame(f, xt=[1, 2, 3, 4, 5, 6], yt=[1, 2, 3, 4, 5, 6], xl="rank of x", yl="rank of y")
    f.text(b.x0 + b.w / 2, 26, "ranks", 13, weight="bold"); dots(f, b, stats.rankdata(xs), stats.rankdata(ys), GREEN, 5)
    seg(f, b, 0.5, 0.5, 6.5, 6.5, GREEN, 2, "5 3")
    f.text(b.x0 + b.w / 2, 274, "Spearman ρs = 1.000  (perfectly monotone)", 12.5, fill=GREEN, weight="bold")
    f.text(390, 306, "Spearman's coefficient is just Pearson's r computed on the ranks, so any rising relationship, curved or not, scores 1.", 12, fill=MUTE)
    f.save()


# ================================================================== 5. outlier robustness
def spearman_outlier():
    f = Fig("spearman_outlier", 780, 312, "An outlier drags Pearson's r down much more than Spearman's coefficient")
    xo = np.arange(1, 11.); yo = np.array([3, 1, 4, 2, 6, 5, 8, 7, 10, 30.]); y2 = yo.copy(); y2[-1] = 9
    for i, (yy, ttl) in enumerate(((y2, "without the odd point (y = 9)"), (yo, "last point recorded as y = 30"))):
        a = Ax(55 + i * 385, 40, 290, 160, (0, 11), (0, 32)); a.frame(f, xt=[2, 4, 6, 8, 10], yt=[0, 10, 20, 30], xl="x", yl="y" if i == 0 else "")
        f.text(a.x0 + a.w / 2, 26, ttl, 13, weight="bold"); dots(f, a, xo[:-1], yy[:-1], ACC, 4.5); dots(f, a, xo[-1:], yy[-1:], WARM if i else ACC, 5.5)
        sl, ic = fit(xo, yy); seg(f, a, .4, ic + sl * .4, 10.6, ic + sl * 10.6, MUTE, 1.8, "5 3")
        f.text(a.x0 + a.w / 2, 252, f"Pearson r = {stats.pearsonr(xo, yy)[0]:.3f}", 12.5, fill=INK, weight="bold"); f.text(a.x0 + a.w / 2, 270, f"Spearman ρs = {stats.spearmanr(xo, yy)[0]:.3f}", 12.5, fill=GREEN, weight="bold")
    f.text(390, 300, "Ranks only record order: 30 is the largest value whether it is 30 or 3000. That is why ρs is robust.", 12, fill=MUTE)
    f.save()


# ================================================================== 6. confounding / partial
def partial_diagram():
    f = Fig("partial_diagram", 780, 290, "Three correlated variables and the partial correlations that remain after removing the third")
    def node(x, y, t, s, c, cl):
        f.circle(x, y, 44, cl, c, 2); f.text(x, y - 2, t, 15, weight="bold", fill=c); f.text(x, y + 16, s, 11, fill=INK)
    node(390, 60, "y", "sales", WARM, WARM_L); node(130, 190, "x₁", "advertising", ACC, ACC_L); node(650, 190, "x₂", "salespeople", GREEN, GREEN_L)
    f.line(160, 163, 355, 90, INK, 2.2); f.line(425, 90, 620, 163, INK, 2.2); f.line(178, 190, 602, 190, INK, 2.2)
    f.text(225, 112, "r(y,x₁) = 0.942", 12.5, "middle", INK, weight="bold", rot=-22); f.text(555, 112, "r(y,x₂) = 0.938", 12.5, "middle", INK, weight="bold", rot=22)
    f.text(390, 182, "r(x₁,x₂) = 0.821", 12.5, "middle", INK, weight="bold")
    f.rect(120, 232, 250, 44, ACC_L, ACC, 1.4, rx=6); f.text(245, 250, "partial r(y,x₁ | x₂) = 0.869", 13, weight="bold", fill=ACC); f.text(245, 267, "x₂ held fixed", 11, fill=INK)
    f.rect(410, 232, 250, 44, GREEN_L, GREEN, 1.4, rx=6); f.text(535, 250, "partial r(y,x₂ | x₁) = 0.859", 13, weight="bold", fill=GREEN); f.text(535, 267, "x₁ held fixed", 11, fill=INK)
    f.text(390, 150, "multiple R(y | x₁,x₂) = 0.985", 13, weight="bold", fill=WARM)
    f.save()


# ================================================================== 7. model and assumptions
def slr_model():
    f = Fig("slr_model", 780, 318, "The simple linear regression model: a straight mean line with normal errors of constant spread around it")
    a = Ax(70, 30, 640, 215, (0, 14), (35, 105)); a.frame(f, xt=[0, 2, 4, 6, 8, 10, 12, 14], yt=[40, 60, 80, 100], xl="x", yl="y")
    seg(f, a, 0, 43.125, 14, 43.125 + 3.5 * 14, ACC, 3)
    sig = 3.0
    for x0 in (3, 7, 11):
        m = 43.125 + 3.5 * x0; ys = np.linspace(m - 3.2 * sig, m + 3.2 * sig, 60); sc = 1.35 / stats.norm.pdf(0, 0, sig)
        pts = [(a.px(x0 + sc * stats.norm.pdf(v, m, sig) * 0.5 / 1.0 * 1.0), a.py(v)) for v in ys]
        f.poly([(a.px(x0), a.py(ys[0]))] + pts + [(a.px(x0), a.py(ys[-1]))], WARM, WARM, 1.6, 0.25, True); f.line(a.px(x0), a.py(m - 3.2 * sig), a.px(x0), a.py(m + 3.2 * sig), WARM, 1.4)
        f.circle(a.px(x0), a.py(m), 4, ACC, ACC)
    f.text(a.px(1.0), a.py(100), "E[y | x] = β₀ + β₁x", 13, "start", ACC, weight="bold")
    f.text(a.px(1.0), a.py(93), "each orange curve: N(0, σ²) errors, same σ at every x", 12, "start", WARM)
    f.text(390, 308, "Four assumptions: linear mean, independent errors, constant variance σ², normal errors. Diagnostics (Section 4) test each.", 12, fill=MUTE)
    f.save()


# ================================================================== 8. the fitted line and residuals
def ols_fit():
    f = Fig("ols_fit", 700, 340, "Least-squares line through the study-hours data with vertical residuals")
    a = Ax(60, 30, 590, 240, (0, 14), (40, 100)); a.frame(f, xt=[0, 2, 4, 6, 8, 10, 12, 14], yt=[40, 50, 60, 70, 80, 90, 100], xl="study hours  x", yl="marks  y")
    seg(f, a, 0.5, B0 + B1 * .5, 13.5, B0 + B1 * 13.5, ACC, 3)
    for x, y in zip(X_A, Y_A):
        yh = B0 + B1 * x; f.line(a.px(x), a.py(y), a.px(x), a.py(yh), WARM, 2.2)
    dots(f, a, X_A, Y_A, INK, 4.6)
    f.circle(a.px(7), a.py(67.625), 7, "none", GREEN, 2.4); f.text(a.px(7) + 10, a.py(67.625) + 20, "(x̄, ȳ) = (7, 67.6): the line always passes here", 11.5, "start", GREEN, weight="bold")
    f.text(a.px(9) + 7, a.py(70) + 14, "e = −4.6", 11.5, "start", WARM, weight="bold"); f.text(a.px(2) - 8, a.py(52) + 4, "e = +1.9", 11.5, "end", WARM, weight="bold")
    f.text(a.px(0.8), a.py(98), "ŷ = 43.125 + 3.5x", 14, "start", ACC, weight="bold")
    f.text(350, 332, "Least squares makes the sum of the squared orange segments as small as possible: Σe² = 54.9.", 12, fill=MUTE)
    f.save()


# ================================================================== 9. SSE curve
def sse_curve():
    f = Fig("sse_curve", 640, 280, "Sum of squared errors as a function of the slope: a parabola with its minimum at 3.5")
    Sxx, Syy, Sxy = 92., 1181.875, 322.
    sse = lambda b: Syy - 2 * b * Sxy + b * b * Sxx
    a = Ax(70, 30, 520, 180, (1, 6), (0, 700)); a.frame(f, xt=[1, 2, 3, 3.5, 4, 5, 6], yt=[0, 200, 400, 600], xl="trial slope b₁ (intercept re-chosen each time)", yl="SSE", grid=True)
    f.poly([(a.px(b), a.py(min(sse(b), 700))) for b in np.linspace(1, 6, 200)], stroke=ACC, sw=2.8)
    f.circle(a.px(3.5), a.py(sse(3.5)), 5.5, WARM, WARM); f.text(a.px(3.5), a.py(440), "minimum: b₁ = 3.5, SSE = 54.9", 12.5, "middle", WARM, weight="bold"); f.line(a.px(3.5), a.py(410), a.px(3.5), a.py(sse(3.5)) - 8, WARM, 1.2)
    f.circle(a.px(2), a.py(sse(2)), 4, ACC, ACC); f.text(a.px(2) + 8, a.py(sse(2)) - 4, f"b₁=2: SSE {sse(2):.0f}", 11.5, "start", ACC)
    f.circle(a.px(5), a.py(sse(5)), 4, ACC, ACC); f.text(a.px(5) - 8, a.py(sse(5)) - 4, f"b₁=5: SSE {sse(5):.0f}", 11.5, "end", ACC)
    f.text(320, 270, "SSE(b₁) = Syy − 2b₁Sxy + b₁²Sxx. Setting the derivative −2Sxy + 2b₁Sxx to zero gives b₁ = Sxy/Sxx = 322/92.", 12, fill=MUTE)
    f.save()


# ================================================================== 10. ANOVA decomposition
def anova_decomp():
    f = Fig("anova_decomp", 780, 300, "Splitting total variation into explained and unexplained parts, for one point and for all points")
    a = Ax(50, 40, 330, 190, (0, 14), (45, 95)); plain_axes(f, a, "x", "y")
    seg(f, a, 0.5, 67.625, 13.5, 67.625, MUTE, 1.6, "5 3"); seg(f, a, 0.5, B0 + B1 * .5, 13.5, B0 + B1 * 13.5, ACC, 2.6)
    dots(f, a, X_A, Y_A, INK, 3.6)
    xp, yp = 9, 70; yh = B0 + B1 * xp
    f.circle(a.px(xp), a.py(yp), 6, "none", WARM, 2.2)
    f.line(a.px(xp + .35), a.py(67.625), a.px(xp + .35), a.py(yh), GREEN, 3); f.text(a.px(xp + .75), a.py((67.625 + yh) / 2) + 4, "explained 7.0", 11.5, "start", GREEN, weight="bold")
    f.line(a.px(xp - .35), a.py(yh), a.px(xp - .35), a.py(yp), WARM, 3); f.text(a.px(xp - .75), a.py(yp) + 22, "residual −4.6", 11.5, "end", WARM, weight="bold")
    f.text(a.px(0.8), a.py(70), "ȳ", 12, "start", MUTE); f.text(a.px(8.6), a.py(52), "fitted line", 12, "start", ACC, weight="bold")
    f.text(a.x0 + a.w / 2, 26, "one point: y − ȳ = (ŷ − ȳ) + (y − ŷ)", 12.5, weight="bold")
    f.text(a.x0 + a.w / 2, 262, "2.4 = 7.0 + (−4.6)", 12.5, fill=INK)
    # right: bars
    x0, w = 430, 320; tot = 1181.875; ssr = 1127.0; sse = 54.875
    f.text(x0 + w / 2, 26, "all points: SST = SSR + SSE", 12.5, weight="bold")
    f.rect(x0, 60, w, 34, "none", INK, 1.4); f.text(x0 + w / 2, 83, "SST = 1181.9   total variation", 12.5, weight="bold")
    f.rect(x0, 120, w * ssr / tot, 34, GREEN_L, GREEN, 1.6); f.rect(x0 + w * ssr / tot, 120, w * sse / tot, 34, WARM_L, WARM, 1.6)
    f.text(x0 + w * ssr / tot / 2, 142, "SSR = 1127.0 explained", 12, fill=GREEN, weight="bold"); f.text(x0 + w * (ssr / tot + .5 * sse / tot), 175, "SSE = 54.9", 12, fill=WARM, weight="bold")
    f.line(x0 + w * (ssr / tot + .5 * sse / tot), 156, x0 + w * (ssr / tot + .5 * sse / tot), 164, WARM, 1.2)
    f.text(x0 + w / 2, 214, "R² = SSR/SST = 1127.0 / 1181.9 = 0.954", 14, weight="bold", fill=INK)
    f.text(x0 + w / 2, 236, "95.4% of the variation in marks is accounted for by hours", 12, fill=INK)
    f.text(390, 292, "The decomposition works because the residuals are uncorrelated with the fitted values (a property of least squares).", 12, fill=MUTE)
    f.save()


# ================================================================== 11. CI and PI bands
def bands():
    f = Fig("bands", 740, 362, "Confidence band for the mean response and wider prediction band for a new observation")
    n = 8; Sxx = 92.; s = math.sqrt(54.875 / 6); tc = stats.t.isf(.025, 6)
    a = Ax(60, 30, 650, 255, (0, 16), (30, 115)); a.frame(f, xt=[0, 2, 4, 6, 8, 10, 12, 14, 16], yt=[40, 60, 80, 100], xl="study hours  x", yl="marks  y")
    xs = np.linspace(0, 16, 120); fh = B0 + B1 * xs; h = 1 / n + (xs - 7)**2 / Sxx
    ci = tc * s * np.sqrt(h); pi = tc * s * np.sqrt(1 + h)
    f.poly([(a.px(x), a.py(v)) for x, v in zip(xs, fh + pi)] + [(a.px(x), a.py(v)) for x, v in zip(xs[::-1], (fh - pi)[::-1])], PURP, PURP, 0, 0.12, True)
    f.poly([(a.px(x), a.py(v)) for x, v in zip(xs, fh + ci)] + [(a.px(x), a.py(v)) for x, v in zip(xs[::-1], (fh - ci)[::-1])], ACC, ACC, 0, 0.25, True)
    for arr_, col, dsh in ((fh + pi, PURP, "5 3"), (fh - pi, PURP, "5 3")):
        f.poly([(a.px(x), a.py(v)) for x, v in zip(xs, arr_)], stroke=col, sw=1.6)
    seg(f, a, 0, B0, 16, B0 + B1 * 16, ACC, 2.6); dots(f, a, X_A, Y_A, INK, 4.2)
    f.line(a.px(12), a.y0, a.px(12), a.y0 + a.h, MUTE, 1.2, dash="4 3"); f.text(a.px(12) + 4, a.y0 + 12, "data stop at 12", 11, "start", MUTE, italic=True)
    f.text(a.px(0.6), a.py(110), "dark blue: 95% CI for the average mark at each x", 12, "start", ACC, weight="bold"); f.text(a.px(0.6), a.py(103), "purple: 95% prediction interval for one new student", 12, "start", PURP, weight="bold")
    f.text(a.px(7), a.py(88), "x₀=7: CI 65.0 to 70.2, PI 59.8 to 75.5", 11.5, "middle", INK)
    f.line(a.px(7), a.py(86), a.px(7), a.py(75.8), INK, 1, dash="2 3")
    f.text(380, 352, "Both bands are narrowest at x̄ = 7 and fan out toward the ends; beyond the data (x > 12) the line is an extrapolation.", 12, fill=MUTE)
    f.save()


# ================================================================== 12. partial effects
def partial_effect():
    f = Fig("partial_effect", 740, 320, "Advertising and sales: the fitted lines within each salesperson level are flatter than the simple regression line")
    a = Ax(60, 30, 650, 235, (1, 15), (30, 105)); a.frame(f, xt=[2, 4, 6, 8, 10, 12, 14], yt=[40, 60, 80, 100], xl="advertising spend  x₁", yl="sales  y")
    b = np.linalg.solve(np.c_[np.ones(12), X1, X2].T @ np.c_[np.ones(12), X1, X2], np.c_[np.ones(12), X1, X2].T @ Y_C)
    sl, ic = fit(X1, Y_C); seg(f, a, 1.5, ic + sl * 1.5, 14.5, ic + sl * 14.5, MUTE, 2.2, "6 4")
    for lvl, col in ((3, ACC), (5, GREEN), (7, PURP)):
        seg(f, a, 2, b[0] + b[1] * 2 + b[2] * lvl, 14.5, b[0] + b[1] * 14.5 + b[2] * lvl, col, 2.6)
    for x1, x2, y in zip(X1, X2, Y_C):
        col = ACC if x2 <= 4 else (GREEN if x2 <= 6 else PURP); f.circle(a.px(x1), a.py(y), 4.6, col, col, 1, 0.85)
    f.text(a.px(1.3), a.py(101), "dashed grey: simple slope 4.42 (mixes the effect of x₂ in)", 12, "start", MUTE, weight="bold")
    f.text(a.px(1.3), a.py(94), "solid: multiple-regression slope 2.48, same for every x₂", 12, "start", INK, weight="bold")
    for i, (col, t) in enumerate(((ACC, "x₂ = 2 to 4 (lines drawn at 3)"), (GREEN, "x₂ = 5 to 6 (drawn at 5)"), (PURP, "x₂ = 7 to 8 (drawn at 7)"))):
        f.circle(a.px(11.3), a.py(55) + i * 17 - 8, 4.5, col, col); f.text(a.px(11.3) + 10, a.py(55) + i * 17 - 4, t, 11.5, "start", INK)
    f.text(370, 312, "Heavy-advertising stores also have more salespeople, so the simple slope over-credits advertising.", 12, fill=MUTE)
    f.save()


# ================================================================== 13. added-variable plot
def added_variable():
    f = Fig("added_variable", 640, 300, "Added-variable plot: residuals of y after x2 against residuals of x1 after x2, slope equals the multiple-regression coefficient")
    def resid(a_, b_): c = np.polyfit(b_, a_, 1); return a_ - np.polyval(c, b_)
    rx, ry = resid(X1, X2), resid(Y_C, X2); sl = np.polyfit(rx, ry, 1)[0]
    a = Ax(70, 30, 520, 200, (-4.2, 4.2), (-11, 11)); a.frame(f, xt=[-4, -2, 0, 2, 4], yt=[-10, -5, 0, 5, 10], xl="x₁ with the effect of x₂ removed", yl="y with x₂ removed", grid=True)
    seg(f, a, -4, -4 * sl, 4, 4 * sl, WARM, 2.8); dots(f, a, rx, ry, ACC, 5)
    f.text(a.px(-4), a.py(10), f"slope = {sl:.3f} = b₁ in ŷ = 20.6 + 2.479x₁ + 4.877x₂", 12.5, "start", WARM, weight="bold")
    f.text(320, 288, "This is exactly what 'holding x₂ fixed' means: compare stores that are alike in salespeople.", 12, fill=MUTE)
    f.save()


# ================================================================== 14. R2 vs adjusted R2
def adjr2():
    f = Fig("adjr2", 640, 300, "R squared always rises when noise predictors are added; adjusted R squared does not")
    rng = np.random.default_rng(5); K = 6; Rs = np.zeros(K + 1); As = np.zeros(K + 1); NS = 3000; nc = 12; SST = ((Y_C - Y_C.mean())**2).sum()
    for _ in range(NS):
        base = np.c_[np.ones(nc), X1, X2]
        for j in range(K + 1):
            if j: base = np.c_[base, rng.normal(0, 1, nc)]
            bb = np.linalg.lstsq(base, Y_C, rcond=None)[0]; sse = ((Y_C - base @ bb)**2).sum(); kk = base.shape[1] - 1
            Rs[j] += 1 - sse / SST; As[j] += 1 - (sse / (nc - kk - 1)) / (SST / (nc - 1))
    Rs /= NS; As /= NS
    a = Ax(80, 30, 500, 190, (-0.4, 6.4), (0.955, 0.995)); a.frame(f, xt=list(range(7)), yt=[0.96, 0.97, 0.98, 0.99], xl="number of pure-noise predictors added to (x₁, x₂)", yl="fit", yfmt=lambda v: f"{v:.2f}", grid=True)
    f.poly([(a.px(j), a.py(Rs[j])) for j in range(K + 1)], stroke=WARM, sw=2.8); f.poly([(a.px(j), a.py(As[j])) for j in range(K + 1)], stroke=ACC, sw=2.8)
    for j in range(K + 1):
        f.circle(a.px(j), a.py(Rs[j]), 4, WARM, WARM); f.circle(a.px(j), a.py(As[j]), 4, ACC, ACC)
    f.text(a.px(6.3), a.py(Rs[K]) - 8, f"R² = {Rs[K]:.3f}", 12.5, "end", WARM, weight="bold"); f.text(a.px(6.3), a.py(As[K]) + 18, f"adjusted R² = {As[K]:.3f}", 12.5, "end", ACC, weight="bold")
    f.text(a.px(0) + 6, a.py(Rs[0]) - 8, "0.971", 11.5, "start", WARM); f.text(a.px(0) + 6, a.py(As[0]) + 16, "0.964", 11.5, "start", ACC)
    f.text(320, 290, "Average of 3,000 random noise-column sets, n = 12: R² only rises, adjusted R² stays flat.", 12, fill=MUTE)
    f.save()


# ================================================================== 15. residual plots gallery
def resid_gallery():
    f = Fig("resid_gallery", 780, 430, "Four residual-versus-fitted plots: healthy, curved, funnel-shaped and with an outlier")
    rng = np.random.default_rng(31); n = 50; x = np.sort(rng.uniform(1, 10, n))
    ys = [3 + 2 * x + rng.normal(0, 1.5, n), 3 + 2 * x - 0.35 * (x - 5.5)**2 * 2 + rng.normal(0, 0.8, n), 3 + 2 * x + rng.normal(0, 1, n) * (0.25 + 0.45 * x), 3 + 2 * x + rng.normal(0, 1.3, n)]
    ys[3][30] += 9
    ttl = [("healthy: random scatter", GREEN), ("curved: linearity fails", PURP), ("funnel: variance grows", WARM), ("outlier: one big residual", ACC)]
    for i, y in enumerate(ys):
        sl, ic = fit(x, y); fh = ic + sl * x; e = y - fh; c, rw = i % 2, i // 2
        a = Ax(55 + c * 385, 38 + rw * 195, 300, 125, (fh.min() - 1, fh.max() + 1), (-8, 8))
        plain_axes(f, a, "fitted value" if rw else "", "residual" if c == 0 else "")
        f.line(a.x0, a.py(0), a.x0 + a.w, a.py(0), MUTE, 1.3, dash="5 3"); dots(f, a, fh, np.clip(e, -7.6, 7.6), ttl[i][1], 3.4, 0.8)
        f.text(a.x0 + a.w / 2, a.y0 - 12, ttl[i][0], 12.5, weight="bold", fill=ttl[i][1])
    f.text(390, 420, "A good model leaves residuals with no pattern. A curve means add a term or transform; a funnel means non-constant variance.", 12, fill=MUTE)
    f.save()


# ================================================================== 16. QQ plots
def qq():
    f = Fig("qq", 780, 290, "Normal Q-Q plots: residuals from a normal sample and from a right-skewed sample")
    rng = np.random.default_rng(41); n = 30
    sets = [("roughly normal residuals", rng.normal(0, 1, n), GREEN), ("right-skewed residuals", rng.exponential(1, n) - 1, WARM)]
    for i, (ttl, e, col) in enumerate(sets):
        e = np.sort(e); q = stats.norm.ppf((np.arange(1, n + 1) - .5) / n)
        a = Ax(60 + i * 385, 40, 290, 180, (-2.5, 2.5), (-3, 4.2)); a.frame(f, xt=[-2, -1, 0, 1, 2], yt=[-2, 0, 2, 4], xl="theoretical normal quantile", yl="sample residual" if i == 0 else "")
        q1, q3 = np.percentile(e, [25, 75]); z1, z3 = stats.norm.ppf([.25, .75]); sl = (q3 - q1) / (z3 - z1); ic = q1 - sl * z1
        seg(f, a, -2.4, ic + sl * -2.4, 2.4, ic + sl * 2.4, MUTE, 1.6, "5 3"); dots(f, a, q, e, col, 3.8)
        f.text(a.x0 + a.w / 2, 26, ttl, 13, weight="bold", fill=col)
    f.text(390, 278, "Points hugging the line: normal errors. A bend away from it (here the upper tail curls up): skewness.", 12, fill=MUTE)
    f.save()


# ================================================================== 17. Durbin-Watson
def dw():
    f = Fig("dw", 780, 312, "Residuals in time order: independent errors (Durbin-Watson near 2) versus positively autocorrelated errors (well below 2)")
    rng = np.random.default_rng(7); T = 20; t = np.arange(1, T + 1.); u = np.zeros(T)
    for i in range(1, T): u[i] = 0.8 * u[i - 1] + rng.normal(0, 1)
    y1 = 10 + 2 * t + 3 * u; l1 = stats.linregress(t, y1); e1 = y1 - (l1.intercept + l1.slope * t)
    y2 = 10 + 2 * t + rng.normal(0, 3, T); l2 = stats.linregress(t, y2); e2 = y2 - (l2.intercept + l2.slope * t)
    for i, (e, ttl, col) in enumerate(((e2, "independent errors", GREEN), (e1, "autocorrelated errors", WARM))):
        d = (np.diff(e)**2).sum() / (e**2).sum()
        a = Ax(60 + i * 385, 40, 290, 160, (0, 21), (-8, 8)); a.frame(f, xt=[0, 5, 10, 15, 20], yt=[-5, 0, 5], xl="time order", yl="residual" if i == 0 else "")
        f.line(a.x0, a.py(0), a.x0 + a.w, a.py(0), MUTE, 1.2, dash="5 3"); f.poly([(a.px(tt), a.py(v)) for tt, v in zip(t, e)], stroke=col, sw=1.8); dots(f, a, t, e, col, 3.6)
        f.text(a.x0 + a.w / 2, 26, ttl, 13, weight="bold", fill=col); f.text(a.x0 + a.w / 2, 256, f"Durbin-Watson d = {d:.2f}", 12.5, weight="bold", fill=INK)
    f.text(390, 300, "Runs of same-sign residuals (right) mean neighbours resemble each other; usual standard errors are then too small.", 12, fill=MUTE)
    f.save()


# ================================================================== 18. three unusual points
def influence_types():
    f = Fig("influence_types", 780, 300, "Three kinds of unusual point added to the study-hours data: only the one far in x and off the line changes the fit")
    cases = [("A: outlier in y, middle x", (7., 85.), WARM), ("B: far in x, on the line", (25., B0 + B1 * 25), GREEN), ("C: far in x, off the line", (25., 40.), PURP)]
    for i, (ttl, (xp, yp), col) in enumerate(cases):
        a = Ax(40 + i * 255, 40, 210, 150, (0, 28), (30, 140)); plain_axes(f, a, "x", "y" if i == 0 else "")
        xx = np.append(X_A, xp); yy = np.append(Y_A, yp); sl, ic = fit(xx, yy)
        seg(f, a, 0, B0, 28, B0 + B1 * 28, MUTE, 1.8, "5 3"); seg(f, a, 0, ic, 28, ic + sl * 28, col, 2.6)
        dots(f, a, X_A, Y_A, INK, 3.6); f.circle(a.px(xp), a.py(yp), 6, col, col)
        nn = len(xx); XX = np.c_[np.ones(nn), xx]; H = np.diag(XX @ np.linalg.inv(XX.T @ XX) @ XX.T); ee = yy - (ic + sl * xx); s2 = (ee**2).sum() / (nn - 2); cd = ee**2 / (2 * s2) * H / (1 - H)**2
        f.text(a.x0 + a.w / 2, 26, ttl, 12.5, weight="bold", fill=col)
        f.text(a.x0 + a.w / 2, 222, f"slope {sl:.2f}   leverage {H[-1]:.2f}", 12, fill=INK); f.text(a.x0 + a.w / 2, 240, f"Cook's D = {cd[-1]:.2f}" if cd[-1] > 1e-3 else "Cook's D ≈ 0", 12.5, weight="bold", fill=col)
    f.text(390, 280, "Grey dashed: original line. Colour: refitted with the extra point. High leverage matters only if the point breaks the trend.", 11.5, fill=MUTE)
    f.save()


# ================================================================== 19. Cook's distance bars
def cook_bars():
    f = Fig("cook_bars", 640, 270, "Cook's distance for the nine points of case C: one point dominates")
    xx = np.append(X_A, 25.); yy = np.append(Y_A, 40.); nn = 9; XX = np.c_[np.ones(nn), xx]; H = np.diag(XX @ np.linalg.inv(XX.T @ XX) @ XX.T)
    sl, ic = fit(xx, yy); ee = yy - (ic + sl * xx); s2 = (ee**2).sum() / (nn - 2); cd = ee**2 / (2 * s2) * H / (1 - H)**2
    a = Ax(70, 30, 520, 170, (0.4, 9.6), (0, 14)); a.frame(f, xt=list(range(1, 10)), yt=[0, 4, 8, 12], xl="observation number", yl="Cook's D", grid=True)
    for i, v in enumerate(cd):
        col = WARM if v > 1 else ACC; f.rect(a.px(i + 1 - .33), a.py(v), a.px(i + 1 + .33) - a.px(i + 1 - .33), a.py(0) - a.py(v), col, col, 1, op=0.7)
        f.text(a.px(i + 1), a.py(v) - 5, f"{v:.2f}", 11, fill=col, weight="bold")
    f.line(a.px(.4), a.py(4 / 9), a.px(9.6), a.py(4 / 9), MUTE, 1.3, dash="5 3"); f.text(a.px(0.5), a.py(4 / 9) - 22, "dashed: rule of thumb 4/n = 0.44", 11, "start", MUTE)
    f.text(320, 255, "Point 9 (x = 25, y = 40) has D = 12.4, about 60 times the next largest (0.21).", 11.5, fill=MUTE)
    f.save()


# ================================================================== 20. multicollinearity
def collinear():
    f = Fig("collinear", 780, 300, "Collinear predictors: scatter of x1 against x2 and x3, and the standard errors of the coefficients in each model")
    x1, x2 = X1, X2; x3 = x1 + np.array([0.3, -0.4, 0.2, -0.1, 0.5, -0.3, 0.1, 0.4, -0.5, 0.2, -0.2, 0.1])
    for i, (xx, nm, col) in enumerate(((x2, "x₂ (salespeople)", ACC), (x3, "x₃ = x₁ + tiny noise", WARM))):
        a = Ax(50 + i * 190, 50, 150, 125, (0, 15), (0, 15)); plain_axes(f, a, "x₁", nm if False else "")
        dots(f, a, x1, xx, col, 3.6); f.text(a.x0 + a.w / 2, 36, nm, 12, weight="bold", fill=col)
        r = np.corrcoef(x1, xx)[0, 1]; f.text(a.x0 + a.w / 2, 208, f"r = {r:.3f},  VIF = {1 / (1 - r**2):.1f}", 12.5, weight="bold", fill=col)
    b = Ax(470, 50, 270, 125, (0, 3), (0, 7)); b.frame(f, xt=[], yt=[0, 2, 4, 6], yl="standard error")
    f.text(b.x0 + b.w / 2, 36, "standard errors of the two slopes", 12.5, weight="bold")
    vals = [(0.5, 0.470, ACC), (1.0, 0.968, ACC), (1.9, 5.812, WARM), (2.4, 5.868, WARM)]
    for xp, v, col in vals:
        f.rect(b.px(xp) - 14, b.py(v), 28, b.py(0) - b.py(v), col, col, 1, op=0.7); f.text(b.px(xp), b.py(v) - 5, f"{v:.2f}", 11.5, fill=col, weight="bold")
    f.text(b.px(.75), b.py(0) + 15, "(x₁, x₂)", 11.5, fill=ACC); f.text(b.px(2.15), b.py(0) + 15, "(x₁, x₃)", 11.5, fill=WARM)
    f.text(b.x0 + b.w / 2, 208, "same data y, same R² ≈ 0.89 to 0.97", 12, fill=INK)
    f.text(390, 270, "x₃ nearly duplicates x₁, so the model cannot say which one earns the credit: slopes are fitted, but with standard errors over ten times larger.", 11.5, fill=MUTE)
    f.save()


# ================================================================== 21. validation curve
def validation():
    f = Fig("validation", 780, 320, "Training, test and cross-validation error against polynomial degree; and three fitted curves")
    rng = np.random.default_rng(11); true = lambda t: 2 + 1.5 * t - 0.12 * t**2
    xv = np.sort(rng.uniform(0, 10, 30)); yv = true(xv) + rng.normal(0, 1.5, 30); xt = rng.uniform(0, 10, 200); yt = true(xt) + rng.normal(0, 1.5, 200)
    tr, te, cv = [], [], []
    for dg in range(1, 9):
        c = np.polyfit(xv, yv, dg); tr.append(math.sqrt(((yv - np.polyval(c, xv))**2).mean())); te.append(math.sqrt(((yt - np.polyval(c, xt))**2).mean()))
        idx = np.random.default_rng(3).permutation(30); folds = np.array_split(idx, 5); errs = []
        for fo in folds:
            m = np.ones(30, bool); m[fo] = False; cc = np.polyfit(xv[m], yv[m], dg); errs.append(((yv[fo] - np.polyval(cc, xv[fo]))**2).sum())
        cv.append(math.sqrt(sum(errs) / 30))
    a = Ax(60, 40, 300, 190, (0.5, 8.5), (1.0, 3.4)); a.frame(f, xt=list(range(1, 9)), yt=[1.0, 1.5, 2.0, 2.5, 3.0], xl="polynomial degree", yl="RMSE", grid=True)
    for arr_, col in ((tr, GREEN), (te, ACC), (cv, WARM)):
        f.poly([(a.px(d + 1), a.py(min(v, 3.4))) for d, v in enumerate(arr_)], stroke=col, sw=2.6)
        for d, v in enumerate(arr_): f.circle(a.px(d + 1), a.py(min(v, 3.4)), 3.5, col, col)
    f.circle(a.px(2), a.py(cv[1]), 8, "none", INK, 2)
    f.text(a.x0 + a.w / 2, 26, "error against complexity", 13, weight="bold")
    for i, (col, t) in enumerate(((GREEN, "training"), (ACC, "new test data (200 points)"), (WARM, "5-fold cross-validation"))):
        f.line(a.x0 + 120, a.y0 + 8 + i * 16, a.x0 + 140, a.y0 + 8 + i * 16, col, 3); f.text(a.x0 + 146, a.y0 + 12 + i * 16, t, 11.5, "start", INK)
    b = Ax(440, 40, 300, 190, (0, 10), (-2, 14)); b.frame(f, xt=[0, 2, 4, 6, 8, 10], yt=[0, 5, 10], xl="x", yl="y"); dots(f, b, xv, yv, MUTE, 3.4, 0.9)
    xs = np.linspace(0, 10, 200)
    for dg, col in ((1, GREEN), (2, ACC), (8, WARM)):
        c = np.polyfit(xv, yv, dg); f.poly([(b.px(x), b.py(min(max(v, -2), 14))) for x, v in zip(xs, np.polyval(c, xs))], stroke=col, sw=2.4)
    f.text(b.x0 + b.w / 2, 26, "degree 1, 2 and 8 fits to the 30 points", 13, weight="bold")
    for i, (col, t) in enumerate(((GREEN, "degree 1: too stiff"), (ACC, "degree 2: about right"), (WARM, "degree 8: chases noise"))):
        f.line(b.x0 + 150, b.y0 + b.h - 50 + i * 14, b.x0 + 170, b.y0 + b.h - 50 + i * 14, col, 3); f.text(b.x0 + 176, b.y0 + b.h - 46 + i * 14, t, 11, "start", INK)
    f.text(390, 292, "Training error only falls as the model grows; error on unseen data bottoms out and cross-validation (circled) finds the right size.", 12, fill=MUTE)
    f.text(390, 310, "Illustration with simulated data: true curve is a quadratic plus noise (σ = 1.5).", 11, fill=MUTE, italic=True)
    f.save()


# ================================================================== 22. k-fold
def kfold():
    f = Fig("kfold", 780, 250, "Five-fold cross-validation: each fifth of the data takes one turn as the validation set")
    for r in range(5):
        y = 40 + r * 36
        f.text(70, y + 18, f"round {r + 1}", 12, "end", INK)
        for c in range(5):
            val = (c == r)
            f.rect(90 + c * 120, y, 114, 28, WARM_L if val else ACC_L, WARM if val else ACC, 1.6, rx=4); f.text(90 + c * 120 + 57, y + 19, "validate" if val else "train", 12, fill=WARM if val else ACC, weight="bold" if val else "normal")
    f.text(390, 24, "data split into 5 folds", 13, weight="bold")
    f.text(390, 238, "CV error = average of the five validation errors; every observation is predicted once by a model that never saw it.", 12, fill=MUTE)
    f.save()


# ================================================================== 23. workflow
def workflow():
    f = Fig("workflow", 780, 230, "Regression workflow: fit, check assumptions, check influence, validate, then use")
    xs = [8, 160, 312, 464, 616]
    items = [("1. Plot", "scatter, r", ACC, ACC_L), ("2. Fit", "least squares", ACC, ACC_L), ("3. Residuals", "pattern? spread?", PURP, PURP_L), ("4. Influence", "leverage, Cook's D", WARM, WARM_L), ("5. Validate", "held-out error", GREEN, GREEN_L)]
    for x, (t, s_, c, cl) in zip(xs, items):
        box(f, x, 40, 150 - 14, 64, t, s_, c, cl)
    for i in range(4):
        arrow(f, xs[i] + 138, 72, xs[i + 1] - 2, 72)
    f.line(700, 108, 700, 150, MUTE, 1.4); f.line(700, 150, 80, 150, MUTE, 1.4); f.line(80, 150, 80, 110, MUTE, 1.4, arrow="end")
    f.text(390, 168, "problem found? transform, add or drop a term, remove a data-entry error, collect more data, then loop back", 12, fill=INK, italic=True)
    f.text(390, 210, "Only after the loop settles do the p-values, intervals and predictions deserve trust.", 12, fill=MUTE)
    f.save()


FIGS = [corr_gallery, quadrants, anscombe, spearman_ranks, spearman_outlier, partial_diagram, slr_model, ols_fit, sse_curve, anova_decomp, bands,
        partial_effect, added_variable, adjr2, resid_gallery, qq, dw, influence_types, cook_bars, collinear, validation, kfold, workflow]

if __name__ == "__main__":
    for fn in FIGS:
        fn()
    print("wrote", len(FIGS), "figures to", mf.OUT)
