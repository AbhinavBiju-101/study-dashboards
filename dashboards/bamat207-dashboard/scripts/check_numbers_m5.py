"""Independent numeric checks for every worked example in the Module 5 notes (formulas by hand, then scipy / dummy-variable regression / simulation)."""
import itertools
import math
import numpy as np
from scipy import stats
ap = lambda a, b, t=5e-4: abs(a - b) < t
def show(k, v): print(f"{k:50s}", v)
def dummy_sse(cols, y):
    X = np.column_stack([np.ones(len(y))] + cols); b = np.linalg.lstsq(X, y, rcond=None)[0]; r = y - X @ b; return (r**2).sum(), X.shape[1]
def onehot(idx, drop_first=True):
    k = idx.max() + 1; M = np.eye(k)[idx]; return [M[:, j] for j in range(1 if drop_first else 0, k)]

# ===================== ONE-WAY / CRD : 4 fertilisers x 5 plots (yield, illustrative)
G = [np.array(v, float) for v in ([20, 23, 19, 24, 21], [24, 27, 22, 26, 25], [21, 25, 23, 26, 22], [27, 29, 24, 30, 26])]
k = 4; n = 5; N = 20; y = np.concatenate(G); grp = np.repeat(np.arange(4), 5)
gm = np.array([g.mean() for g in G]); grand = y.mean(); show("group means, grand mean", (gm, grand))
SSB = n * ((gm - grand)**2).sum(); SSW = sum(((g - g.mean())**2).sum() for g in G); SST = ((y - grand)**2).sum(); show("SSB, SSW, SST", (SSB, SSW, SST)); assert ap(SSB + SSW, SST, 1e-9)
MSB = SSB / (k - 1); MSW = SSW / (N - k); F = MSB / MSW; p = stats.f.sf(F, k - 1, N - k); show("MSB, MSW, F, p, Fcrit(3,16)", (MSB, MSW, F, p, stats.f.isf(.05, k - 1, N - k)))
fo = stats.f_oneway(*G); show("scipy f_oneway", fo); assert ap(F, fo.statistic, 1e-9) and ap(p, fo.pvalue, 1e-12)
sse_d, npar = dummy_sse(onehot(grp), y); show("dummy-variable regression SSE == SSW, npar", (sse_d, npar)); assert ap(sse_d, SSW, 1e-9)
eta2 = SSB / SST; omega2 = (SSB - (k - 1) * MSW) / (SST + MSW); show("eta^2, omega^2", (eta2, omega2))
show("sample variances per group", [g.var(ddof=1) for g in G]); show("pooled sd", math.sqrt(MSW))
# t-test equivalence for k=2
t2 = stats.ttest_ind(G[0], G[1]); f2 = stats.f_oneway(G[0], G[1]); show("k=2: t^2 == F", (t2.statistic**2, f2.statistic)); assert ap(t2.statistic**2, f2.statistic, 1e-9)
# why not many t tests
for kk in (3, 4, 5, 6, 10):
    m = kk * (kk - 1) // 2; show(f"k={kk}: pairs, 1-0.95^pairs", (m, 1 - .95**m))
rng = np.random.default_rng(4); rej_any = 0; rej_f = 0; NS = 20000
for _ in range(NS):
    d = rng.normal(0, 1, (4, 5)); pv = [stats.ttest_ind(d[i], d[j]).pvalue for i, j in itertools.combinations(range(4), 2)]
    rej_any += min(pv) < .05; rej_f += stats.f_oneway(*d).pvalue < .05
show("sim familywise error, 6 t-tests (k=4) / ANOVA", (rej_any / NS, rej_f / NS))
# randomisation (permutation) test
rng = np.random.default_rng(1); cnt = 0; NP = 20000
for _ in range(NP):
    pm = rng.permutation(y); gg = [pm[i * 5:(i + 1) * 5] for i in range(4)]; cnt += stats.f_oneway(*gg).statistic >= F
