"""Independent numeric checks for every worked example in the Module 2 notes (scipy + exact formulas + simulation)."""
import math
import numpy as np
from scipy import stats, special, integrate
ap = lambda a, b, t=5e-5: abs(a - b) < t
rng = np.random.default_rng(1)
def show(k, v): print(f"{k:38s}", v)

# --- Bernoulli / Binomial: n=10, p=0.1
b = stats.binom(10, .1)
show("bin P(X=2)", b.pmf(2)); assert ap(b.pmf(2), 45 * .01 * .9**8) and ap(b.pmf(2), 0.19371)
show("bin P(X<=1)", b.cdf(1)); assert ap(b.cdf(1), .9**10 + 10 * .1 * .9**9) and ap(b.cdf(1), 0.73610)
assert ap(b.mean(), 1) and ap(b.var(), .9)
show("bin(4,.5) pmf", [stats.binom(4, .5).pmf(k) * 16 for k in range(5)])   # 1 4 6 4 1
# n=10 bernoulli sum check by simulation
sim = (rng.random((200000, 10)) < .1).sum(1); show("sim mean/var", (sim.mean(), sim.var()))
# mean of binomial from definition
assert ap(sum(k * b.pmf(k) for k in range(11)), 1.0) and ap(sum(k * k * b.pmf(k) for k in range(11)) - 1, .9)
# P(at least one defective)
show("1-0.9^10", 1 - .9**10); assert ap(1 - .9**10, 0.65132)
# --- Geometric p=0.2 (trials until first success)
g = stats.geom(.2)
show("geom P(5)", g.pmf(5)); assert ap(g.pmf(5), .8**4 * .2) and ap(g.pmf(5), 0.08192)
show("geom P(X>5)", g.sf(5)); assert ap(g.sf(5), .8**5) and ap(g.sf(5), 0.32768)
assert ap(g.mean(), 5) and ap(g.var(), 20)
assert ap(g.sf(8) / g.sf(3), g.sf(5))
show("geom P(X<=3)", g.cdf(3)); assert ap(g.cdf(3), 1 - .8**3) and ap(1 - .8**3, 0.488)
# --- Negative binomial: r=3, p=0.4, X = trial of 3rd success
def nb_pmf(x, r, p): return math.comb(x - 1, r - 1) * p**r * (1 - p)**(x - r)
show("nb P(X=6)", nb_pmf(6, 3, .4)); assert ap(nb_pmf(6, 3, .4), 0.13824)
assert ap(stats.nbinom(3, .4).pmf(3), nb_pmf(6, 3, .4))   # scipy counts failures: x-r = 3
assert ap(sum(nb_pmf(x, 3, .4) for x in range(3, 400)), 1)
mean = sum(x * nb_pmf(x, 3, .4) for x in range(3, 600)); var = sum(x * x * nb_pmf(x, 3, .4) for x in range(3, 600)) - mean**2
show("nb mean/var", (mean, var)); assert ap(mean, 7.5, 1e-6) and ap(var, 11.25, 1e-5)
show("nb P(X<=5)", sum(nb_pmf(x, 3, .4) for x in range(3, 6)))   # P(at most 5 trials)
assert ap(sum(nb_pmf(x, 3, .4) for x in range(3, 6)), 0.31744)
# sum of 3 geometric(0.4) sim
s3 = stats.geom(.4).rvs((200000, 3), random_state=2).sum(1); show("sim sum 3 geom mean/var", (s3.mean(), s3.var()))
# --- Poisson
pl = stats.poisson(3)
show("pois P(0)", pl.pmf(0)); assert ap(pl.pmf(0), math.exp(-3)) and ap(pl.pmf(0), 0.049787, 1e-6)
show("pois P(X>=2)", pl.sf(1)); assert ap(pl.sf(1), 1 - math.exp(-3) * 4) and ap(pl.sf(1), 0.80085, 1e-5)
p6 = stats.poisson(6); show("pois(6) P(X<=4)", p6.cdf(4)); assert ap(p6.cdf(4), 0.28506, 1e-5)
show("pois(6) P(X=6)", p6.pmf(6))
ba = stats.binom(100, .04); pa = stats.poisson(4)
show("binom(100,.04) P(3), pois(4) P(3)", (ba.pmf(3), pa.pmf(3)))
show("binom P(X<=2), pois P(X<=2)", (ba.cdf(2), pa.cdf(2)))
# binom limit demonstration n p fixed
for n in (10, 100, 1000): show(f"binom({n},{4/n}) P(2)", stats.binom(n, 4 / n).pmf(2))
show("pois(4) P(2)", pa.pmf(2))
# --- Uniform(2,8)
u = stats.uniform(2, 6); show("unif P(3<X<5)", u.cdf(5) - u.cdf(3)); assert ap(u.cdf(5) - u.cdf(3), 1 / 3)
assert ap(u.mean(), 5) and ap(u.var(), 3)
show("unif P(X>6.5)", u.sf(6.5)); assert ap(u.sf(6.5), 1.5 / 6)
# --- Normal N(500, 20^2)
nm = stats.norm(500, 20)
show("P(X>530)", nm.sf(530)); assert ap(nm.sf(530), 0.0668, 1e-4)
show("P(470<X<520)", nm.cdf(520) - nm.cdf(470)); assert ap(nm.cdf(520) - nm.cdf(470), 0.7745, 1e-4)
show("90th pct", nm.ppf(.9)); assert ap(nm.ppf(.9), 525.63, 5e-3)
show("Phi(1), Phi(1.5), Phi(-1.5)", (stats.norm.cdf(1), stats.norm.cdf(1.5), stats.norm.cdf(-1.5)))
assert ap(stats.norm.cdf(1), 0.8413, 1e-4) and ap(stats.norm.cdf(1.5), 0.9332, 1e-4)
show("rule 68/95/99.7", [stats.norm.cdf(k) - stats.norm.cdf(-k) for k in (1, 2, 3)])
show("z for 0.95,0.975,0.995", [stats.norm.ppf(q) for q in (.95, .975, .995)])
show("P(Z<1.25)", stats.norm.cdf(1.25)); assert ap(stats.norm.cdf(1.25), 0.8944, 1e-4)
# linear combination
show("N sum: X1+X2 sd", math.sqrt(2) * 20)
# sum of two independent N(500,20^2): P(X1+X2>1060)
show("P(X1+X2>1060)", stats.norm(1000, 20 * math.sqrt(2)).sf(1060))
# --- Exponential rate 0.5
e = stats.expon(scale=2)
show("exp P(X>3)", e.sf(3)); assert ap(e.sf(3), math.exp(-1.5)) and ap(e.sf(3), 0.22313, 1e-5)
show("exp P(1<X<4)", e.cdf(4) - e.cdf(1)); assert ap(e.cdf(4) - e.cdf(1), math.exp(-.5) - math.exp(-2)) and ap(math.exp(-.5) - math.exp(-2), 0.47119, 1e-5)
assert ap(e.sf(5) / e.sf(2), e.sf(3)) and ap(e.mean(), 2) and ap(e.var(), 4)
show("exp median", e.median()); assert ap(e.median(), 2 * math.log(2))
# poisson-exponential link: rate 3/min, P(no event in 0.5 min) = exp(-1.5)
show("pois(1.5) P0, exp(3) P(T>.5)", (stats.poisson(1.5).pmf(0), stats.expon(scale=1 / 3).sf(.5)))
# --- Gamma alpha=3 rate=2
gm = stats.gamma(3, scale=.5)
show("gamma(3,2) mean/var", (gm.mean(), gm.var())); assert ap(gm.mean(), 1.5) and ap(gm.var(), .75)
show("gamma P(X<=1)", gm.cdf(1)); assert ap(gm.cdf(1), 1 - 5 * math.exp(-2)) and ap(1 - 5 * math.exp(-2), 0.32332, 1e-5)
assert ap(1 - stats.poisson(2).cdf(2), gm.cdf(1))   # P(at least 3 events in 1 unit at rate 2)
show("Gamma(1/2) vs sqrt(pi)", (special.gamma(.5), math.sqrt(math.pi))); assert ap(special.gamma(5), 24)
show("Gamma(1.5)", special.gamma(1.5)); assert ap(special.gamma(1.5), math.sqrt(math.pi) / 2)
s3e = stats.expon(scale=.5).rvs((300000, 3), random_state=3).sum(1); show("sim sum3 exp mean/var", (s3e.mean(), s3e.var()))
# --- Weibull k=2, scale=100
w = stats.weibull_min(2, scale=100)
show("weib P(X>80)", w.sf(80)); assert ap(w.sf(80), math.exp(-.64)) and ap(math.exp(-.64), 0.52729, 1e-5)
show("weib median", w.median()); assert ap(w.median(), 100 * math.sqrt(math.log(2)), 1e-9) and ap(w.median(), 83.255, 1e-3)
show("weib mean/var", (w.mean(), w.var())); assert ap(w.mean(), 88.623, 1e-3) and ap(w.var(), 2146.02, 5e-2)
h = lambda x, k, lam: (k / lam) * (x / lam)**(k - 1)
show("hazard at 50, 100 (k=2)", (h(50, 2, 100), h(100, 2, 100)))   # 0.01, 0.02
show("weib P(X>80 | X>50)", w.sf(80) / w.sf(50), ); show("exp-like check P(X>30)", w.sf(30))
show("weib k=1 equals exp", (stats.weibull_min(1, scale=100).sf(70), math.exp(-.7)))
show("weib k=0.5,3 mean", (stats.weibull_min(.5, scale=100).mean(), stats.weibull_min(3, scale=100).mean()))
# --- CLT: bulbs exp mean 1000 sd 1000, n=36
mu, sd, n = 1000, 1000, 36
z = (1100 - mu) / (sd / math.sqrt(n)); show("CLT z, approx P(mean>1100)", (z, stats.norm.sf(z))); assert ap(z, .6) and ap(stats.norm.sf(z), 0.2743, 1e-4)
exact = stats.gamma(n, scale=mu / n).sf(1100); show("exact (gamma) P(mean>1100)", exact)
for nn in (1, 2, 5, 30): show(f"skew of mean exp n={nn}", stats.gamma(nn).stats('s'))
show("sum of 40 dice P(sum>150)", None)
dice_mu, dice_var = 3.5, 35 / 12
show("dice sum n=40 mean, sd", (40 * dice_mu, math.sqrt(40 * dice_var)))
zz = (150.5 - 140) / math.sqrt(40 * dice_var)
conv = np.array([1.0]); die = np.ones(6) / 6
for _ in range(40): conv = np.convolve(conv, die)   # index k -> sum 40+k
exact_dice = conv[150 - 40 + 1:].sum()
show("dice: exact P(S>150), CLT cc", (exact_dice, stats.norm.sf(zz)))
# --- continuity correction: Bin(20, 0.5) P(X<=12)
bb = stats.binom(20, .5)
cc = stats.norm.cdf((12.5 - 10) / math.sqrt(5)); nocc = stats.norm.cdf((12 - 10) / math.sqrt(5))
show("bin(20,.5) P(X<=12) exact, cc, no cc", (bb.cdf(12), cc, nocc))
assert ap(bb.cdf(12), 0.86841, 1e-4) and ap(cc, 0.8683, 2e-4) and ap(nocc, 0.8145, 2e-4)
b2 = stats.binom(100, .3); m2, s2 = 30, math.sqrt(21)
show("bin(100,.3) P(25<=X<=35) exact, cc", (b2.cdf(35) - b2.cdf(24), stats.norm.cdf((35.5 - m2) / s2) - stats.norm.cdf((24.5 - m2) / s2)))
show("bin(100,.3) P(X=30) exact, cc", (b2.pmf(30), stats.norm.cdf(.5 / s2) - stats.norm.cdf(-.5 / s2)))
bp = stats.poisson(25); show("pois(25) P(X>=30) exact, cc", (bp.sf(29), stats.norm.sf((29.5 - 25) / 5)))
# --- Chi-square, t, F
show("chi2 crit .05 df5", stats.chi2.isf(.05, 5)); assert ap(stats.chi2.isf(.05, 5), 11.0705, 1e-3)
show("chi2 mean/var df5", (stats.chi2(5).mean(), stats.chi2(5).var()))
show("chi2 .95 and .05 df9", (stats.chi2.isf(.95, 9), stats.chi2.isf(.05, 9)))
show("t crit .025 df10, df9, df1, inf", (stats.t.isf(.025, 10), stats.t.isf(.025, 9), stats.t.isf(.025, 1), stats.norm.isf(.025)))
assert ap(stats.t.isf(.025, 10), 2.2281, 1e-3) and ap(stats.t.isf(.025, 9), 2.2622, 1e-3)
show("t var df5", stats.t(5).var()); assert ap(stats.t(5).var(), 5 / 3)
show("F crit .05 (5,10), (10,5)", (stats.f.isf(.05, 5, 10), stats.f.isf(.05, 10, 5)))
assert ap(stats.f.isf(.05, 5, 10), 3.3258, 1e-3)
show("F lower .05 (5,10) = 1/F upper (10,5)", (stats.f.ppf(.05, 5, 10), 1 / stats.f.isf(.05, 10, 5)))
show("F mean df2=10", stats.f(5, 10).mean()); assert ap(stats.f(5, 10).mean(), 10 / 8)
# (n-1)S^2/sigma^2 ~ chi2_{n-1}: n=10 sigma=2 P(S^2>2*4... ) -> P(S^2 > 7.2) = P(chi2_9 > 9*7.2/4=16.2)
show("P(S^2>7.2), n=10, sigma^2=4", stats.chi2.sf(9 * 7.2 / 4, 9))
# simulation of relations
x = rng.normal(size=(300000, 9)); chi = (x**2).sum(1); show("sim chi2_9 mean/var", (chi.mean(), chi.var()))
t_ = rng.normal(size=300000) / np.sqrt(chi / 9); show("sim t_9 P(|T|>2.262)", (np.abs(t_) > 2.2622).mean())
sm = rng.normal(5, 2, size=(200000, 10)); tt = (sm.mean(1) - 5) / (sm.std(1, ddof=1) / math.sqrt(10)); show("sim t P(|T|>2.262)", (np.abs(tt) > 2.2622).mean())
show("sim (n-1)S^2/s^2 mean/var (df 9: 9,18)", (((9 * sm.var(1, ddof=1)) / 4).mean(), ((9 * sm.var(1, ddof=1)) / 4).var()))

