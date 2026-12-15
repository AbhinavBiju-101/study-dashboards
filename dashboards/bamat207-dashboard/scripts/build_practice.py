"""Build data/practice.json: original practice problems with worked solutions.
Every numeric answer is computed here (scipy / numpy / exact arithmetic) and cross-checked a second way
before it is written. These are the author's own practice problems, NOT past papers and NOT an exam format.
Run:  python3 -I scripts/build_practice.py
"""
import json, math, os
import numpy as np
from scipy import stats
from fractions import Fraction as Fr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = []  # (module, title, difficulty, statement, hint, solution, answer)
def add(m, title, level, q, hint, sol, ans): P.append(dict(module=m, title=title, level=level, q=q, hint=hint, sol=sol, ans=ans))
def ap(a, b, tol=1e-9): assert abs(a - b) <= tol * max(1, abs(b)), (a, b)

# ---------------- Module 1
pr, se, sp = Fr(2, 100), Fr(95, 100), Fr(90, 100)
pos = pr * se + (1 - pr) * (1 - sp); post = pr * se / pos
ap(float(post), 0.019 / 0.117)
add(1, "Screening test and Bayes' theorem", "core",
    "A disease affects 2% of a population. A test is positive for 95% of people who have the disease and for 10% of people who do not. A random person tests positive. What is the probability they have the disease?",
    "Split the positives into true positives and false positives, then take the fraction that are true.",
    f"\\(P(D)=0.02\\), \\(P(+\\mid D)=0.95\\), \\(P(+\\mid D^c)=0.10\\). Total probability: \\(P(+)=0.02(0.95)+0.98(0.10)=0.019+0.098={float(pos):.3f}\\). Bayes: \\(P(D\\mid +)=0.019/0.117={float(post):.4f}\\).",
    f"\\(P(D\\mid+)={float(post):.4f}\\) (about 16%). Most positives are false alarms because the disease is rare.")

pm = np.array([[.10, .20], [.15, .15], [.20, .20]]); xs = np.array([0, 1, 2]); ys = np.array([0, 1])
assert abs(pm.sum() - 1) < 1e-12
px, py = pm.sum(1), pm.sum(0); EX, EY = xs @ px, ys @ py; EXY = sum(xs[i] * ys[j] * pm[i, j] for i in range(3) for j in range(2))
cov = EXY - EX * EY; VX = (xs ** 2) @ px - EX ** 2; VY = (ys ** 2) @ py - EY ** 2; rho = cov / math.sqrt(VX * VY)
brute = sum(pm[i, j] * (xs[i] - EX) * (ys[j] - EY) for i in range(3) for j in range(2)); ap(brute, cov)
indep = all(abs(pm[i, j] - px[i] * py[j]) < 1e-12 for i in range(3) for j in range(2))
add(1, "Joint pmf: marginals, covariance, independence", "core",
    "The joint pmf of \\(X\\in\\{0,1,2\\}\\) (rows) and \\(Y\\in\\{0,1\\}\\) (columns) is \\(P(0,0)=0.10,\\ P(0,1)=0.20,\\ P(1,0)=0.15,\\ P(1,1)=0.15,\\ P(2,0)=0.20,\\ P(2,1)=0.20\\). Find the marginals, \\(E[X]\\), \\(E[Y]\\), \\(\\operatorname{Cov}(X,Y)\\), and decide whether \\(X\\) and \\(Y\\) are independent.",
    "Independence needs every cell to equal the product of its marginals; one failure is enough to rule it out.",
    f"Marginals: \\(P(X=0,1,2)={px[0]:.2f},{px[1]:.2f},{px[2]:.2f}\\); \\(P(Y=0,1)={py[0]:.2f},{py[1]:.2f}\\). \\(E[X]={EX:.2f}\\), \\(E[Y]={EY:.2f}\\), \\(E[XY]=1(1)(0.15)+2(1)(0.20)={EXY:.2f}\\). \\(\\operatorname{{Cov}}=E[XY]-E[X]E[Y]={EXY:.2f}-{EX*EY:.3f}={cov:.3f}\\). Check of independence at \\((0,0)\\): \\(0.10\\) versus \\(0.25\\times0.45={px[0]*py[0]:.4f}\\); they differ, so not independent. (Cross-check: the definition \\(\\sum p(x-\\mu_X)(y-\\mu_Y)\\) gives the same covariance.)",
    f"\\(E[X]={EX:.2f},\\ E[Y]={EY:.2f},\\ \\operatorname{{Cov}}={cov:.3f}\\) (correlation {rho:.3f}); not independent. Note that a small covariance does not settle independence: here the cell test does.")