show("permutation p-value (20000 shuffles)", (cnt + 1) / (NP + 1))
# assumptions
show("Levene (median), Bartlett", (stats.levene(*G), stats.bartlett(*G))); show("Levene mean-centred", stats.levene(*G, center='mean'))
show("Kruskal-Wallis", stats.kruskal(*G)); res = y - gm[grp]; show("Shapiro on residuals", stats.shapiro(res)); show("residuals", res.tolist())
# LSD, Bonferroni, Tukey
tc = stats.t.isf(.025, N - k); LSDv = tc * math.sqrt(2 * MSW / n); show("t crit(16), Fisher LSD value", (tc, LSDv))
pairs = list(itertools.combinations(range(4), 2)); lab = "ABCD"
for i, j in pairs:
    dd = gm[j] - gm[i]; tt = dd / math.sqrt(2 * MSW / n); pp = 2 * stats.t.sf(abs(tt), N - k); show(f"  {lab[i]}-{lab[j]}: diff, t, p, p*6 (Bonf)", (round(dd, 2), round(tt, 3), round(pp, 5), round(min(1, pp * 6), 5), "LSD-sig" if abs(dd) > LSDv else ""))
tb = stats.t.isf(.025 / 6, N - k); show("Bonferroni critical t(16, .025/6), minimum diff", (tb, tb * math.sqrt(2 * MSW / n)))
th = stats.tukey_hsd(*G); show("Tukey pvalues", np.round(th.pvalue, 4).tolist())
q = stats.studentized_range.isf(.05, k, N - k); HSD = q * math.sqrt(MSW / n); show("q(.05;4,16), HSD", (q, HSD))
ci = th.confidence_interval(.95); show("Tukey 95% CI lows (row0)", np.round(ci.low[0], 3).tolist()); show("Tukey 95% CI highs (row0)", np.round(ci.high[0], 3).tolist())
# manual Tukey p-value for pair A-D
dd = gm[3] - gm[0]; qq = dd / math.sqrt(MSW / n); show("A-D: q, Tukey p (manual)", (qq, stats.studentized_range.sf(qq, k, N - k))); assert ap(stats.studentized_range.sf(qq, k, N - k), th.pvalue[0, 3], 1e-9)
# contrast example: mean(C,D) vs mean(A,B)?  C1 = (A+B)/2 - (C+D)/2 ... fertiliser D vs average of others
c = np.array([-1 / 3, -1 / 3, -1 / 3, 1]); est = (c * gm).sum(); se = math.sqrt(MSW * (c**2).sum() / n); show("contrast D vs mean(A,B,C): est, se, t, p", (est, se, est / se, 2 * stats.t.sf(abs(est / se), N - k)))
# CI for one mean
show("95% CI for mean of D", (gm[3] - tc * math.sqrt(MSW / n), gm[3] + tc * math.sqrt(MSW / n)))
# power / sample size quick: not used

# ===================== RBD : 4 treatments x 5 blocks (weight gain, illustrative)
Y = np.array([[10, 13, 13, 18], [16, 19, 21, 24], [20, 27, 26, 27], [13, 18, 17, 23], [21, 21, 21, 26]], float); b, t = Y.shape; Nn = b * t
gr = Y.mean(); tm = Y.mean(0); bm = Y.mean(1); show("RBD treatment means, block means, grand", (tm, bm, gr))
SSTr = b * ((tm - gr)**2).sum(); SSBl = t * ((bm - gr)**2).sum(); SSTt = ((Y - gr)**2).sum(); SSE = SSTt - SSTr - SSBl; show("RBD SST, SSTr, SSBl, SSE", (SSTt, SSTr, SSBl, SSE))
MSTr = SSTr / (t - 1); MSBl = SSBl / (b - 1); MSE = SSE / ((t - 1) * (b - 1)); Ftr = MSTr / MSE; Fbl = MSBl / MSE
show("RBD MS, F treat, p, F block, p", (MSTr, MSBl, MSE, Ftr, stats.f.sf(Ftr, t - 1, (t - 1) * (b - 1)), Fbl, stats.f.sf(Fbl, b - 1, (t - 1) * (b - 1))))
show("RBD critical F(3,12), F(4,12)", (stats.f.isf(.05, 3, 12), stats.f.isf(.05, 4, 12)))
tr_idx = np.tile(np.arange(t), b); bl_idx = np.repeat(np.arange(b), t); yv = Y.reshape(-1)
sse_rbd, _ = dummy_sse(onehot(tr_idx) + onehot(bl_idx), yv); show("dummy-regression SSE (treat+block)", sse_rbd); assert ap(sse_rbd, SSE, 1e-8)
# analyse as CRD (ignore blocks)
SSW_crd = SSBl + SSE; MSW_crd = SSW_crd / (Nn - t); Fcrd = MSTr / MSW_crd; show("RBD data analysed as CRD: MSW, F, p", (MSW_crd, Fcrd, stats.f.sf(Fcrd, t - 1, Nn - t)))
fo2 = stats.f_oneway(*[Y[:, j] for j in range(t)]); show("scipy f_oneway on columns", fo2); assert ap(Fcrd, fo2.statistic, 1e-9)
RE = ((b - 1) * MSBl + b * (t - 1) * MSE) / ((b * t - 1) * MSE); show("RE of RBD relative to CRD", RE); show("plain ratio MSW_crd/MSE", MSW_crd / MSE)  # formula is the textbook approximation, not identical to the ratio
show("RE (using MSW_crd/MSE)", MSW_crd / MSE)
# LSD for treatments in RBD
LSDr = stats.t.isf(.025, (t - 1) * (b - 1)) * math.sqrt(2 * MSE / b); show("RBD Fisher LSD value (12 df)", (stats.t.isf(.025, 12), LSDr))
for i, j in itertools.combinations(range(t), 2):
    dd = tm[j] - tm[i]; show(f"  RBD {lab[i]}-{lab[j]}: diff, >LSD?", (round(dd, 2), abs(dd) > LSDr))
