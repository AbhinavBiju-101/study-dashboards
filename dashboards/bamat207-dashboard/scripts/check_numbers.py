"""Independent numeric checks of every worked example in the Module 1 notes (exact fractions / numerical integration)."""
from fractions import Fraction as F
from itertools import product
import numpy as np
from scipy import integrate

# 1.1 two dice
om = list(product(range(1, 7), repeat=2))
A = {w for w in om if sum(w) == 7}; B = {w for w in om if 6 in w}
assert len(A) == 6 and len(B) == 11 and len(A & B) == 2
assert F(len(A | B), 36) == F(15, 36) == F(5, 12)
assert F(36 - len(B), 36) == F(25, 36)
# reliability
assert abs((0.04 + 0.03 - 0.01) - 0.06) < 1e-12
# 1.2 conditional + independence
assert F(len(A & B), len(B)) == F(2, 11)
E = {w for w in om if w[0] % 2 == 0}
assert F(len(E & A), 36) == F(len(E), 36) * F(len(A), 36) == F(1, 12)
# total probability / Bayes suppliers
pri = [F(1, 2), F(3, 10), F(1, 5)]; dr = [F(2, 100), F(3, 100), F(5, 100)]
pd = sum(p * d for p, d in zip(pri, dr)); assert pd == F(29, 1000)
post = [p * d / pd for p, d in zip(pri, dr)]; print("supplier posteriors", [float(x) for x in post]); assert sum(post) == 1
# 1.3 diagnostic
pf, se, fa = F(1, 100), F(95, 100), F(4, 100)
pa = se * pf + fa * (1 - pf); post1 = se * pf / pa
print("P(alarm)", float(pa), "P(fault|alarm)", float(post1), post1)
assert pa == F(491, 10000) and post1 == F(95, 491)
post2 = se**2 * pf / (se**2 * pf + fa**2 * (1 - pf)); print("two alarms", float(post2), post2)
# 2.1 coins
coins = list(product("HT", repeat=3)); pm = {k: F(sum(1 for c in coins if c.count("H") == k), 8) for k in range(4)}
assert pm == {0: F(1, 8), 1: F(3, 8), 2: F(3, 8), 3: F(1, 8)}
# 2.2 p(x)=x/10
px = {x: F(x, 10) for x in range(1, 5)}; assert sum(px.values()) == 1 and px[3] + px[4] == F(7, 10)
# 2.3 f=x^2/9
f = lambda x: x**2 / 9
assert abs(integrate.quad(f, 0, 3)[0] - 1) < 1e-12
assert abs(integrate.quad(f, 1, 2)[0] - 7 / 27) < 1e-12
# 4.1-4.3
Ex = sum(x * p for x, p in px.items()); Ex2 = sum(x * x * p for x, p in px.items()); Ex3 = sum(x**3 * p for x, p in px.items())
print("E,E2,E3,Var", Ex, Ex2, Ex3, Ex2 - Ex**2); assert Ex == 3 and Ex2 == 10 and Ex2 - Ex**2 == 1
m1 = integrate.quad(lambda x: x * f(x), 0, 3)[0]; m2 = integrate.quad(lambda x: x**2 * f(x), 0, 3)[0]
print("cont", m1, m2, m2 - m1**2); assert abs(m1 - 2.25) < 1e-12 and abs(m2 - 5.4) < 1e-12 and abs(m2 - m1**2 - 0.3375) < 1e-12
# 3.x joint table
J = {(0, 0): F(12, 100), (0, 1): F(8, 100), (0, 2): F(0), (1, 0): F(10, 100), (1, 1): F(30, 100), (1, 2): F(10, 100),
     (2, 0): F(3, 100), (2, 1): F(12, 100), (2, 2): F(15, 100)}