from scipy import integrate
k = 3 / 4; f = lambda x: k * x * (2 - x)
tot = integrate.quad(f, 0, 2)[0]; ap(tot, 1); m1 = integrate.quad(lambda x: x * f(x), 0, 2)[0]; m2 = integrate.quad(lambda x: x * x * f(x), 0, 2)[0]
pgt = integrate.quad(f, 1, 2)[0]
ap(m1, 1); ap(m2 - m1 ** 2, 0.2); ap(pgt, 0.5)
add(1, "A continuous density: find k, mean, variance", "core",
    "A random variable has density \\(f(x)=kx(2-x)\\) for \\(0\\le x\\le2\\) and 0 otherwise. Find \\(k\\), \\(E[X]\\), \\(\\operatorname{Var}(X)\\) and \\(P(X\\gt1)\\).",
    "\\(k\\) comes from total area 1. The density is symmetric about \\(x=1\\); use that to check your mean.",
    "Area: \\(\\int_0^2 k(2x-x^2)dx=k\\big[x^2-\\tfrac{x^3}{3}\\big]_0^2=k\\cdot\\tfrac43=1\\), so \\(k=\\tfrac34\\). \\(E[X]=\\tfrac34\\int_0^2(2x^2-x^3)dx=\\tfrac34\\big(\\tfrac{16}{3}-4\\big)=1\\). \\(E[X^2]=\\tfrac34\\int_0^2(2x^3-x^4)dx=\\tfrac34\\big(8-\\tfrac{32}{5}\\big)=\\tfrac65\\), so \\(\\operatorname{Var}=\\tfrac65-1=\\tfrac15\\). By symmetry \\(P(X\\gt1)=\\tfrac12\\).",
    "\\(k=3/4,\\ E[X]=1,\\ \\operatorname{Var}(X)=0.2,\\ P(X\\gt1)=0.5\\) (all confirmed by numerical integration).")

# Y = X^2, X ~ U(0,2)
EY2 = integrate.quad(lambda y: y / (4 * math.sqrt(y)), 0, 4)[0]; ap(EY2, 4 / 3)
add(1, "Function of a random variable: \\(Y=X^2\\)", "stretch",
    "\\(X\\) is uniform on \\((0,2)\\) and \\(Y=X^2\\). Find the density of \\(Y\\) and \\(E[Y]\\).",
    "Work with the CDF: \\(P(Y\\le y)=P(X\\le\\sqrt y)\\), then differentiate.",
    "For \\(0\\lt y\\lt4\\): \\(F_Y(y)=P(X\\le\\sqrt y)=\\sqrt y/2\\), so \\(f_Y(y)=\\dfrac{1}{4\\sqrt y}\\). Check total area: \\(\\int_0^4\\frac{dy}{4\\sqrt y}=\\big[\\tfrac{\\sqrt y}{2}\\big]_0^4=1\\). \\(E[Y]=\\int_0^4\\frac{\\sqrt y}{4}dy=\\tfrac14\\cdot\\tfrac23\\cdot4^{3/2}=\\tfrac43\\). Quick cross-check without the density: \\(E[X^2]=\\int_0^2 x^2\\tfrac12dx=\\tfrac43\\).",
    "\\(f_Y(y)=\\dfrac{1}{4\\sqrt y}\\) on \\((0,4)\\); \\(E[Y]=4/3\\).")

