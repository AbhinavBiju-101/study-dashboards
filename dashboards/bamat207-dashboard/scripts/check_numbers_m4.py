"""Independent numeric checks for every worked example in the Module 4 notes (numpy/scipy; no statsmodels needed)."""
import math
import numpy as np
from scipy import stats
ap = lambda a, b, t=5e-4: abs(a - b) < t
def show(k, v): print(f"{k:46s}", v)

# ============ data A: study hours -> marks (n=8)
x = np.array([2, 3, 5, 6, 8, 9, 11, 12.]); y = np.array([52, 55, 61, 60, 72, 70, 83, 88.]); n = len(x)
Sxx = ((x - x.mean())**2).sum(); Syy = ((y - y.mean())**2).sum(); Sxy = ((x - x.mean()) * (y - y.mean())).sum()
r = Sxy / math.sqrt(Sxx * Syy)
show("means, Sxx, Syy, Sxy", (x.mean(), y.mean(), Sxx, Syy, Sxy)); show("r", r)
assert ap(r, np.corrcoef(x, y)[0, 1], 1e-12) and ap(r, stats.pearsonr(x, y)[0], 1e-12)
t_r = r * math.sqrt((n - 2) / (1 - r**2)); p_r = 2 * stats.t.sf(abs(t_r), n - 2); show("t for r, p, crit", (t_r, p_r, stats.t.isf(.025, n - 2))); assert ap(p_r, stats.pearsonr(x, y)[1], 1e-9)
# Fisher z CI for rho
z = math.atanh(r); se = 1 / math.sqrt(n - 3); lo, hi = math.tanh(z - 1.96 * se), math.tanh(z + 1.96 * se); show("Fisher 95% CI for rho", (lo, hi))
# regression
b1 = Sxy / Sxx; b0 = y.mean() - b1 * x.mean(); yh = b0 + b1 * x; e = y - yh; SSE = (e**2).sum(); SST = Syy; SSR = SST - SSE
show("b1, b0", (b1, b0)); show("SSE, SSR, SST, R2, r^2", (SSE, SSR, SST, SSR / SST, r**2)); assert ap(SSR / SST, r**2, 1e-12)
lr = stats.linregress(x, y); show("scipy linregress", (lr.slope, lr.intercept, lr.rvalue, lr.pvalue, lr.stderr)); assert ap(lr.slope, b1, 1e-12)
s2 = SSE / (n - 2); s = math.sqrt(s2); seb1 = s / math.sqrt(Sxx); seb0 = s * math.sqrt(1 / n + x.mean()**2 / Sxx); show("s2, s, se(b1), se(b0)", (s2, s, seb1, seb0)); assert ap(seb1, lr.stderr, 1e-12)
tb1 = b1 / seb1; show("t(b1), p, t crit", (tb1, 2 * stats.t.sf(tb1, n - 2), stats.t.isf(.025, n - 2))); assert ap(tb1**2, SSR / s2, 1e-9)  # t^2 = F
show("F = MSR/MSE", SSR / s2)
tc = stats.t.isf(.025, n - 2); show("95% CI slope", (b1 - tc * seb1, b1 + tc * seb1)); show("95% CI intercept", (b0 - tc * seb0, b0 + tc * seb0))
show("residuals", e.round(3).tolist()); show("sum residuals, sum x*resid", (e.sum(), (x * e).sum()))
# prediction at x0 = 7 and x0 = 30 (extrapolation)
for x0 in (7, 10):
    f = b0 + b1 * x0; hl = 1 / n + (x0 - x.mean())**2 / Sxx
    ci = tc * s * math.sqrt(hl); pi = tc * s * math.sqrt(1 + hl); show(f"x0={x0}: fit, CI half, PI half", (f, ci, pi, (f - ci, f + ci), (f - pi, f + pi)))