assert sum(J.values()) == 1
pX = {x: sum(J[x, y] for y in range(3)) for x in range(3)}; pY = {y: sum(J[x, y] for x in range(3)) for y in range(3)}
print("pX", pX, "pY", pY)
assert pX == {0: F(1, 5), 1: F(1, 2), 2: F(3, 10)} and pY == {0: F(1, 4), 1: F(1, 2), 2: F(1, 4)}
assert sum(J[x, x] for x in range(3)) == F(57, 100)
print("Y|X=2", [float(J[2, y] / pX[2]) for y in range(3)], "X|Y=1", [float(J[x, 1] / pY[1]) for x in range(3)])
assert J[0, 2] != pX[0] * pY[2]
EX = sum(x * p for x, p in pX.items()); EY = sum(y * p for y, p in pY.items()); EXY = sum(x * y * p for (x, y), p in J.items())
VX = sum(x * x * p for x, p in pX.items()) - EX**2; VY = sum(y * y * p for y, p in pY.items()) - EY**2
cov = EXY - EX * EY; rho = float(cov) / float(VX * VY) ** .5
print("EX,EY,EXY,cov,VX,VY,rho", EX, EY, EXY, cov, VX, VY, rho)
assert (EX, EY, EXY, cov, VX, VY) == (F(11, 10), 1, F(134, 100), F(24, 100), F(49, 100), F(1, 2))
S = {}
for (x, y), p in J.items(): S[x + y] = S.get(x + y, 0) + p
ES = sum(s * p for s, p in S.items()); VS = sum(s * s * p for s, p in S.items()) - ES**2
print("Var(X+Y)", VS, VX + VY + 2 * cov); assert VS == VX + VY + 2 * cov == F(147, 100)
# continuous joint f=x+y
fj = lambda y, x: x + y
assert abs(integrate.dblquad(fj, 0, 1, 0, 1)[0] - 1) < 1e-12
assert abs(integrate.dblquad(fj, 0, 1, 0, lambda x: 1 - x)[0] - 1 / 3) < 1e-9
ex = integrate.dblquad(lambda y, x: x * fj(y, x), 0, 1, 0, 1)[0]; exx = integrate.dblquad(lambda y, x: x * y * fj(y, x), 0, 1, 0, 1)[0]
ex2 = integrate.dblquad(lambda y, x: x * x * fj(y, x), 0, 1, 0, 1)[0]
c = exx - ex * ex; r = c / (ex2 - ex**2); print("cont joint", ex, exx, c, ex2 - ex**2, r)
assert abs(ex - 7 / 12) < 1e-12 and abs(exx - 1 / 3) < 1e-12 and abs(c + 1 / 144) < 1e-12 and abs(r + 1 / 11) < 1e-12
# P(Y>1/2 | X=1/2): f(y|x)=(x+y)/(x+1/2) at x=.5 -> (.5+y)/1
assert abs(integrate.quad(lambda y: (0.5 + y) / 1.0, 0.5, 1)[0] - 0.625) < 1e-12
# 4.5 Y=X^2 uncorrelated
xs = [-1, 0, 1]; cv = sum(x * x * x for x in xs) / 3 - (sum(xs) / 3) * (sum(x * x for x in xs) / 3); assert cv == 0
# 5.1
pxd = {-2: F(1, 10), -1: F(1, 5), 0: F(3, 10), 1: F(1, 4), 2: F(3, 20)}; assert sum(pxd.values()) == 1
py = {}
for x, p in pxd.items(): py[x * x] = py.get(x * x, 0) + p
print("pY", py); assert py == {0: F(3, 10), 1: F(9, 20), 4: F(1, 4)}
EY1 = sum(y * p for y, p in py.items()); assert EY1 == sum(x * x * p for x, p in pxd.items()) == F(29, 20)
# 5.2 f=2x, Y=X^2 -> U(0,1);  U(-1,1) -> Y=X^2
rng = np.random.default_rng(0); u = rng.random(400000); X = np.sqrt(u)  # inverse cdf of F=x^2
Y = X**2; print("KS-ish mean/var of Y", Y.mean(), Y.var(), "(U(0,1): .5, .0833)")
Xu = rng.uniform(-1, 1, 400000); Yu = Xu**2
for yy in (0.09, 0.25, 0.49): print("F_Y(%.2f) sim %.4f  sqrt %.4f" % (yy, (Yu <= yy).mean(), yy**.5))
assert abs(integrate.quad(lambda y: y / (2 * y**.5), 0, 1)[0] - 1 / 3) < 1e-12
# 5.3 
assert abs(integrate.quad(lambda y: (y - 1)**2 / 72, 1, 7)[0] - 1) < 1e-12
assert abs(integrate.quad(lambda y: 1 / y, 1, np.e)[0] - 1) < 1e-12
Xe = rng.random(400000); Ye = np.exp(Xe); print("Y=e^X: P(Y<=2) sim", (Ye <= 2).mean(), " exact ln2", np.log(2))
print("ALL NUMERIC CHECKS PASSED")