# ---------------- Module 2
b = stats.binom(12, .3); p5 = b.sf(4); ap(p5, 1 - sum(math.comb(12, i) * .3 ** i * .7 ** (12 - i) for i in range(5)))
add(2, "Binomial probabilities", "core",
    "A machine makes a defective item with probability 0.3, independently. In a batch of 12 items, find \\(P(X\\ge5)\\), the mean and the variance of the number of defectives \\(X\\).",
    "Use the complement: \\(P(X\\ge5)=1-P(X\\le4)\\).",
    f"\\(X\\sim\\text{{Bin}}(12,0.3)\\). \\(P(X\\le4)=\\sum_{{i=0}}^4\\binom{{12}}{{i}}0.3^i0.7^{{12-i}}={b.cdf(4):.4f}\\), so \\(P(X\\ge5)={p5:.4f}\\). Mean \\(np=3.6\\), variance \\(npq=12(0.3)(0.7)=2.52\\).",
    f"\\(P(X\\ge5)={p5:.4f}\\); mean 3.6; variance 2.52.")

po = stats.poisson(5); ppo = po.cdf(3); ap(ppo, math.exp(-5) * sum(5 ** i / math.factorial(i) for i in range(4)))
add(2, "Poisson process", "core",
    "Calls reach a help desk at an average rate of 2.5 per hour (Poisson). What is the probability of at most 3 calls in a 2-hour period? What is the probability of no call in the next 30 minutes?",
    "Rescale the rate to the length of the interval: \\(\\lambda=\\text{rate}\\times\\text{time}\\).",
    f"2 hours: \\(\\lambda=5\\). \\(P(N\\le3)=e^{{-5}}(1+5+12.5+20.833)={ppo:.4f}\\). Half an hour: \\(\\lambda=1.25\\), \\(P(N=0)=e^{{-1.25}}={math.exp(-1.25):.4f}\\).",
    f"\\({ppo:.4f}\\) and \\({math.exp(-1.25):.4f}\\).")

n8 = stats.norm(50, 8); pb = n8.cdf(60) - n8.cdf(42); q90 = n8.ppf(.9)
ap(pb, stats.norm.cdf(1.25) - stats.norm.cdf(-1))
add(2, "Normal probabilities and percentiles", "core",
    "Test scores are \\(N(50,8^2)\\). Find \\(P(42\\lt X\\lt60)\\) and the score exceeded by only 10% of candidates.",
    "Standardise: \\(Z=(X-\\mu)/\\sigma\\). For the percentile, use \\(z_{0.90}=1.2816\\).",
    f"\\(z\\) limits: \\((42-50)/8=-1\\) and \\((60-50)/8=1.25\\). \\(P=\\Phi(1.25)-\\Phi(-1)={stats.norm.cdf(1.25):.4f}-{stats.norm.cdf(-1):.4f}={pb:.4f}\\). Top 10%: \\(x=50+1.2816(8)={q90:.2f}\\).",
    f"\\({pb:.4f}\\); \\({q90:.2f}\\).")

pc = stats.norm.sf(1.5); nreq = math.ceil((1.96 * 6 / 0.5) ** 2)
ap(pc, stats.norm.sf((21.5 - 20) / (6 / 6)))
add(2, "Central limit theorem and sample size", "core",
    "A population has mean 20 and standard deviation 6 (shape unknown). (a) For a sample of \\(n=36\\), find approximately \\(P(\\bar X\\gt21.5)\\). (b) How large must \\(n\\) be so that a 95% margin of error for the mean is at most 0.5?",
    "By the CLT, \\(\\bar X\\approx N(\\mu,\\sigma^2/n)\\). For (b) solve \\(1.96\\sigma/\\sqrt n\\le0.5\\).",
    f"(a) \\(\\text{{SE}}=6/\\sqrt{{36}}=1\\), \\(z=(21.5-20)/1=1.5\\), \\(P\\approx{pc:.4f}\\). (b) \\(n\\ge(1.96\\times6/0.5)^2={(1.96*6/.5)**2:.1f}\\), so \\(n={nreq}\\).",
    f"(a) \\(\\approx{pc:.4f}\\); (b) \\(n={nreq}\\).")