show("extrapolate x0=30 (fit, CI half)", (b0 + b1 * 30, tc * s * math.sqrt(1 / n + (30 - x.mean())**2 / Sxx)))
# leave-one-out via hat matrix vs brute force
h = 1 / n + (x - x.mean())**2 / Sxx; loo_formula = e / (1 - h); loo_brute = []
for i in range(n):
    m = np.arange(n) != i; bb = np.polyfit(x[m], y[m], 1); loo_brute.append(y[i] - np.polyval(bb, x[i]))
show("LOOCV residual formula == brute force", np.allclose(loo_formula, loo_brute)); assert np.allclose(loo_formula, loo_brute)
show("PRESS, LOOCV RMSE, in-sample RMSE", ((loo_formula**2).sum(), math.sqrt((loo_formula**2).mean()), math.sqrt(SSE / n)))
show("hat values", h.round(3).tolist()); show("sum h = 2", h.sum())
# simulation of slope CI coverage (assumption-satisfying data)
rng = np.random.default_rng(1); cov = 0; N = 20000
for _ in range(N):
    yy = 43 + 3.5 * x + rng.normal(0, 3, n); bb = np.polyfit(x, yy, 1); ee = yy - np.polyval(bb, x); ss = math.sqrt((ee**2).sum() / (n - 2)); sb = ss / math.sqrt(Sxx)
    cov += abs(bb[0] - 3.5) <= tc * sb
show("simulated coverage of slope CI", cov / N)

# ============ Spearman
xs = np.array([1, 2, 3, 4, 5, 6.]); ys = np.array([2, 4, 9, 30, 60, 300.])
show("monotone: Pearson, Spearman", (stats.pearsonr(xs, ys)[0], stats.spearmanr(xs, ys)[0]))
# ranks and d^2 formula, no ties: data A ranks
rx, ry = stats.rankdata(x), stats.rankdata(y); d = rx - ry; rs = 1 - 6 * (d**2).sum() / (n * (n**2 - 1)); show("data A ranks x,y, d^2 sum, rs", (rx.tolist(), ry.tolist(), (d**2).sum(), rs))
# example for the notes: 8 students, two judges' ranks (no ties)
j1 = np.array([1, 2, 3, 4, 5, 6, 7, 8.]); j2 = np.array([2, 1, 4, 3, 6, 5, 8, 7.]); d = j1 - j2; rs2 = 1 - 6 * (d**2).sum() / (8 * 63); show("judges: sum d^2, rs", ((d**2).sum(), rs2)); assert ap(rs2, stats.spearmanr(j1, j2)[0], 1e-12)
# Spearman with outlier: Pearson vs Spearman
xo = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10.]); yo = np.array([3, 1, 4, 2, 6, 5, 8, 7, 10, 30.])  # last point is an outlier
show("outlier: Pearson, Spearman", (stats.pearsonr(xo, yo)[0], stats.spearmanr(xo, yo)[0])); yo2 = yo.copy(); yo2[-1] = 9; show("without outlier (y=9): Pearson, Spearman", (stats.pearsonr(xo, yo2)[0], stats.spearmanr(xo, yo2)[0]))
# ties
xt = np.array([10, 20, 20, 30, 40, 40, 40.]); yt = np.array([5, 7, 6, 9, 8, 12, 11.]); show("ties: ranks x, ranks y", (stats.rankdata(xt).tolist(), stats.rankdata(yt).tolist()))
rst = stats.spearmanr(xt, yt)[0]; rp = np.corrcoef(stats.rankdata(xt), stats.rankdata(yt))[0, 1]; show("ties: spearman == Pearson on ranks", (rst, rp)); assert ap(rst, rp, 1e-12)
dd = stats.rankdata(xt) - stats.rankdata(yt); show("ties: naive 6*sum d^2 formula (approx)", 1 - 6 * (dd**2).sum() / (7 * 48))
# test of rho_s
n8 = 8; t_s = rs2 * math.sqrt((n8 - 2) / (1 - rs2**2)); show("judges: t approx, p", (t_s, 2 * stats.t.sf(t_s, 6), stats.spearmanr(j1, j2)[1]))
# Spearman on data A
show("scipy spearman data A", stats.spearmanr(x, y))