# paired t-test equals RBD F for t=2
Y2 = Y[:, :2]; pt = stats.ttest_rel(Y2[:, 0], Y2[:, 1]); mt = Y2.mean(0); g2 = Y2.mean(); SSTr2 = b * ((mt - g2)**2).sum(); SSBl2 = 2 * ((Y2.mean(1) - g2)**2).sum(); SSE2 = ((Y2 - g2)**2).sum() - SSTr2 - SSBl2
show("t=2: paired t^2 == RBD F", (pt.statistic**2, SSTr2 / (SSE2 / (b - 1)))); assert ap(pt.statistic**2, SSTr2 / (SSE2 / (b - 1)), 1e-8)
# simulation: Type I rate of RBD F (no treatment effect, real block effects)
rng = np.random.default_rng(6); rej = 0; NS = 20000
for _ in range(NS):
    Z = rng.normal(0, 6, (5, 1)) + rng.normal(0, 1.2, (5, 4)); zm = Z.mean(); tt = Z.mean(0); bb = Z.mean(1)
    sstr = 5 * ((tt - zm)**2).sum(); ssbl = 4 * ((bb - zm)**2).sum(); sse = ((Z - zm)**2).sum() - sstr - ssbl; rej += (sstr / 3) / (sse / 12) > stats.f.isf(.05, 3, 12)
show("sim size of RBD F-test (nominal .05)", rej / NS)
# efficiency claim check: same simulation analysed as CRD -> power loss for effect tau
rng = np.random.default_rng(6); pw_rbd = pw_crd = 0
for _ in range(NS):
    Z = rng.normal(0, 6, (5, 1)) + np.array([0, 3, 5, 8])[None, :] + rng.normal(0, 1.2, (5, 4)); zm = Z.mean(); tt = Z.mean(0); bb = Z.mean(1)
    sstr = 5 * ((tt - zm)**2).sum(); ssbl = 4 * ((bb - zm)**2).sum(); sst = ((Z - zm)**2).sum(); sse = sst - sstr - ssbl
    pw_rbd += (sstr / 3) / (sse / 12) > stats.f.isf(.05, 3, 12); pw_crd += (sstr / 3) / ((sst - sstr) / 16) > stats.f.isf(.05, 3, 16)
show("sim power: analysed as RBD / as CRD", (pw_rbd / NS, pw_crd / NS))