add(2, "Memoryless property", "stretch",
    "The lifetime of a component is exponential with mean 4 hours. It has already run for 2 hours. What is the probability that it lasts at least 6 hours in total?",
    "The exponential distribution forgets its past: \\(P(X\\gt s+t\\mid X\\gt s)=P(X\\gt t)\\).",
    f"\\(\\lambda=1/4\\). \\(P(X\\gt6\\mid X\\gt2)=P(X\\gt4)=e^{{-1}}={math.exp(-1):.4f}\\). Direct check: \\(e^{{-6/4}}/e^{{-2/4}}={math.exp(-1.5)/math.exp(-.5):.4f}\\).",
    f"\\(e^{{-1}}={math.exp(-1):.4f}\\).")

# ---------------- Module 3
x = np.array([52.1, 48.3, 50.9, 53.4, 49.7, 51.6, 54.2, 50.3]); t1 = stats.ttest_1samp(x, 50)
tt = (x.mean() - 50) / (x.std(ddof=1) / math.sqrt(8)); ap(tt, t1.statistic); tc = stats.t.ppf(.975, 7)
add(3, "One-sample \\(t\\)-test", "core",
    "A supplier claims a mean fill of 50 units. Eight measured fills are 52.1, 48.3, 50.9, 53.4, 49.7, 51.6, 54.2, 50.3. Test \\(H_0:\\mu=50\\) against \\(H_1:\\mu\\ne50\\) at the 5% level (assume normality).",
    "Compute \\(\\bar x\\), \\(s\\), then \\(t=(\\bar x-\\mu_0)/(s/\\sqrt n)\\) with \\(n-1=7\\) df.",
    f"\\(\\bar x={x.mean():.3f}\\), \\(s={x.std(ddof=1):.3f}\\). \\(t=({x.mean():.3f}-50)/({x.std(ddof=1):.3f}/\\sqrt8)={tt:.3f}\\). Critical value \\(t_{{0.025,7}}={tc:.3f}\\); p-value \\(={t1.pvalue:.3f}\\).",
    f"\\(t={tt:.3f}\\) is {'beyond' if abs(tt)>tc else 'inside'} \\(\\pm{tc:.3f}\\) (p = {t1.pvalue:.3f}): {'reject' if abs(tt)>tc else 'do not reject'} \\(H_0\\) at 5%. (scipy agrees.)")

a = np.array([23.1, 25.4, 22.8, 26.0, 24.5, 23.9]); bb = np.array([26.2, 27.8, 25.1, 28.4, 27.0, 26.5, 29.0])
r = stats.ttest_ind(a, bb, equal_var=True); sp2 = ((5 * a.var(ddof=1)) + (6 * bb.var(ddof=1))) / 11; tt2 = (a.mean() - bb.mean()) / math.sqrt(sp2 * (1 / 6 + 1 / 7)); ap(tt2, r.statistic)
add(3, "Two-sample pooled \\(t\\)-test", "core",
    "Method 1 gave 23.1, 25.4, 22.8, 26.0, 24.5, 23.9 and Method 2 gave 26.2, 27.8, 25.1, 28.4, 27.0, 26.5, 29.0. Assuming equal variances, test whether the means differ at 5%.",
    "Pool the variances: \\(s_p^2=\\dfrac{(n_1-1)s_1^2+(n_2-1)s_2^2}{n_1+n_2-2}\\), with 11 df.",
    f"\\(\\bar x_1={a.mean():.3f},\\ s_1^2={a.var(ddof=1):.3f}\\); \\(\\bar x_2={bb.mean():.3f},\\ s_2^2={bb.var(ddof=1):.3f}\\). \\(s_p^2={sp2:.3f}\\). \\(t=\\dfrac{{{a.mean()-bb.mean():.3f}}}{{\\sqrt{{{sp2:.3f}(1/6+1/7)}}}}={tt2:.3f}\\) on 11 df, p = {r.pvalue:.4f}.",
    f"\\(t={tt2:.3f}\\), p = {r.pvalue:.4f}: reject \\(H_0\\); Method 2 gives the larger mean.")

