"""Independent numeric checks for every worked example in the Module 3 notes."""
import math
import numpy as np
from scipy import stats
ap = lambda a, b, t=5e-4: abs(a - b) < t
def show(k, v): print(f"{k:44s}", v)
Phi, sf, ppf = stats.norm.cdf, stats.norm.sf, stats.norm.ppf

# ---- 1.2 errors: H0 mu=100 vs H1 mu=104, sigma=10
for n, expect_pow in ((25, .6387), (64, .9400)):
    se = 10 / math.sqrt(n); crit = 100 + ppf(.95) * se
    beta = Phi((crit - 104) / se); show(f"n={n}: se, crit xbar, beta, power", (se, crit, beta, 1 - beta))
    assert ap(1 - beta, expect_pow, 1.5e-3)
# power at several mu for n=25 (two values used in text)
se = 2; crit = 100 + ppf(.95) * se
for mu in (100, 102, 104, 106, 108): show(f"power n=25 at mu={mu}", sf((crit - mu) / se))
# type I check by simulation
rng = np.random.default_rng(5); x = rng.normal(100, 10, (200000, 25)).mean(1); show("sim alpha (should be .05)", (x > crit).mean())
x = rng.normal(104, 10, (200000, 25)).mean(1); show("sim power at 104", (x > crit).mean())
# ---- 1.3 / 2.1 z-test: H0 mu=500, sigma=8, n=36, xbar=502.8
z = (502.8 - 500) / (8 / 6); show("z", z); assert ap(z, 2.1)
show("p two-sided, right-tail", (2 * sf(z), sf(z))); assert ap(2 * sf(z), .0357, 1e-4)
show("p one-sided H1 mu>500", sf(z))
show("z crit .05 two, .01 two, .05 one", (ppf(.975), ppf(.995), ppf(.95)))
# ---- 2.1 two-sample z
x1, n1, s1, x2, n2, s2 = 52.3, 40, 6, 49.8, 50, 7
se = math.sqrt(s1**2 / n1 + s2**2 / n2); z = (x1 - x2) / se; show("2-sample z: se, z, p2, p1", (se, z, 2 * sf(z), sf(z)))
assert ap(se, 1.3711, 1e-3) and ap(z, 1.8234, 1e-3) and ap(2 * sf(z), .0682, 5e-4)
# ---- 2.1 proportion
ph, p0, n = 18 / 200, .05, 200; se0 = math.sqrt(p0 * (1 - p0) / n); z = (ph - p0) / se0
show("prop: phat, se0, z, p right", (ph, se0, z, sf(z))); assert ap(z, 2.5955, 1e-3) and ap(sf(z), .00472, 1e-4)
# ---- 2.2 one-sample t
n, xb, s, mu0 = 10, 48.2, 3.1, 50; se = s / math.sqrt(n); t = (xb - mu0) / se
p = 2 * stats.t.sf(abs(t), n - 1); show("t1: se, t, p, crit", (se, t, p, stats.t.isf(.025, 9)))
assert ap(t, -1.8362, 1e-3) and ap(p, .0996, 1e-3)
# ---- 2.2 pooled two-sample
n1, x1, s1, n2, x2, s2 = 8, 24.1, 2.0, 10, 21.9, 2.4
sp2 = ((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2); sp = math.sqrt(sp2); se = sp * math.sqrt(1 / n1 + 1 / n2); t = (x1 - x2) / se
p = 2 * stats.t.sf(t, 16); show("pooled: sp2, sp, se, t, p, crit", (sp2, sp, se, t, p, stats.t.isf(.025, 16)))
assert ap(sp2, 4.99, 1e-3) and ap(t, 2.0765, 2e-3) and ap(p, .0543, 1e-3)
r = stats.ttest_ind_from_stats(x1, s1, n1, x2, s2, n2, equal_var=True); show("scipy pooled", (r.statistic, r.pvalue))
rw = stats.ttest_ind_from_stats(x1, s1, n1, x2, s2, n2, equal_var=False); show("scipy Welch", (rw.statistic, rw.pvalue))
# ---- 2.2 paired
before = np.array([84, 91, 78, 88, 95, 82]); after = np.array([80, 85, 77, 82, 90, 79]); d = before - after
show("paired d, mean, sd", (d, d.mean(), d.std(ddof=1)))
tp = d.mean() / (d.std(ddof=1) / math.sqrt(6)); pp = 2 * stats.t.sf(tp, 5); show("paired t, p", (tp, pp, stats.t.isf(.025, 5)))
rr = stats.ttest_rel(before, after); show("scipy paired", (rr.statistic, rr.pvalue)); assert ap(tp, rr.statistic, 1e-9)
ri = stats.ttest_ind(before, after); show("(wrong) independent t on same data", (ri.statistic, ri.pvalue))
ci_d = d.mean() + np.array([-1, 1]) * stats.t.isf(.025, 5) * d.std(ddof=1) / math.sqrt(6); show("paired 95% CI", ci_d)
# ---- 2.3 F test
n1, v1, n2, v2 = 10, 18.5, 8, 7.9; F = v1 / v2
pu = stats.f.sf(F, n1 - 1, n2 - 1); show("F, p two-sided, crit upper .025 (9,7), lower", (F, 2 * pu, stats.f.isf(.025, 9, 7), stats.f.ppf(.025, 9, 7)))
assert ap(F, 2.3418, 1e-3)
show("pooled-t check for F data: crit .05 (9,7)", stats.f.isf(.05, 9, 7))
# ---- 3.1 chi-square GOF die
obs = np.array([25, 17, 15, 23, 24, 16]); exp = np.full(6, 20.); chi = ((obs - exp)**2 / exp).sum()
show("die chi2, p, crit", (chi, stats.chi2.sf(chi, 5), stats.chi2.isf(.05, 5))); assert ap(chi, 5.0) and ap(stats.chi2.sf(chi, 5), .4159, 1e-3)
# GOF Poisson estimated lambda
lam = .8; pr = [stats.poisson.pmf(0, lam), stats.poisson.pmf(1, lam), stats.poisson.pmf(2, lam), stats.poisson.sf(2, lam)]; e = 200 * np.array(pr)
# 80*1+26*2+8*3+1*4 = 160 events in 200 intervals -> lambda-hat = 0.8
o = np.array([85, 80, 26, 9]); chi = ((o - e)**2 / e).sum(); show("Poisson gof: exp, chi2, df2 p, crit", (e, chi, stats.chi2.sf(chi, 2), stats.chi2.isf(.05, 2)))
assert o.sum() == 200 and (e >= 5).all() and 80 + 52 + 24 + 4 == 160
assert ap(chi, 1.4668, 1e-3) and ap(stats.chi2.sf(chi, 2), .4803, 1e-3) and ap(stats.chi2.sf(chi, 3), .6900, 1e-3)
show("same chi2 if df wrongly 3 -> p", stats.chi2.sf(chi, 3))
# ---- 3.2 independence
T = np.array([[90, 30, 10], [70, 40, 20]]); chi2, p, dof, E = stats.chi2_contingency(T, correction=False)
show("indep: chi2, p, dof, E", (chi2, p, dof, E.tolist())); assert dof == 2 and ap(chi2, 7.2619, 1e-3) and ap(p, .0265, 1e-3)
resid = (T - E) / np.sqrt(E); show("std residuals", resid.round(2).tolist())
show("Cramer V", math.sqrt(chi2 / (T.sum() * 1)))
# 2x2 with Yates not needed; sanity: 2x2 chi2 equals z^2 for two proportions
T2 = np.array([[30, 70], [45, 55]]); c2 = stats.chi2_contingency(T2, correction=False)
p1, p2, n1, n2 = .30, .45, 100, 100; pp_ = (30 + 45) / 200; z2 = (p1 - p2) / math.sqrt(pp_ * (1 - pp_) * (1 / n1 + 1 / n2)); show("2x2 chi2 vs z^2", (c2[0], z2**2))
# ---- 4 CIs
xb, sig, n = 502.8, 8, 36; m = ppf(.975) * sig / math.sqrt(n); show("CI z", (xb - m, xb + m, m)); assert ap(m, 2.6133, 1e-3)
n, xb, s = 10, 48.2, 3.1; m = stats.t.isf(.025, 9) * s / math.sqrt(n); show("CI t", (xb - m, xb + m, m)); assert ap(m, 2.2174, 1e-3)
ph, n = .09, 200; se = math.sqrt(ph * (1 - ph) / n); m = ppf(.975) * se; show("CI prop", (ph - m, ph + m, se, m))
show("n for E=2 sigma=8 95%", ((1.96 * 8 / 2)**2, math.ceil((ppf(.975) * 8 / 2)**2)))
show("n for p=.5, E=.03", ((1.96 / .03)**2 * .25, math.ceil((ppf(.975) / .03)**2 * .25)))
show("n for 99%, E=2, sigma=8", math.ceil((ppf(.995) * 8 / 2)**2))
show("width ratio n=25 vs 100", math.sqrt(100 / 25))
# 90/95/99 multipliers
show("z 90/95/99", (ppf(.95), ppf(.975), ppf(.995)))
# ---- coverage simulation (figure and text): N(100,10^2), n=25, 95% z-interval and t-interval
rng = np.random.default_rng(11); X = rng.normal(100, 10, (100000, 25)); xb = X.mean(1)
cov_z = (np.abs(xb - 100) <= 1.96 * 2).mean(); show("coverage z-interval, sigma known", cov_z)
sd = X.std(1, ddof=1); cov_t = (np.abs(xb - 100) <= stats.t.isf(.025, 24) * sd / 5).mean(); show("coverage t-interval", cov_t)
cov_zbad = (np.abs(xb - 100) <= 1.96 * sd / 5).mean(); show("coverage using 1.96 with s, n=25", cov_zbad)
X5 = rng.normal(100, 10, (100000, 5)); xb5 = X5.mean(1); sd5 = X5.std(1, ddof=1)
show("coverage using 1.96 with s, n=5", (np.abs(xb5 - 100) <= 1.96 * sd5 / math.sqrt(5)).mean())
# duality: test rejects iff CI excludes mu0 (check on random data)
ok = True
for _ in range(2000):
    smp = rng.normal(52, 6, 12); mu0 = 50; t_ = (smp.mean() - mu0) / (smp.std(ddof=1) / math.sqrt(12)); rej = abs(t_) > stats.t.isf(.025, 11)
    m_ = stats.t.isf(.025, 11) * smp.std(ddof=1) / math.sqrt(12); out = not (smp.mean() - m_ <= mu0 <= smp.mean() + m_); ok &= (rej == out)
show("duality holds on 2000 random samples", ok); assert ok
# 20 intervals for the figure
rng = np.random.default_rng(3); X = rng.normal(100, 10, (20, 25)); xb = X.mean(1); m = 1.96 * 2
miss = [(i, round(v, 2)) for i, v in enumerate(xb) if abs(v - 100) > m]; show("figure: 20 intervals, misses", miss)
# ---- extra independent checks used in the notes
show("exact binomial P(X>=18), n=200, p=.05", stats.binom.sf(17, 200, .05))
show("scipy chisquare die", stats.chisquare([25, 17, 15, 23, 24, 16]))
_v1, _v2 = 2.0**2 / 8, 2.4**2 / 10; show("Welch df", (_v1 + _v2)**2 / (_v1**2 / 7 + _v2**2 / 9))
show("t crit 9 df .05 one-sided", stats.t.isf(.05, 9))
show("t one-sample one-sided p (H1 mu<50)", stats.t.cdf(-1.8362, 9))
show("pooled t one-sided p", stats.t.sf(2.0763, 16))
show("normal approx p for 2-sample z one-sided", sf(1.8233))
# Type I rate when p-value rule used: simulate 2-sided t test under H0
rng = np.random.default_rng(9); smp = rng.normal(50, 6, (20000, 12)); tt = stats.ttest_1samp(smp, 50, axis=1); show("sim Type I rate of 5% t-test", (tt.pvalue <= .05).mean())
show("z interval 99% for mean (502.8, 8, 36)", (502.8 - ppf(.995) * 8 / 6, 502.8 + ppf(.995) * 8 / 6))
show("90% z interval", (502.8 - ppf(.95) * 8 / 6, 502.8 + ppf(.95) * 8 / 6))
show("power n=25 at mu 100.. two-sided approx at 104", sf((100 + 1.96 * 2 - 104) / 2) + Phi((100 - 1.96 * 2 - 104) / 2))
_F2 = 2.4**2 / 2.0**2; show("F for pooled-t example (1.44, df 9,7), p2", (_F2, 2 * stats.f.sf(_F2, 9, 7))); assert ap(2 * stats.f.sf(_F2, 9, 7), .6450, 1e-3)
show("F reciprocal check: P(F9,7>2.3418) vs P(F7,9<1/2.3418)", (stats.f.sf(2.34177, 9, 7), stats.f.cdf(1 / 2.34177, 7, 9)))
print("ALL MODULE 3 NUMERIC CHECKS PASSED")
