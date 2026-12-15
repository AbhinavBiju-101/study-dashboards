"""Generate the Module 5 SVG diagrams into templates/m5/fig/*.svg (data identical to check_numbers_m5.py).
Re-run:  python scripts/make_figures_m5.py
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
mf.OUT = os.path.join(ROOT, "templates", "m5", "fig")
os.makedirs(mf.OUT, exist_ok=True)

G = {"A": [20, 23, 19, 24, 21], "B": [24, 27, 22, 26, 25], "C": [21, 25, 23, 26, 22], "D": [27, 29, 24, 30, 26]}
GC = {"A": (ACC, ACC_L), "B": (WARM, WARM_L), "C": (GREEN, GREEN_L), "D": (PURP, PURP_L)}
GM = np.mean([v for g in G.values() for v in g])
RBD = np.array([[10, 13, 13, 18], [16, 19, 21, 24], [20, 27, 26, 27], [13, 18, 17, 23], [21, 21, 21, 26]], float)
TW = np.array([[[22, 19, 18], [24, 26, 26], [29, 29, 27]], [[22, 21, 22], [29, 28, 33], [40, 41, 43]]], float)
LS = [[0, 1, 2, 3], [1, 2, 3, 0], [2, 3, 0, 1], [3, 0, 1, 2]]
LZ = [[21, 25, 30, 29], [28, 31, 40, 25], [33, 39, 34, 32], [42, 33, 40, 40]]
TCOL = [(ACC, ACC_L), (WARM, WARM_L), (GREEN, GREEN_L), (PURP, PURP_L)]


def box(f, x, y, w, h, t, sub, c, cl, ts=13.5):
    f.rect(x, y, w, h, cl, c, 1.6, rx=8)
    f.text(x + w / 2, y + (h / 2 - 2 if sub else h / 2 + 5), t, ts, weight="bold", fill=c)
    if sub:
        f.text(x + w / 2, y + h / 2 + 15, sub, 11.5, fill=INK)


def arrow(f, x1, y1, x2, y2):
    f.line(x1, y1, x2, y2, INK, 1.6, arrow="end")


def cap(f, w, h, s):
    f.text(w / 2, h - 10, s, 12, fill=MUTE)


# 1 ---------------------------------------------------------------- principles
def principles():
    f = Fig("principles", 780, 250, "Three principles of experimental design: randomisation, replication, blocking")
    items = [("Randomisation", "chance picks each unit's treatment", "protects against hidden bias", ACC, ACC_L),
             ("Replication", "each treatment on several units", "lets us estimate the error variance", WARM, WARM_L),
             ("Blocking", "compare like with like, then combine", "removes a known source of variation", GREEN, GREEN_L)]
    for i, (t, s1, s2, c, cl) in enumerate(items):
        x = 14 + i * 256
        f.rect(x, 30, 240, 150, cl, c, 1.6, rx=10)
        f.text(x + 120, 62, t, 16, weight="bold", fill=c)
        f.text(x + 120, 96, s1, 11.5, fill=INK); f.text(x + 120, 140, s2, 12, fill=c, weight="bold")
    cap(f, 780, 250, "A design is good when the error it leaves is honest (randomised), measurable (replicated) and small (blocked).")
    f.save()


# 2 ---------------------------------------------------------------- familywise error
def familywise():
    f = Fig("familywise", 700, 330, "Probability of at least one false positive grows with the number of comparisons")
    ks = [2, 3, 4, 5, 6, 10]
    a = Ax(70, 30, 580, 220, (1.5, 10.5), (0, 1)); a.frame(f, xt=[2, 3, 4, 5, 6, 7, 8, 9, 10], yt=[0, .2, .4, .6, .8, 1], xl="number of groups k", yl="familywise error rate", grid=True)
    xs = np.linspace(2, 10, 60); ys = [1 - .95 ** (k * (k - 1) / 2) for k in xs]
    f.poly([(a.px(x), a.py(y)) for x, y in zip(xs, ys)], stroke=WARM, sw=2.4)
    f.line(a.x0, a.py(.05), a.x0 + a.w, a.py(.05), GREEN, 1.6, "6 4"); f.text(a.x0 + a.w - 4, a.py(.05) - 6, "intended level 0.05", 12, "end", GREEN, weight="bold")
    for k in ks:
        m = k * (k - 1) / 2; v = 1 - .95 ** m
        f.circle(a.px(k), a.py(v), 5, WARM, WARM)
        f.text(a.px(k) - 6, a.py(v) - 9, f"{v:.2f}", 11.5, "end", WARM, weight="bold")
    cap(f, 700, 330, "All pairwise t-tests at 0.05 (treated as independent): k = 4 groups means 6 tests and about a 26% chance of a false alarm.")
    f.save()


# 3 ---------------------------------------------------------------- CRD layout
def crd_layout():
    f = Fig("crd_layout", 700, 270, "Completely randomised layout: 20 plots, four fertilisers shuffled at random")
    rng = np.random.default_rng(7); labs = np.array(list("AAAAABBBBBCCCCCDDDDD")); rng.shuffle(labs)
    for i, l in enumerate(labs):
        r, c = divmod(i, 5); x = 60 + c * 78; y = 36 + r * 48
        col, cl = GC[l]; f.rect(x, y, 70, 40, cl, col, 1.6, rx=5); f.text(x + 35, y + 26, l, 16, weight="bold", fill=col)
    f.text(60 + 5 * 78 + 70, 80, "5 plots per", 12, "start", MUTE); f.text(60 + 5 * 78 + 70, 96, "fertiliser", 12, "start", MUTE)
    cap(f, 700, 270, "Plots are alike apart from chance; the shuffle (not the experimenter's choice) decides which gets A, B, C or D.")
    f.save()


# 4 ---------------------------------------------------------------- one-way strip
def strip():
    f = Fig("strip", 700, 340, "Yield of 20 plots by fertiliser with group means and the grand mean")
    a = Ax(70, 30, 580, 240, (0.4, 4.6), (16, 32)); a.frame(f, yt=[16, 20, 24, 28, 32], yl="yield", grid=True)
    f.line(a.x0, a.py(GM), a.x0 + a.w, a.py(GM), MUTE, 1.6, "6 4"); f.text(a.x0 + 6, a.py(GM) - 6, f"grand mean {GM:g}", 12, "start", MUTE)
    for i, (k, v) in enumerate(G.items(), 1):
        col, cl = GC[k]; m = np.mean(v)
        f.line(a.px(i) - 40, a.py(m), a.px(i) + 40, a.py(m), col, 3)
        for j, y in enumerate(v):
            f.circle(a.px(i) + (j - 2) * 11, a.py(y), 4.6, col, col, 1, .85)
        f.text(a.px(i), a.y0 + a.h + 20, k, 14, weight="bold", fill=col); f.text(a.px(i), a.y0 + a.h + 37, f"mean {m:g}", 11.5, fill=MUTE)
    cap(f, 700, 340, "Between-group spread (means vs grand mean) is compared with within-group spread (dots vs their own mean).")
    f.save()


# 5 ---------------------------------------------------------------- SS partition
def ss_partition():
    f = Fig("ss_partition", 780, 280, "Total sum of squares split into between and within, for the real data and for a shuffled version")
    allv = np.array([v for g in G.values() for v in g], float)
    rng = np.random.default_rng(3); sh = rng.permutation(allv).reshape(4, 5)
    def ss(g):
        g = np.array(g, float); b = 5 * ((g.mean(1) - g.mean()) ** 2).sum(); w = ((g - g.mean(1, keepdims=True)) ** 2).sum(); return b, w
    sets = [("fertiliser data", ss(list(G.values()))), ("same 20 yields, shuffled across groups", ss(sh))]
    for i, (t, (b, w)) in enumerate(sets):
        x0 = 40 + i * 380; tot = b + w; W = 300
        f.text(x0 + W / 2, 38, t, 13, weight="bold")
        f.rect(x0, 60, W * b / 161.2, 56, ACC_L, ACC, 1.6); f.rect(x0 + W * b / 161.2, 60, W * w / 161.2, 56, WARM_L, WARM, 1.6)
        f.text(x0 + W * b / 161.2 / 2, 84, "between", 12.5, weight="bold", fill=ACC); f.text(x0 + W * b / 161.2 / 2, 102, f"{b:.1f}", 12, fill=INK)
        f.text(x0 + W * b / 161.2 + W * w / 161.2 / 2, 84, "within", 12.5, weight="bold", fill=WARM); f.text(x0 + W * b / 161.2 + W * w / 161.2 / 2, 102, f"{w:.1f}", 12, fill=INK)
        F = (b / 3) / (w / 16); p = stats.f.sf(F, 3, 16)
        f.text(x0 + W / 2, 142, f"total = {tot:.1f}   F = {F:.2f}   p = {p:.3f}", 12.5, fill=INK)
    f.text(390, 200, "The total never changes (the 20 numbers are the same); only how it is shared between groups and within groups.", 12, fill=INK)
    f.text(390, 224, "A big 'between' share gives a big F. Shuffling the labels breaks the real structure and gives a much smaller F.", 12, fill=INK)
    f.text(390, 262, "SST = SSB + SSW holds exactly in both panels.", 12, fill=MUTE)
    f.save()


# 6 ---------------------------------------------------------------- F distribution
def fdist():
    f = Fig("fdist", 700, 330, "F distribution with 3 and 16 degrees of freedom, critical value and observed F")
    a = Ax(70, 30, 580, 220, (0, 9), (0, 0.8)); a.frame(f, xt=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], yt=[0, .2, .4, .6, .8], xl="F", yl="density")
    xs = np.linspace(0.02, 9, 300); ys = stats.f.pdf(xs, 3, 16)
    xc = np.linspace(3.239, 9, 100)
    f.poly([(a.px(3.239), a.py(0))] + [(a.px(x), a.py(stats.f.pdf(x, 3, 16))) for x in xc] + [(a.px(9), a.py(0))], WARM_L, WARM, 0, 0.9, True)
    f.poly([(a.px(x), a.py(y)) for x, y in zip(xs, ys)], stroke=ACC, sw=2.6)
    f.line(a.px(3.239), a.py(0), a.px(3.239), a.py(.4), WARM, 1.6, "5 3"); f.text(a.px(3.239) + 5, a.py(.42), "critical 3.24 (5%)", 12, "start", WARM, weight="bold")
    f.line(a.px(6.607), a.py(0), a.px(6.607), a.py(.2), GREEN, 2.4); f.circle(a.px(6.607), a.py(.2), 4.5, GREEN, GREEN)
    f.text(a.px(6.607), a.py(.2) - 10, "observed 6.61", 12, fill=GREEN, weight="bold")
    f.text(a.px(4.6), a.py(.55), "most of the area: F near 1", 12, "start", MUTE); f.text(a.px(4.6), a.py(.55) + 16, "when there is no effect", 12, "start", MUTE)
    cap(f, 700, 330, "Observed F lies far inside the shaded tail, so p = 0.004: this much between-group spread would be rare by chance alone.")
    f.save()


# 7 ---------------------------------------------------------------- permutation F
def perm_hist():
    f = Fig("perm_hist", 700, 330, "Permutation distribution of F compared with the theoretical F curve")
    allv = np.array([v for g in G.values() for v in g], float); rng = np.random.default_rng(11); Fs = []
    for _ in range(5000):
        s = rng.permutation(allv).reshape(4, 5); b = 5 * ((s.mean(1) - s.mean()) ** 2).sum(); w = ((s - s.mean(1, keepdims=True)) ** 2).sum(); Fs.append((b / 3) / (w / 16))
    a = Ax(70, 30, 580, 220, (0, 9), (0, 0.8)); a.frame(f, xt=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9], yt=[0, .2, .4, .6, .8], xl="F", yl="density")
    h, e = np.histogram(Fs, bins=np.arange(0, 9.01, 0.4), density=True)
    for hh, e0, e1 in zip(h, e[:-1], e[1:]):
        f.rect(a.px(e0), a.py(hh), a.px(e1) - a.px(e0), a.py(0) - a.py(hh), ACC_L, ACC, 1)
    xs = np.linspace(0.02, 9, 300); f.poly([(a.px(x), a.py(stats.f.pdf(x, 3, 16))) for x in xs], stroke=WARM, sw=2.4)
    f.line(a.px(6.607), a.py(0), a.px(6.607), a.py(.25), GREEN, 2.4); f.text(a.px(6.607), a.py(.25) - 8, "observed 6.61", 12, fill=GREEN, weight="bold")
    f.text(a.px(5.2), a.py(.62), "bars: F from 5000 random", 12, "start", ACC, weight="bold"); f.text(a.px(5.2), a.py(.62) + 16, "re-shufflings of the labels", 12, "start", ACC, weight="bold")
    f.text(a.px(5.2), a.py(.62) + 36, "curve: theoretical F(3, 16)", 12, "start", WARM, weight="bold")
    cap(f, 700, 330, "Re-shuffling labels needs no normality assumption yet lands close to the F curve.")
    f.save()


# 8 ---------------------------------------------------------------- residual plots
def resid_plots():
    f = Fig("resid_plots", 780, 340, "Residuals against fitted values and a normal quantile plot of the residuals")
    fit_, res = [], []
    for k, v in G.items():
        m = np.mean(v)
        for y in v:
            fit_.append(m); res.append(y - m)
    fit_ = np.array(fit_); res = np.array(res)
    a = Ax(60, 40, 290, 210, (20, 28), (-4, 4)); a.frame(f, xt=[20, 22, 24, 26, 28], yt=[-4, -2, 0, 2, 4], xl="fitted value (group mean)", yl="residual")
    f.line(a.x0, a.py(0), a.x0 + a.w, a.py(0), MUTE, 1.3, "5 3")
    for x, y in zip(fit_, res):
        f.circle(a.px(x), a.py(y), 4, ACC, ACC, 1, .8)
    f.text(a.x0 + a.w / 2, 26, "equal spread in every group?", 12.5, weight="bold")
    b = Ax(450, 40, 290, 210, (-2.2, 2.2), (-4, 4)); b.frame(f, xt=[-2, -1, 0, 1, 2], yt=[-4, -2, 0, 2, 4], xl="normal quantile", yl="sorted residual")
    n = len(res); q = stats.norm.ppf((np.arange(1, n + 1) - .375) / (n + .25)); sr = np.sort(res)
    f.line(b.px(-2.2), b.py(-2.2 * res.std(ddof=1)), b.px(2.2), b.py(2.2 * res.std(ddof=1)), MUTE, 1.3, "5 3")
    for x, y in zip(q, sr):
        f.circle(b.px(x), b.py(y), 4, GREEN, GREEN, 1, .8)
    f.text(b.x0 + b.w / 2, 26, "points near the line = roughly normal", 12.5, weight="bold")
    cap(f, 780, 340, "Both checks look healthy here (Levene p = 0.96, Shapiro-Wilk on residuals p = 0.20).")
    f.save()


# 9 ---------------------------------------------------------------- post-hoc
def posthoc():
    f = Fig("posthoc", 780, 420, "Six pairwise differences with Fisher LSD, Tukey and Bonferroni half-widths")
    pairs = [("A-B", 3.4), ("A-C", 2.0), ("A-D", 5.8), ("B-C", -1.4), ("B-D", 2.4), ("C-D", 3.8)]
    a = Ax(110, 40, 620, 290, (-6, 11), (0, 6)); a.frame(f, xt=[-6, -4, -2, 0, 2, 4, 6, 8, 10], xl="difference in mean yield  (second minus first)")
    # draw as |diff| for readability: use signed diffs of (second - first) so D comparisons are positive
    f.line(a.px(0), a.y0, a.px(0), a.y0 + a.h, INK, 1.4)
    hw = [(2.844, GREEN, "Fisher LSD  ±2.84"), (3.838, ACC, "Tukey HSD  ±3.84"), (4.036, WARM, "Bonferroni  ±4.04")]
    for i, (nm, d) in enumerate(pairs):
        y = 6 - i - 0.5
        f.text(a.x0 - 12, a.py(y) + 4, nm, 13, "end", INK, weight="bold")
        for j, (h, c, _) in enumerate(hw):
            yy = a.py(y) + (j - 1) * 11
            f.line(a.px(d - h), yy, a.px(d + h), yy, c, 3)
            f.line(a.px(d - h), yy - 4, a.px(d - h), yy + 4, c, 2); f.line(a.px(d + h), yy - 4, a.px(d + h), yy + 4, c, 2)
        f.circle(a.px(d), a.py(y), 4.5, INK, INK)
    for j, (h, c, t) in enumerate(hw):
        f.line(110 + j * 210, 382, 140 + j * 210, 382, c, 3); f.text(146 + j * 210, 386, t, 12, "start", c, weight="bold")
    cap(f, 780, 420, "Interval excluding 0 = significant pair. LSD flags 3 pairs; Tukey and Bonferroni only A-D.")
    f.save()


# 10 --------------------------------------------------------------- RBD layout
def rbd_layout():
    f = Fig("rbd_layout", 700, 300, "Randomised block layout: five blocks, each containing all four treatments in random order")
    rng = np.random.default_rng(5)
    for b in range(5):
        y = 40 + b * 44; f.text(48, y + 26, f"block {b + 1}", 12, "end", MUTE)
        order = rng.permutation(4)
        f.rect(56, y - 2, 4 * 100 + 12, 42, "none", MUTE, 1.2, rx=6, dash="4 3")
        for c, t in enumerate(order):
            col, cl = TCOL[t]; x = 62 + c * 100; f.rect(x, y + 2, 92, 34, cl, col, 1.5, rx=5); f.text(x + 46, y + 25, "ABCD"[t], 15, weight="bold", fill=col)
    f.text(600, 120, "every treatment", 12, "middle", MUTE); f.text(600, 136, "appears once", 12, "middle", MUTE); f.text(600, 152, "in every block", 12, "middle", MUTE)
    cap(f, 700, 300, "Randomise within each block, not across the whole field; blocks are chosen so that units inside one are similar.")
    f.save()


# 11 --------------------------------------------------------------- RBD profile
def rbd_profile():
    f = Fig("rbd_profile", 700, 350, "Weight gain by treatment, one line per block: lines roughly parallel, block levels very different")
    a = Ax(70, 30, 580, 250, (0.6, 4.4), (6, 30)); a.frame(f, yt=[6, 12, 18, 24, 30], yl="weight gain", grid=True)
    for t in range(4):
        f.text(a.px(t + 1), a.y0 + a.h + 20, "ABCD"[t], 14, weight="bold", fill=TCOL[t][0])
    cols = [ACC, WARM, GREEN, PURP, MUTE]
    for b in range(5):
        pts = [(a.px(t + 1), a.py(RBD[b, t])) for t in range(4)]; f.poly(pts, stroke=cols[b], sw=2); [f.circle(x, y, 4, cols[b], cols[b]) for x, y in pts]
        f.text(a.px(4.05), a.py(RBD[b, 3]) + 4 + {2: -6, 4: 7}.get(b, 0), f"block {b + 1}", 11.5, "start", cols[b])
    f.poly([(a.px(t + 1), a.py(RBD[:, t].mean())) for t in range(4)], stroke=INK, sw=3.2, close=False)
    f.text(a.px(1.0), a.py(RBD[:, 0].mean()) + 22, "treatment means (bold)", 12, "start", INK, weight="bold")
    cap(f, 700, 350, "Treatment D beats A in every block; the big vertical gaps between lines are the block effect that a CRD would call noise.")
    f.save()


# 12 --------------------------------------------------------------- RBD vs CRD
def rbd_vs_crd():
    f = Fig("rbd_vs_crd", 780, 260, "Same weight-gain data: error sum of squares in a CRD analysis versus a RBD analysis")
    W = 560; tot = 478.2
    rows = [("CRD analysis", [(144.6, "treatments 144.6", ACC, ACC_L), (333.6, "error 333.6", WARM, WARM_L)]),
            ("RBD analysis", [(144.6, "treatments 144.6", ACC, ACC_L), (307.7, "blocks 307.7", GREEN, GREEN_L), (25.9, "", WARM, WARM_L)])]
    for i, (t, segs) in enumerate(rows):
        y = 50 + i * 80; x = 150; f.text(140, y + 28, t, 13, "end", INK, weight="bold")
        for v, lab, c, cl in segs:
            w = W * v / tot; f.rect(x, y, w, 44, cl, c, 1.6); 
            if lab:
                f.text(x + w / 2, y + 27, lab, 12, fill=c, weight="bold")
            x += w
    f.text(150 + W * (144.6 + 307.7 + 12.95) / tot, 50 + 80 + 62, "error 25.9", 12, fill=WARM, weight="bold")
    f.line(150 + W * (144.6 + 307.7 + 12.95) / tot, 50 + 80 + 46, 150 + W * (144.6 + 307.7 + 12.95) / tot, 50 + 80 + 52, WARM, 1.4)
    f.text(390, 232, "Blocks absorb 307.7 of the 333.6 that CRD wrongly calls error: F jumps from 2.31 (p = 0.115) to 22.3 (p less than 0.0001).", 12, fill=INK)
    f.text(390, 250, "Total 478.2 in both rows.", 12, fill=MUTE)
    f.save()


# 13 --------------------------------------------------------------- interaction
def interaction():
    f = Fig("interaction", 780, 340, "Interaction plots: nearly parallel lines versus lines that fan out")
    cm = TW.mean(2); par = np.array([[20, 26, 28], [24, 30, 32.]])
    for k, (t, d, ymax) in enumerate([("no interaction (parallel)", par, 45), ("interaction (fan out)", cm, 45)]):
        a = Ax(60 + k * 390, 40, 290, 200, (0.6, 3.4), (10, ymax)); a.frame(f, yt=[10, 20, 30, 40], yl="mean yield", grid=True)
        for l in range(3):
            f.text(a.px(l + 1), a.y0 + a.h + 20, ["low", "medium", "high"][l], 11.5, fill=MUTE)
        f.text(a.x0 + a.w / 2, a.y0 + a.h + 38, "water level", 12.5, italic=True)
        for i, c in enumerate([ACC, WARM]):
            pts = [(a.px(l + 1), a.py(d[i, l])) for l in range(3)]; f.poly(pts, stroke=c, sw=2.6); [f.circle(x, y, 4.5, c, c) for x, y in pts]
            f.text(pts[2][0] + 8, pts[2][1] + 4, ["F1", "F2"][i], 13, "start", c, weight="bold")
        f.text(a.x0 + a.w / 2, 28, t, 13, weight="bold")
    cap(f, 780, 340, "Right: the benefit of fertiliser F2 grows from 2.0 to 13.0 as water rises, so 'the effect of F' depends on water.")
    f.save()


# 14 --------------------------------------------------------------- two-way SS
def twoway_ss():
    f = Fig("twoway_ss", 780, 220, "Two-way ANOVA with replication: total sum of squares split into A, B, A by B and error")
    parts = [("fertiliser A", 193.4, ACC, ACC_L), ("water B", 602.1, WARM, WARM_L), ("A x B", 98.8, PURP, PURP_L), ("error", 33.3, GREEN, GREEN_L)]
    W = 700; x = 40
    for t, v, c, cl in parts:
        w = W * v / 927.6; f.rect(x, 50, w, 54, cl, c, 1.6)
        f.text(x + w / 2, 72, t if w > 60 else "", 12, fill=c, weight="bold"); f.text(x + w / 2, 92, f"{v}" if w > 40 else "", 12, fill=INK); x += w
    f.text(40 + W * (927.6 - 16.7) / 927.6, 146, "error 33.3", 12, "end", GREEN, weight="bold")
    f.text(390, 186, "df: A 1, B 2, A x B 2, error 12, total 17.  Each F is its mean square divided by the same MSE = 2.78.", 12, fill=INK)
    f.text(390, 208, "Total 927.6 = 193.4 + 602.1 + 98.8 + 33.3.", 12, fill=MUTE)
    f.save()


# 15 --------------------------------------------------------------- Latin square layout
def latin_layout():
    f = Fig("latin_layout", 700, 340, "A 4 by 4 Latin square: each treatment letter appears once in every row and every column")
    x0, y0, s = 150, 56, 62
    for c in range(4):
        f.text(x0 + c * s + s / 2, y0 - 10, f"column {c + 1}", 12, fill=MUTE)
    for r in range(4):
        f.text(x0 - 10, y0 + r * s + s / 2 + 4, f"row {r + 1}", 12, "end", MUTE)
        for c in range(4):
            t = LS[r][c]; col, cl = TCOL[t]; f.rect(x0 + c * s, y0 + r * s, s - 4, s - 4, cl, col, 1.6, rx=5)
            f.text(x0 + c * s + (s - 4) / 2, y0 + r * s + 30, "ABCD"[t], 18, weight="bold", fill=col)
            f.text(x0 + c * s + (s - 4) / 2, y0 + r * s + 48, str(LZ[r][c]), 11, fill=INK)
    f.text(480, 110, "rows = one blocking factor", 12, "start", MUTE); f.text(480, 128, "(e.g. soil strip)", 12, "start", MUTE)
    f.text(480, 168, "columns = a second one", 12, "start", MUTE); f.text(480, 186, "(e.g. irrigation channel)", 12, "start", MUTE)
    f.text(480, 226, "small numbers = response", 12, "start", MUTE)
    cap(f, 700, 340, "Response under each letter. 16 plots test 4 treatments while blocking twice.")
    f.save()


# 16 --------------------------------------------------------------- design df
def design_df():
    f = Fig("design_df", 780, 300, "Where the 15 total degrees of freedom of a 16-run experiment go in CRD, RBD and Latin square")
    rows = [("CRD", [(3, "treat 3", ACC, ACC_L), (12, "error 12", WARM, WARM_L)]),
            ("RBD (blocks = rows)", [(3, "treat 3", ACC, ACC_L), (3, "rows 3", GREEN, GREEN_L), (9, "error 9", WARM, WARM_L)]),
            ("Latin square", [(3, "treat 3", ACC, ACC_L), (3, "rows 3", GREEN, GREEN_L), (3, "cols 3", PURP, PURP_L), (6, "error 6", WARM, WARM_L)])]
    W = 520
    for i, (t, segs) in enumerate(rows):
        y = 40 + i * 62; x = 200; f.text(190, y + 26, t, 13, "end", INK, weight="bold")
        for v, lab, c, cl in segs:
            w = W * v / 15; f.rect(x, y, w, 40, cl, c, 1.6); f.text(x + w / 2, y + 25, lab, 11.5, fill=c, weight="bold"); x += w
    f.text(390, 250, "Each extra blocking factor spends error degrees of freedom to remove variation: fewer df, but (if it helps) a smaller MSE.", 12, fill=INK)
    f.text(390, 280, "The trade is only worth it when the blocking factor really explains variation.", 12, fill=MUTE)
    f.save()


# 17 --------------------------------------------------------------- chooser
def chooser():
    f = Fig("chooser", 780, 300, "Choosing between CRD, RBD and Latin square")
    box(f, 280, 14, 220, 46, "Are the units alike?", "", ACC, ACC_L)
    box(f, 20, 130, 220, 56, "CRD", "one-way ANOVA", GREEN, GREEN_L)
    box(f, 280, 100, 220, 46, "One source of variation to block?", "", ACC, ACC_L, 12)
    box(f, 280, 190, 220, 56, "RBD", "two-way ANOVA, no interaction term", GREEN, GREEN_L)
    box(f, 540, 100, 220, 46, "Two sources to block?", "", ACC, ACC_L, 12)
    box(f, 540, 190, 220, 56, "Latin square", "rows + columns + treatments", GREEN, GREEN_L)
    arrow(f, 300, 60, 150, 128); f.text(190, 92, "yes", 12, fill=MUTE, italic=True)
    arrow(f, 390, 60, 390, 98); f.text(402, 82, "no", 12, "start", MUTE, italic=True)
    arrow(f, 390, 146, 390, 188); f.text(402, 172, "one", 12, "start", MUTE, italic=True)
    arrow(f, 500, 123, 538, 123); f.text(520, 112, "two", 12, fill=MUTE, italic=True)
    arrow(f, 650, 146, 650, 188)
    cap(f, 780, 300, "Latin square also needs the same number of levels for treatment, row and column, and no interaction between the three factors.")
    f.save()


FIGS = [principles, familywise, crd_layout, strip, ss_partition, fdist, perm_hist, resid_plots, posthoc, rbd_layout, rbd_profile, rbd_vs_crd,
        interaction, twoway_ss, latin_layout, design_df, chooser]

if __name__ == "__main__":
    for fn in FIGS:
        fn()
    print("wrote", len(FIGS), "figures to", mf.OUT)