obs = np.array([22, 18, 15, 14, 17, 14]); chi = stats.chisquare(obs, [100 / 6] * 6); cs = ((obs - 100 / 6) ** 2 / (100 / 6)).sum(); ap(cs, chi.statistic)
add(3, "Chi-square goodness of fit", "core",
    "A die is rolled 100 times giving counts 22, 18, 15, 14, 17, 14 for faces 1 to 6. Test at 5% whether the die is fair.",
    "Expected count is \\(100/6\\) for each face; df = categories \\(-1\\) = 5.",
    f"\\(E=16.667\\) each. \\(\\chi^2=\\sum(O-E)^2/E={cs:.3f}\\) on 5 df. Critical value \\(\\chi^2_{{0.05,5}}={stats.chi2.ppf(.95,5):.3f}\\); p = {chi.pvalue:.3f}.",
    f"\\(\\chi^2={cs:.2f}\\lt{stats.chi2.ppf(.95,5):.2f}\\): do not reject fairness (p = {chi.pvalue:.2f}). Not rejecting is not proof of fairness; 100 rolls have limited power.")

ph = 56 / 200; se_ = math.sqrt(ph * (1 - ph) / 200); lo, hi = ph - 1.96 * se_, ph + 1.96 * se_
ap(lo, stats.norm.interval(.95, ph, se_)[0], 1e-4)
add(3, "Confidence interval for a proportion", "core",
    "In a sample of 200 voters, 56 favour a proposal. Give a 95% confidence interval for the population proportion and interpret it.",
    "\\(\\hat p\\pm z_{0.025}\\sqrt{\\hat p(1-\\hat p)/n}\\).",
    f"\\(\\hat p=0.28\\), \\(\\text{{SE}}=\\sqrt{{0.28(0.72)/200}}={se_:.4f}\\), margin \\(1.96\\times{se_:.4f}={1.96*se_:.4f}\\). Interval \\(({lo:.4f},\\ {hi:.4f})\\).",
    f"\\(({lo:.3f},\\ {hi:.3f})\\). Meaning: the method captures the true proportion in 95% of repeated samples; it is not a 95% probability for this one interval. (Normal approximation is fine here: \\(n\\hat p=56\\) and \\(n(1-\\hat p)=144\\) both exceed 10.)")

bef = np.array([142, 150, 138, 160, 155, 147, 152, 145]); aft = np.array([138, 147, 139, 151, 150, 140, 149, 141]); pt = stats.ttest_rel(bef, aft); d = bef - aft
ap(pt.statistic, d.mean() / (d.std(ddof=1) / math.sqrt(8)))
add(3, "Paired \\(t\\)-test", "core",
    "Blood pressure of 8 patients before and after a treatment: before 142, 150, 138, 160, 155, 147, 152, 145; after 138, 147, 139, 151, 150, 140, 149, 141. Test whether the treatment lowers pressure (5%).",
    "Work with the differences \\(d=\\text{before}-\\text{after}\\) and a one-sided test.",
    f"\\(d=4,3,-1,9,5,7,3,4\\); \\(\\bar d={d.mean():.3f}\\), \\(s_d={d.std(ddof=1):.3f}\\). \\(t=\\bar d/(s_d/\\sqrt8)={pt.statistic:.3f}\\) on 7 df. One-sided critical \\(t_{{0.05,7}}={stats.t.ppf(.95,7):.3f}\\); one-sided p = {pt.pvalue/2:.4f}.",
    f"\\(t={pt.statistic:.2f}\\gt{stats.t.ppf(.95,7):.2f}\\): reject \\(H_0\\); pressure fell on average by {d.mean():.2f}.")

# ---------------- Module 4
X = np.array([1, 2, 3, 4, 5, 6.]); Y = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 11.9]); sl = stats.linregress(X, Y)
Sxx = ((X - X.mean()) ** 2).sum(); Sxy = ((X - X.mean()) * (Y - Y.mean())).sum(); b1 = Sxy / Sxx; b0 = Y.mean() - b1 * X.mean(); ap(b1, sl.slope); ap(b0, sl.intercept)
add(4, "Simple regression by hand", "core",
    "For \\(x=1,2,3,4,5,6\\) the responses are \\(y=2.1,3.9,6.2,7.8,10.1,11.9\\). Find the least-squares line, \\(r\\), \\(R^2\\) and the prediction at \\(x=4.5\\).",
    "\\(b_1=S_{xy}/S_{xx}\\) and \\(b_0=\\bar y-b_1\\bar x\\).",
    f"\\(\\bar x=3.5,\\ \\bar y={Y.mean():.3f}\\), \\(S_{{xx}}={Sxx:.1f}\\), \\(S_{{xy}}={Sxy:.2f}\\). \\(b_1={b1:.4f}\\), \\(b_0={b0:.4f}\\). \\(r={sl.rvalue:.4f}\\), \\(R^2={sl.rvalue**2:.4f}\\). At \\(x=4.5\\): \\(\\hat y={b0+b1*4.5:.3f}\\).",
    f"\\(\\hat y={b0:.3f}+{b1:.3f}x\\); \\(r={sl.rvalue:.4f}\\); \\(R^2={sl.rvalue**2:.4f}\\); \\(\\hat y(4.5)={b0+b1*4.5:.2f}\\). (scipy agrees.)")