# ===================== TWO-WAY with replication: 2 fertilisers x 3 water levels x 3 reps
T = np.array([[[22, 19, 18], [24, 26, 26], [29, 29, 27]], [[22, 21, 22], [29, 28, 33], [40, 41, 43]]], float); a, bq, r = T.shape; NN = a * bq * r
cm = T.mean(2); am = T.mean((1, 2)); bmq = T.mean((0, 2)); gm2 = T.mean(); show("cell means", cm); show("A means, B means, grand", (am, bmq, gm2))
SSA = bq * r * ((am - gm2)**2).sum(); SSBq = a * r * ((bmq - gm2)**2).sum(); SSAB = r * ((cm - am[:, None] - bmq[None, :] + gm2)**2).sum(); SSEq = ((T - cm[:, :, None])**2).sum(); SSTq = ((T - gm2)**2).sum()
show("SSA, SSB, SSAB, SSE, SST", (SSA, SSBq, SSAB, SSEq, SSTq)); assert ap(SSA + SSBq + SSAB + SSEq, SSTq, 1e-8)
dfA, dfB, dfAB, dfE = a - 1, bq - 1, (a - 1) * (bq - 1), a * bq * (r - 1); MSEq = SSEq / dfE
for nm, ss, df in (("A", SSA, dfA), ("B", SSBq, dfB), ("AxB", SSAB, dfAB)):
    show(f"F {nm}: MS, F, p, crit", (ss / df, ss / df / MSEq, stats.f.sf(ss / df / MSEq, df, dfE), stats.f.isf(.05, df, dfE)))
show("MSE, dfE", (MSEq, dfE))
ia = np.repeat(np.arange(a), bq * r); ib = np.tile(np.repeat(np.arange(bq), r), a); yy = T.reshape(-1)
sse_full, npf = dummy_sse(onehot(ia) + onehot(ib) + [x * z for x in onehot(ia) for z in onehot(ib)], yy); show("full-model dummy SSE == SSE, npar", (sse_full, npf)); assert ap(sse_full, SSEq, 1e-8)
sse_add, _ = dummy_sse(onehot(ia) + onehot(ib), yy); show("additive-model SSE - full SSE == SSAB", (sse_add - sse_full, SSAB)); assert ap(sse_add - sse_full, SSAB, 1e-8)
# simple effects of A at each B
for j in range(bq): show(f"simple effect A2-A1 at water level {j+1}", cm[1, j] - cm[0, j])
tcE = stats.t.isf(.025, dfE); se_cell = math.sqrt(MSEq / r); show("t crit (12), SE cell mean, LSD for cell means", (tcE, se_cell, tcE * math.sqrt(2 * MSEq / r)))
show("cell mean 95% CI half-width", tcE * se_cell)
# if interaction ignored (additive analysis): wrong error df
MSE_add = sse_add / (NN - 1 - dfA - dfB); show("additive-only MSE, FA, FB", (MSE_add, SSA / dfA / MSE_add, SSBq / dfB / MSE_add))
# a no-interaction example for the figure
cm0 = np.array([[20, 26, 28], [24, 30, 32.]]); show("no-interaction table cell means (parallel)", cm0)