# ============ data C: multiple regression n=12
x1 = np.array([3, 5, 4, 8, 6, 10, 7, 12, 9, 11, 14, 13.]); x2 = np.array([3, 3, 4, 6, 2, 4, 5, 6, 5, 5, 8, 7.]); yc = np.array([41, 52, 50, 65, 47, 62, 65, 80, 66, 70, 99, 86.]); nc = 12
C = np.corrcoef([yc, x1, x2]); ry1, ry2, r12 = C[0, 1], C[0, 2], C[1, 2]; show("r_y1, r_y2, r_12", (ry1, ry2, r12))
p_y1_2 = (ry1 - ry2 * r12) / math.sqrt((1 - ry2**2) * (1 - r12**2)); p_y2_1 = (ry2 - ry1 * r12) / math.sqrt((1 - ry1**2) * (1 - r12**2)); show("partial r_y1.2, r_y2.1", (p_y1_2, p_y2_1))
R2 = (ry1**2 + ry2**2 - 2 * ry1 * ry2 * r12) / (1 - r12**2); show("R2 from correlations, R", (R2, math.sqrt(R2)))
def resid_on(a, b): bb = np.polyfit(b, a, 1); return a - np.polyval(bb, b)
pc = np.corrcoef(resid_on(yc, x2), resid_on(x1, x2))[0, 1]; show("partial via residual correlation", pc); assert ap(pc, p_y1_2, 1e-9)
X = np.c_[np.ones(nc), x1, x2]; XtX = X.T @ X; bhat = np.linalg.solve(XtX, X.T @ yc); show("b = (X'X)^-1 X'y", bhat)
yhc = X @ bhat; ec = yc - yhc; SSEc = (ec**2).sum(); SSTc = ((yc - yc.mean())**2).sum(); SSRc = SSTc - SSEc; k = 2; dfe = nc - k - 1
R2m = SSRc / SSTc; adj = 1 - (SSEc / dfe) / (SSTc / (nc - 1)); show("SSE, SSR, SST, R2, adjR2", (SSEc, SSRc, SSTc, R2m, adj)); assert ap(R2m, R2, 1e-9)
s2c = SSEc / dfe; cov_b = s2c * np.linalg.inv(XtX); seb = np.sqrt(np.diag(cov_b)); tt = bhat / seb; pp = 2 * stats.t.sf(abs(tt), dfe); show("s, se(b), t, p", (math.sqrt(s2c), seb, tt, pp))
Fc = (SSRc / k) / s2c; show("F, p, F crit .05 (2,9)", (Fc, stats.f.sf(Fc, k, dfe), stats.f.isf(.05, k, dfe)))
tcc = stats.t.isf(.025, dfe); show("95% CI b1, b2", [(bhat[i] - tcc * seb[i], bhat[i] + tcc * seb[i]) for i in (1, 2)])
# simple regressions on same data
for nm, xx in (("x1", x1), ("x2", x2)):
    l = stats.linregress(xx, yc); show(f"simple y~{nm}: slope, intercept, R2, p", (l.slope, l.intercept, l.rvalue**2, l.pvalue))