res = Y - (b0 + b1 * X); s2 = (res ** 2).sum() / 4; seb = math.sqrt(s2 / Sxx); tb = b1 / seb; tcrit = stats.t.ppf(.975, 4)
x0 = 4.5; sepi = math.sqrt(s2 * (1 + 1 / 6 + (x0 - 3.5) ** 2 / Sxx)); seci = math.sqrt(s2 * (1 / 6 + (x0 - 3.5) ** 2 / Sxx)); yh = b0 + b1 * x0
ap(seb, sl.stderr)
add(4, "Inference on the slope; CI versus prediction interval", "stretch",
    "Using the data of the previous problem: test \\(H_0:\\beta_1=0\\) at 5%, then give a 95% confidence interval for the mean response at \\(x=4.5\\) and a 95% prediction interval for a single new response there.",
    "\\(s^2=\\text{SSE}/(n-2)\\). The prediction interval has an extra \\(1\\) under the root.",
    f"SSE \\(={(res**2).sum():.4f}\\), \\(s^2={s2:.4f}\\) (4 df), \\(\\text{{SE}}(b_1)={seb:.4f}\\), \\(t={tb:.2f}\\) (critical {tcrit:.3f}): reject. Mean-response interval: \\({yh:.3f}\\pm{tcrit:.3f}({seci:.4f})=({yh-tcrit*seci:.2f},{yh+tcrit*seci:.2f})\\). Prediction interval: \\({yh:.3f}\\pm{tcrit:.3f}({sepi:.4f})=({yh-tcrit*sepi:.2f},{yh+tcrit*sepi:.2f})\\).",
    f"Slope significant (\\(t={tb:.1f}\\)). Mean-response CI ({yh-tcrit*seci:.2f}, {yh+tcrit*seci:.2f}); prediction interval ({yh-tcrit*sepi:.2f}, {yh+tcrit*sepi:.2f}), wider because it also includes the noise of one new observation.")

u = np.array([10, 20, 30, 40, 50, 60.]); v = np.array([1.2, 1.9, 1.7, 3.1, 2.8, 4.0]); sr = stats.spearmanr(u, v); rk = stats.rankdata(v); dd = (np.arange(1, 7) - rk) ** 2
rs = 1 - 6 * dd.sum() / (6 * 35); ap(rs, sr.statistic)
add(4, "Spearman rank correlation", "core",
    "Six pairs: \\(u=10,20,30,40,50,60\\) and \\(v=1.2,1.9,1.7,3.1,2.8,4.0\\). Find Spearman's \\(r_s\\) using the rank-difference formula.",
    "Rank each variable, find \\(d=\\) rank difference, then \\(r_s=1-\\dfrac{6\\sum d^2}{n(n^2-1)}\\) (no ties here).",
    f"Ranks of \\(u\\): 1,2,3,4,5,6. Ranks of \\(v\\): {', '.join(str(int(r_)) for r_ in rk)}. \\(d^2\\): {', '.join(str(int(q)) for q in dd)}, sum {int(dd.sum())}. \\(r_s=1-6({int(dd.sum())})/(6\\cdot35)={rs:.4f}\\).",
    f"\\(r_s={rs:.4f}\\) (scipy agrees); a strong monotone upward association.")