# ===================== LATIN SQUARE 4x4
L = np.array([[0, 1, 2, 3], [1, 2, 3, 0], [2, 3, 0, 1], [3, 0, 1, 2]]); Z = np.array([[21, 25, 30, 29], [28, 31, 40, 25], [33, 39, 34, 32], [42, 33, 40, 40]], float); tl = 4; NL = 16
assert all(len(set(L[i])) == 4 and len(set(L[:, i])) == 4 for i in range(4))
gl = Z.mean(); rmn = Z.mean(1); cmn = Z.mean(0); tmn = np.array([Z[L == q].mean() for q in range(4)]); show("LSD row means, col means, treatment means, grand", (rmn, cmn, tmn, gl))
SSRw = tl * ((rmn - gl)**2).sum(); SSCl = tl * ((cmn - gl)**2).sum(); SSTl = tl * ((tmn - gl)**2).sum(); SSTotl = ((Z - gl)**2).sum(); SSEl = SSTotl - SSRw - SSCl - SSTl
show("LSD SSRow, SSCol, SSTreat, SSE, SST", (SSRw, SSCl, SSTl, SSEl, SSTotl)); dfE_l = (tl - 1) * (tl - 2); MSEl = SSEl / dfE_l
show("LSD MS treat, MS row, MS col, MSE", (SSTl / 3, SSRw / 3, SSCl / 3, MSEl))
for nm, ss in (("treatment", SSTl), ("row", SSRw), ("column", SSCl)): show(f"LSD F {nm}, p", (ss / 3 / MSEl, stats.f.sf(ss / 3 / MSEl, 3, dfE_l)))
show("crit F(3,6)", stats.f.isf(.05, 3, 6))
ir = np.repeat(np.arange(4), 4); ic = np.tile(np.arange(4), 4); it = L.reshape(-1); zz = Z.reshape(-1)
sse_l, npl = dummy_sse(onehot(ir) + onehot(ic) + onehot(it), zz); show("LSD dummy-regression SSE, npar (1+3+3+3=10)", (sse_l, npl)); assert ap(sse_l, SSEl, 1e-8) and npl == 10
# analysed as RBD with rows as blocks (ignore columns)
SSE_rows = SSEl + SSCl; dfr = 9; MSE_rows = SSE_rows / dfr; show("rows-as-blocks RBD: MSE (9df), F treat, p", (MSE_rows, SSTl / 3 / MSE_rows, stats.f.sf(SSTl / 3 / MSE_rows, 3, 9)))
sse_rbd_rows, _ = dummy_sse(onehot(ir) + onehot(it), zz); show("check via dummy regression (rows+treat)", sse_rbd_rows); assert ap(sse_rbd_rows, SSE_rows, 1e-8)
RE_l = MSE_rows / MSEl; RE_f = (SSCl / 3 + (tl - 2) * MSEl) / ((tl - 1) * MSEl); show("RE(LSD vs RBD with rows) exact, formula", (RE_l, RE_f))
# columns-as-blocks and CRD
SSE_cols = SSEl + SSRw; show("cols-as-blocks MSE, F", (SSE_cols / 9, SSTl / 3 / (SSE_cols / 9)))
SSE_crd = SSEl + SSRw + SSCl; show("CRD on same data: MSE (12 df), F, p", (SSE_crd / 12, SSTl / 3 / (SSE_crd / 12), stats.f.sf(SSTl / 3 / (SSE_crd / 12), 3, 12)))
LSDl = stats.t.isf(.025, dfE_l) * math.sqrt(2 * MSEl / tl); show("LSD design: t(6), Fisher LSD", (stats.t.isf(.025, 6), LSDl))
for i, j in itertools.combinations(range(4), 2): show(f"  LSq {lab[i]}-{lab[j]}: diff, >LSD?", (round(tmn[j] - tmn[i], 2), abs(tmn[j] - tmn[i]) > LSDl))
# run-count comparison for 4 treatments x 4 rows x 4 cols
show("full factorial 4x4x4 runs vs Latin square runs", (4 * 4 * 4, 16))
# number of 4x4 Latin squares
cnt = 0
for perm in itertools.permutations(range(4), 4):
    pass
def count_latin(n):
    sq = []
    def rec(rw):
        nonlocal sq
        if rw == n: return 1
        tot = 0
        for p_ in itertools.permutations(range(n)):
            if all(all(p_[c] != sq[r_][c] for r_ in range(rw)) for c in range(n)):
                sq.append(p_); tot += rec(rw + 1); sq.pop()
        return tot
    return rec(0)
show("number of 4x4 Latin squares", count_latin(4)); assert count_latin(4) == 576
# simulation: Latin square F size with real row/column effects
rng = np.random.default_rng(12); rej = 0; NS = 20000
for _ in range(NS):
    W = rng.normal(0, 5, (4, 1)) + rng.normal(0, 4, (1, 4)) + rng.normal(0, 1.2, (4, 4)); wm = W.mean(); sr = 4 * ((W.mean(1) - wm)**2).sum(); sc = 4 * ((W.mean(0) - wm)**2).sum()
    st = 4 * ((np.array([W[L == q].mean() for q in range(4)]) - wm)**2).sum(); se_ = ((W - wm)**2).sum() - sr - sc - st; rej += (st / 3) / (se_ / 6) > stats.f.isf(.05, 3, 6)
show("sim size of Latin-square F-test", rej / NS)
print("ALL MODULE 5 NUMERIC CHECKS PASSED")