# partial F for adding x2 given x1
X1 = np.c_[np.ones(nc), x1]; b1m = np.linalg.lstsq(X1, yc, rcond=None)[0]; SSE1 = ((yc - X1 @ b1m)**2).sum(); Fp = (SSE1 - SSEc) / (SSEc / dfe); show("partial F for x2 (== t2^2)", (Fp, tt[2]**2)); assert ap(Fp, tt[2]**2, 1e-6)
# adjusted R2 adding junk predictor (fixed integer noise column)
junk = np.array([4, 1, 3, 2, 5, 1, 4, 2, 3, 5, 1, 2.]); X3 = np.c_[X, junk]; b3 = np.linalg.lstsq(X3, yc, rcond=None)[0]; SSE3 = ((yc - X3 @ b3)**2).sum()
R2_3 = 1 - SSE3 / SSTc; adj3 = 1 - (SSE3 / (nc - 4)) / (SSTc / (nc - 1)); show("with junk: R2, adjR2 (before:", (R2_3, adj3, R2m, adj)); show("junk coefficient t", b3[3] / math.sqrt((SSE3 / (nc - 4)) * np.linalg.inv(X3.T @ X3)[3, 3]))
# prediction at (x1=10,x2=5)
x0 = np.array([1, 10, 5.]); f0 = x0 @ bhat; hh = x0 @ np.linalg.inv(XtX) @ x0; show("pred (10,5): fit, CI half, PI half, h0", (f0, tcc * math.sqrt(s2c * hh), tcc * math.sqrt(s2c * (1 + hh)), hh))
# VIF
vif = 1 / (1 - r12**2); show("VIF x1,x2", vif); assert ap(vif, np.linalg.inv(np.corrcoef([x1, x2]))[0, 0], 1e-9)
# collinear: x3 = x1 + small noise
x3 = x1 + np.array([0.3, -0.4, 0.2, -0.1, 0.5, -0.3, 0.1, 0.4, -0.5, 0.2, -0.2, 0.1]); Xc = np.c_[np.ones(nc), x1, x3]; bcol = np.linalg.solve(Xc.T @ Xc, Xc.T @ yc); ecol = yc - Xc @ bcol; s2col = (ecol**2).sum() / dfe
secol = np.sqrt(np.diag(s2col * np.linalg.inv(Xc.T @ Xc))); show("collinear: r(x1,x3), VIF", (np.corrcoef(x1, x3)[0, 1], 1 / (1 - np.corrcoef(x1, x3)[0, 1]**2)))
assert ap(1 / (1 - np.corrcoef(x1, x3)[0, 1]**2), np.linalg.inv(np.corrcoef([x1, x3]))[0, 0], 1e-9)
show("collinear: b, se, t", (bcol, secol, bcol / secol)); show("collinear: R2, overall F p", (1 - (ecol**2).sum() / SSTc, stats.f.sf((SSTc - (ecol**2).sum()) / 2 / s2col, 2, dfe)))
# change one y by 3 and refit: coefficient instability
yc2 = yc.copy(); yc2[4] += 3; b_a = np.linalg.solve(Xc.T @ Xc, Xc.T @ yc2); b_b = np.linalg.solve(X.T @ X, X.T @ yc2); show("perturb y[4]+3: collinear b, non-collinear b", (b_a, b_b))
# ============ Anscombe
xa = np.array([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5.]); ya = [np.array([8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]), np.array([9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
      np.array([7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73])]
x4 = np.array([8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8.]); y4 = np.array([6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89])
for i, (xx, yy) in enumerate([(xa, ya[0]), (xa, ya[1]), (xa, ya[2]), (x4, y4)]):
    l = stats.linregress(xx, yy); show(f"Anscombe {i+1}: r, slope, intercept", (l.rvalue, l.slope, l.intercept)); assert ap(l.rvalue, .8165, 1e-3) and ap(l.slope, .5, 2e-3) and ap(l.intercept, 3.0, 5e-3)
# ============ influence on data A + one bad point
xi = np.append(x, 25.); yi = np.append(y, 40.); li = stats.linregress(xi, yi); show("A + (25,40): slope, r (vs original)", (li.slope, li.rvalue, b1, r))
nI = len(xi); XI = np.c_[np.ones(nI), xi]; Hm = XI @ np.linalg.inv(XI.T @ XI) @ XI.T; hI = np.diag(Hm); eI = yi - XI @ np.polyfit(xi, yi, 1)[::-1]; s2I = (eI**2).sum() / (nI - 2)
cookD = eI**2 / (2 * s2I) * hI / (1 - hI)**2; stdres = eI / np.sqrt(s2I * (1 - hI)); show("leverage, std resid, Cook's D (last pt)", (hI[-1], stdres[-1], cookD[-1])); show("max Cook among original", cookD[:-1].max()); show("leverage cutoff 2p/n, 4/n", (4 / nI, 4 / nI))
# Cook's D brute force check
brute = []
for i in range(nI):
    m = np.arange(nI) != i; bb = np.polyfit(xi[m], yi[m], 1); brute.append(((XI @ np.polyfit(xi, yi, 1)[::-1] - XI @ bb[::-1])**2).sum() / (2 * s2I))
show("Cook's D == brute force", np.allclose(cookD, brute)); assert np.allclose(cookD, brute)
# ============ Durbin-Watson example: time-ordered data with AR(1) residual
rng = np.random.default_rng(7); T = 20; tt_ = np.arange(1, T + 1.); u = np.zeros(T)
for i in range(1, T): u[i] = 0.8 * u[i - 1] + rng.normal(0, 1)
yt_ = 10 + 2 * tt_ + 3 * u; lt = stats.linregress(tt_, yt_); et = yt_ - (lt.intercept + lt.slope * tt_); DW = ((np.diff(et))**2).sum() / (et**2).sum(); r1 = (et[1:] * et[:-1]).sum() / (et**2).sum()
show("DW (autocorrelated), lag-1 r, 2(1-r1)", (DW, r1, 2 * (1 - r1)))
ei = rng.normal(0, 3, T); yi_ = 10 + 2 * tt_ + ei; li_ = stats.linregress(tt_, yi_); e_i = yi_ - (li_.intercept + li_.slope * tt_); show("DW (independent errors)", ((np.diff(e_i)**2).sum() / (e_i**2).sum()))
# ============ validation: polynomial degree vs train/test/CV
rng = np.random.default_rng(11); xv = np.sort(rng.uniform(0, 10, 30)); true = lambda t: 2 + 1.5 * t - 0.12 * t**2; yv = true(xv) + rng.normal(0, 1.5, 30)
xt_ = rng.uniform(0, 10, 200); yt2 = true(xt_) + rng.normal(0, 1.5, 200)
from numpy.polynomial import polynomial as P
rows = []
for dg in range(1, 9):
    c = np.polyfit(xv, yv, dg); tr = math.sqrt(((yv - np.polyval(c, xv))**2).mean()); te = math.sqrt(((yt2 - np.polyval(c, xt_))**2).mean())
    # 5-fold CV (fixed folds: index mod 5 after shuffle with seed)
    idx = np.random.default_rng(3).permutation(30); folds = np.array_split(idx, 5); errs = []
    for f in folds:
        m = np.ones(30, bool); m[f] = False; cc = np.polyfit(xv[m], yv[m], dg); errs.append(((yv[f] - np.polyval(cc, xv[f]))**2).sum())
    rows.append((dg, tr, te, math.sqrt(sum(errs) / 30)))
for rw in rows: show(f"degree {rw[0]}: train RMSE, test RMSE, 5-fold CV RMSE", tuple(round(v, 3) for v in rw[1:]))
best = min(rows, key=lambda q: q[3]); show("CV-best degree", best[0]); show("test-best degree", min(rows, key=lambda q: q[2])[0])
# residual plot data sanity (figures use same seeds): funnel
# ============ extra checks used by figures/notes
# added-variable (Frisch-Waugh): slope of resid(y|x2) on resid(x1|x2) equals multiple-regression b1
ry_ = resid_on(yc, x2); rx_ = resid_on(x1, x2); sl = np.polyfit(rx_, ry_, 1)[0]; show("added-variable slope vs b1", (sl, bhat[1])); assert ap(sl, bhat[1], 1e-9)
# three kinds of unusual point added to data A
for nm, (xp, yp) in {"a: outlier in y, middle x": (7., 85.), "b: far x, on the line": (25., b0 + b1 * 25), "c: far x, off the line": (25., 40.)}.items():
    xx = np.append(x, xp); yy = np.append(y, yp); l = stats.linregress(xx, yy); nn = len(xx); XX = np.c_[np.ones(nn), xx]; HH = np.diag(XX @ np.linalg.inv(XX.T @ XX) @ XX.T)
    bb = np.polyfit(xx, yy, 1); ee = yy - np.polyval(bb, xx); s2_ = (ee**2).sum() / (nn - 2); cd = ee**2 / (2 * s2_) * HH / (1 - HH)**2
    show(f"{nm}: slope, intercept, r, leverage, CookD", (l.slope, l.intercept, l.rvalue, HH[-1], cd[-1]))
# R2 and adjusted R2 as pure-noise columns are added: average over 3000 random sets (same seed as figure)
rng = np.random.default_rng(5); K = 6; Rs = np.zeros(K + 1); As = np.zeros(K + 1); NS = 3000
for _ in range(NS):
    base = np.c_[np.ones(nc), x1, x2]
    for j in range(K + 1):
        if j: base = np.c_[base, rng.normal(0, 1, nc)]
        bb = np.linalg.lstsq(base, yc, rcond=None)[0]; sse = ((yc - base @ bb)**2).sum(); kk = base.shape[1] - 1
        Rs[j] += 1 - sse / SSTc; As[j] += 1 - (sse / (nc - kk - 1)) / (SSTc / (nc - 1))
Rs /= NS; As /= NS
for j in range(K + 1): show(f"{j} noise columns: mean R2, mean adjR2", (round(Rs[j], 4), round(As[j], 4)))
assert all(Rs[i + 1] > Rs[i] for i in range(K)) and abs(As[K] - As[0]) < 2e-3  # R2 always rises; adjusted R2 stays flat on average for pure noise
# ============ more checks for notes text
show("corr(y, yhat)^2 == R2 (data C)", (np.corrcoef(yc, yhc)[0, 1]**2, R2m)); assert ap(np.corrcoef(yc, yhc)[0, 1]**2, R2m, 1e-9)
sx_, sy_ = math.sqrt(Sxx / 7), math.sqrt(Syy / 7); show("b1 = r*sy/sx", (r * sy_ / sx_, b1, sx_, sy_)); assert ap(r * sy_ / sx_, b1, 1e-9)
b1rev = Sxy / Syy; show("reverse regression slope x on y; product b1*b1rev == r^2", (b1rev, 1 / b1, b1 * b1rev, r**2)); assert ap(b1 * b1rev, r**2, 1e-9)
dA = np.diff(e); show("DW data A: diffs, sum sq, d", (dA.tolist(), (dA**2).sum(), (dA**2).sum() / SSE))
show("X'X", XtX.tolist()); show("X'y", (X.T @ yc).tolist()); show("hat trace (data C)", np.trace(X @ np.linalg.inv(XtX) @ X.T)); show("resid orthogonal to columns", (X.T @ ec).round(8).tolist())
show("sums x1, x2, y", (x1.sum(), x2.sum(), yc.sum())); show("MSR, MSE", (SSRc / k, s2c))
# prediction interval coverage by simulation (true model = fitted line, sigma=3.0): new y at x0=7
rng = np.random.default_rng(2); cvp = 0; Ns = 20000; x0 = 7.
for _ in range(Ns):
    yy = 43.125 + 3.5 * x + rng.normal(0, 3, n); bb = np.polyfit(x, yy, 1); ee = yy - np.polyval(bb, x); ss = math.sqrt((ee**2).sum() / (n - 2))
    half = tc * ss * math.sqrt(1 + 1 / n + (x0 - x.mean())**2 / Sxx); ynew = 43.125 + 3.5 * x0 + rng.normal(0, 3); cvp += abs(ynew - np.polyval(bb, x0)) <= half
show("simulated coverage of 95% PI at x0=7", cvp / Ns)
print("ALL MODULE 4 NUMERIC CHECKS PASSED")