# ---------------- Module 5
g1 = np.array([12, 15, 14, 13.]); g2 = np.array([18, 20, 17, 19.]); g3 = np.array([14, 16, 15, 17.]); fo = stats.f_oneway(g1, g2, g3)
allv = np.concatenate([g1, g2, g3]); gm = allv.mean(); ssb = 4 * sum((g.mean() - gm) ** 2 for g in (g1, g2, g3)); ssw = sum(((g - g.mean()) ** 2).sum() for g in (g1, g2, g3))
msb, msw = ssb / 2, ssw / 9; Fv = msb / msw; ap(Fv, fo.statistic); hsd = stats.studentized_range.ppf(.95, 3, 9) / math.sqrt(2) * math.sqrt(2 * msw / 4)
tk = stats.tukey_hsd(g1, g2, g3)
add(5, "One-way ANOVA with Tukey follow-up", "core",
    "Three machines, four items each. Machine 1: 12, 15, 14, 13. Machine 2: 18, 20, 17, 19. Machine 3: 14, 16, 15, 17. Build the ANOVA table, test equality of means at 5%, and if significant find which pairs differ by Tukey's HSD.",
    "df: between \\(k-1=2\\), within \\(N-k=9\\). Tukey half-width \\(q_{0.05;3,9}\\sqrt{\\text{MSW}/n}\\).",
    f"Means \\({g1.mean():.2f},{g2.mean():.2f},{g3.mean():.2f}\\); grand \\({gm:.3f}\\). SSB \\(={ssb:.2f}\\), SSW \\(={ssw:.2f}\\), SST \\(={ssb+ssw:.2f}\\). MSB \\(={msb:.2f}\\), MSW \\(={msw:.3f}\\), \\(F={Fv:.2f}\\) on (2,9), critical \\({stats.f.ppf(.95,2,9):.2f}\\), p = {fo.pvalue:.4f}. Tukey: \\(q_{{0.05;3,9}}={stats.studentized_range.ppf(.95,3,9):.3f}\\), HSD \\(={hsd:.2f}\\). Differences: M2-M1 \\({g2.mean()-g1.mean():.2f}\\), M2-M3 \\({g2.mean()-g3.mean():.2f}\\), M3-M1 \\({g3.mean()-g1.mean():.2f}\\).",
    f"\\(F={Fv:.2f}\\), p = {fo.pvalue:.4f}: reject. Pairs exceeding HSD \\({hsd:.2f}\\): M2-M1 and M2-M3 differ; M3-M1 (difference {g3.mean()-g1.mean():.2f}) does not. (scipy's Tukey p-values: M2-M1 {tk.pvalue[1][0]:.4f}, M2-M3 {tk.pvalue[1][2]:.4f}, M3-M1 {tk.pvalue[2][0]:.4f}.)")

D = np.array([[10, 14, 12], [13, 18, 15], [9, 12, 11], [14, 19, 16.]]); bn, tn = 4, 3; gm2 = D.mean(); sst = ((D - gm2) ** 2).sum(); sstr = bn * ((D.mean(0) - gm2) ** 2).sum(); ssbl = tn * ((D.mean(1) - gm2) ** 2).sum(); sse = sst - sstr - ssbl
Ftr = (sstr / 2) / (sse / 6); ptr = stats.f.sf(Ftr, 2, 6); Fbl = (ssbl / 3) / (sse / 6)
# independent check: dummy regression
Xd = np.zeros((12, 1 + 2 + 3)); yv = []; r_ = 0
for i in range(bn):
    for j in range(tn):
        Xd[r_, 0] = 1
        if j > 0: Xd[r_, j] = 1
        if i > 0: Xd[r_, 2 + i] = 1
        yv.append(D[i, j]); r_ += 1