# --- extras used in the notes
show("N(500,20^2), n=4: P(Xbar>520)", stats.norm(500, 10).sf(520)); assert ap(stats.norm(500, 10).sf(520), 0.02275, 1e-5)
show("coverage if z=1.96 used with t_9", 1 - 2 * stats.t.sf(1.96, 9)); assert ap(1 - 2 * stats.t.sf(1.96, 9), 0.9185, 5e-4)
show("t_{.025,10}^2 vs F_{.05}(1,10)", (stats.t.isf(.025, 10)**2, stats.f.isf(.05, 1, 10))); assert ap(stats.t.isf(.025, 10)**2, stats.f.isf(.05, 1, 10), 1e-6)
show("chi2 P(X>16.2), df 9", stats.chi2.sf(16.2, 9))
show("E[Z^4]", integrate.quad(lambda z: z**4 * stats.norm.pdf(z), -12, 12)[0]); assert ap(integrate.quad(lambda z: z**4 * stats.norm.pdf(z), -12, 12)[0], 3, 1e-6)
show("chi2_1 = Gamma(1/2, rate 1/2) check pdf at 2", (stats.chi2.pdf(2, 1), stats.gamma.pdf(2, .5, scale=2)))
show("Gamma(a+1)=a Gamma(a), a=3.7", (special.gamma(4.7), 3.7 * special.gamma(3.7)))
show("dice: z cc", zz); assert ap(stats.norm.sf(zz), 0.16550, 1e-4)
show("var sum 40 dice", 40 * dice_var)
show("exp mean via integral", integrate.quad(lambda x: x * .5 * math.exp(-.5 * x), 0, np.inf)[0]); show("exp E[X^2]", integrate.quad(lambda x: x * x * .5 * math.exp(-.5 * x), 0, np.inf)[0])
show("unif E[X^2] (2,8) vs (a^2+ab+b^2)/3", (integrate.quad(lambda x: x * x / 6, 2, 8)[0], (4 + 16 + 64) / 3))
show("weib S(50), hazard check", (w.sf(50), math.exp(-.25)))
show("Poisson mean/var by sums (lam=3)", (sum(k * pl.pmf(k) for k in range(80)), sum(k * k * pl.pmf(k) for k in range(80)) - 9))
show("geom mean by sum", sum(k * g.pmf(k) for k in range(1, 500)))
show("N sum P(X1+X2>1060) z", 60 / (20 * math.sqrt(2)))
print("ALL MODULE 2 NUMERIC CHECKS PASSED")