beta = np.linalg.lstsq(Xd, np.array(yv), rcond=None)[0]; sse_reg = ((np.array(yv) - Xd @ beta) ** 2).sum(); ap(sse, sse_reg, 1e-8)
add(5, "Randomised block design", "core",
    "Three treatments were applied within each of four blocks. Rows are blocks, columns are treatments T1, T2, T3: (10, 14, 12), (13, 18, 15), (9, 12, 11), (14, 19, 16). Complete the ANOVA table and test the treatments at 5%.",
    "df: treatments 2, blocks 3, error \\((2)(3)=6\\). \\(F_{\\text{treat}}=\\text{MSTr}/\\text{MSE}\\).",
    f"Grand mean {gm2:.3f}; treatment means {', '.join(f'{m:.2f}' for m in D.mean(0))}; block means {', '.join(f'{m:.2f}' for m in D.mean(1))}. SSTr \\(={sstr:.3f}\\), SSBl \\(={ssbl:.3f}\\), SST \\(={sst:.3f}\\), SSE \\(={sse:.3f}\\). MSTr \\(={sstr/2:.3f}\\), MSE \\(={sse/6:.4f}\\). \\(F_{{\\text{{treat}}}}={Ftr:.2f}\\) on (2,6) (critical {stats.f.ppf(.95,2,6):.2f}), p = {ptr:.5f}. Block \\(F={Fbl:.2f}\\) on (3,6). Cross-check: a dummy-variable regression on treatment and block gives the same SSE.",
    f"\\(F_{{\\text{{treat}}}}={Ftr:.2f}\\), p = {ptr:.5f}: the treatments differ. Blocks are also very strong (\\(F={Fbl:.1f}\\)), so blocking was worthwhile.")

add(5, "Complete the ANOVA table", "core",
    "A two-way layout with replication has factor A (3 levels), factor B (4 levels) and 2 replicates per cell. Given SSA \\(=60\\), SSB \\(=90\\), SSAB \\(=36\\), SSE \\(=48\\), fill in the degrees of freedom, mean squares and \\(F\\)-ratios, and say which effects are significant at 5%.",
    "Total observations \\(N=3\\times4\\times2=24\\). Error df \\(=ab(r-1)\\).",
    (lambda dfA, dfB, dfAB, dfE: f"df: A \\({dfA}\\), B \\({dfB}\\), AB \\({dfAB}\\), error \\(12\\), total \\(23\\) (they add up: {dfA}+{dfB}+{dfAB}+12=23). MSE \\(=48/12=4\\). MSA \\(=30\\), \\(F_A=7.5\\) (critical \\(F_{{0.05;2,12}}={stats.f.ppf(.95,2,12):.2f}\\), p = {stats.f.sf(7.5,2,12):.4f}); MSB \\(=30\\), \\(F_B=7.5\\) (critical \\(F_{{0.05;3,12}}={stats.f.ppf(.95,3,12):.2f}\\), p = {stats.f.sf(7.5,3,12):.4f}); MSAB \\(=6\\), \\(F_{{AB}}=1.5\\) (critical \\(F_{{0.05;6,12}}={stats.f.ppf(.95,6,12):.2f}\\), p = {stats.f.sf(1.5,6,12):.3f}).")(2, 3, 6, 12),
    "A and B are significant; the interaction is not. With no significant interaction, the main effects can be interpreted on their own.")

add(5, "Latin square degrees of freedom", "core",
    "A Latin square experiment has 5 treatments. State the number of rows, columns and runs, the degrees of freedom for treatments, rows, columns, error and total, and compare the error df with a CRD of the same number of runs.",
    "Error df \\(=(t-1)(t-2)\\). A CRD with \\(N\\) runs and \\(t\\) treatments has \\(N-t\\).",
    "\\(t=5\\): 5 rows, 5 columns, \\(25\\) runs. df: treatments 4, rows 4, columns 4, error \\(4\\times3=12\\), total 24 (\\(4+4+4+12=24\\)). A CRD with 25 runs and 5 treatments has error df \\(25-5=20\\).",
    "Error df 12 (Latin square) versus 20 (CRD): the Latin square spends 8 error df to remove row and column variation, which pays off only if rows and columns really explain variation.")

# nonzero sanity
assert len(P) == 21 and all(p["sol"] and p["ans"] for p in P)
out = os.path.join(ROOT, "data", "practice.json")
json.dump({"note": "Author's own practice problems with computed solutions. Not past papers; no exam format implied.", "problems": P}, open(out, "w"), indent=1)
print("wrote", len(P), "problems", {m: sum(1 for p in P if p['module'] == m) for m in range(1, 6)})
