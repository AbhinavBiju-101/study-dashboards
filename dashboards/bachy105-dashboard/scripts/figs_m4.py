"""Generate Module 4 SVG figures into templates/m4/*.svg"""
import math, pathlib
OUT = pathlib.Path(__file__).parent.parent / "templates" / "m4"; OUT.mkdir(exist_ok=True)
def pts(xs, ys): return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
def w(n, b): (OUT / f"{n}.svg").write_text(b, encoding="utf-8")
g = lambda x, mu, fwhm: math.exp(-0.5 * ((x - mu) / (fwhm / 2.3548)) ** 2)

# 1. Calibration curve (Fe2+-phenanthroline)
CX = lambda c: 80 + c * 85; CY = lambda a: 250 - a * 220
xs = [0, 1, 2, 3, 4, 5]; ys = [0.000, 0.197, 0.394, 0.590, 0.790, 0.980]
w("fig_calib", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Calibration curve of absorbance versus concentration">
<line x1="80" y1="20" x2="80" y2="250" stroke="#333" stroke-width="2"/><line x1="80" y1="250" x2="560" y2="250" stroke="#333" stroke-width="2"/>
<line x1="{CX(0)}" y1="{CY(0)}" x2="{CX(5.2):.1f}" y2="{CY(1.0244):.1f}" stroke="#1f6f6b" stroke-width="3"/>
{"".join(f'<circle cx="{CX(x):.1f}" cy="{CY(y):.1f}" r="5" fill="#a0402f"/>' for x,y in zip(xs,ys))}
<line x1="80" y1="{CY(0.540):.1f}" x2="{CX(2.74):.1f}" y2="{CY(0.540):.1f}" stroke="#555" stroke-dasharray="5 4"/><line x1="{CX(2.74):.1f}" y1="{CY(0.540):.1f}" x2="{CX(2.74):.1f}" y2="250" stroke="#555" stroke-dasharray="5 4"/>
<circle cx="{CX(2.74):.1f}" cy="{CY(0.540):.1f}" r="6" fill="#2a5fd0"/>
<text x="{CX(2.74)+8:.1f}" y="{CY(0.540)+24:.1f}" font-size="12" fill="#2a5fd0">unknown: A = 0.540 → 2.74 ppm</text>
<text x="{CX(3.2):.1f}" y="{CY(0.45):.1f}" font-size="12" fill="#1f6f6b" font-weight="700">slope = 0.197 per ppm (= εb)</text>
<text x="74" y="254" text-anchor="end" font-size="12">0</text><text x="74" y="{CY(1.0)+4:.1f}" text-anchor="end" font-size="12">1.0</text><text x="74" y="{CY(0.5)+4:.1f}" text-anchor="end" font-size="12">0.5</text>
{"".join(f'<text x="{CX(c):.1f}" y="268" text-anchor="middle" font-size="12">{c}</text>' for c in range(6))}
<text x="320" y="292" text-anchor="middle" font-size="13">Fe²⁺ concentration (mg L⁻¹)</text><text x="28" y="140" transform="rotate(-90 28,140)" text-anchor="middle" font-size="13">absorbance A</text>
</svg>''')

# 2. Absorption spectrum with lambda_max
SX = lambda l: 60 + (l - 350) * 2.9; SY = lambda a: 250 - a * 210
ls = list(range(350, 701, 5))
spec = [0.05 + 0.85 * g(l, 510, 90) + 0.08 * g(l, 380, 60) for l in ls]
w("fig_spec", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Absorption spectrum with lambda max">
<rect x="{SX(400):.1f}" y="250" width="{SX(450)-SX(400):.1f}" height="8" fill="#6b3fa0"/><rect x="{SX(450):.1f}" y="250" width="{SX(495)-SX(450):.1f}" height="8" fill="#2a5fd0"/><rect x="{SX(495):.1f}" y="250" width="{SX(570)-SX(495):.1f}" height="8" fill="#2a8a4a"/><rect x="{SX(570):.1f}" y="250" width="{SX(590)-SX(570):.1f}" height="8" fill="#e0c21e"/><rect x="{SX(590):.1f}" y="250" width="{SX(620)-SX(590):.1f}" height="8" fill="#e08a1e"/><rect x="{SX(620):.1f}" y="250" width="{SX(700)-SX(620):.1f}" height="8" fill="#c0392b"/>
<line x1="60" y1="20" x2="60" y2="250" stroke="#333" stroke-width="2"/><line x1="60" y1="250" x2="640" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{pts([SX(l) for l in ls],[SY(a) for l,a in zip(ls,spec)])}" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<line x1="{SX(510):.1f}" y1="{SY(0.90):.1f}" x2="{SX(510):.1f}" y2="250" stroke="#555" stroke-dasharray="4 4"/>
<text x="{SX(510)+8:.1f}" y="{SY(0.90)+4:.1f}" font-size="12" fill="#1f6f6b" font-weight="700">λ_max = 510 nm (green absorbed)</text>
<text x="{SX(510)+8:.1f}" y="{SY(0.90)+20:.1f}" font-size="12">→ solution looks red-orange</text>
<text x="350" y="285" text-anchor="middle" font-size="13">wavelength (nm)</text><text x="22" y="140" transform="rotate(-90 22,140)" text-anchor="middle" font-size="13">absorbance</text>
<text x="{SX(350):.1f}" y="272" font-size="11">350</text><text x="{SX(450):.1f}" y="272" font-size="11">450</text><text x="{SX(550):.1f}" y="272" font-size="11">550</text><text x="{SX(650):.1f}" y="272" font-size="11">650</text>
</svg>''')

# 3. Tauc plot
TX = lambda e: 70 + (e - 3.0) * 400; TY = lambda y: 250 - y * 22
xs_ = [3.0 + i * 0.01 for i in range(0, 91)]
def tau(e):
    if e < 3.30: return 0.35 * math.exp((e - 3.30) / 0.045) * 1.0
    if e < 3.62: return (e - 3.30) * 12.5
    return 4.0 - (e - 3.62) * 4.5 + 0.0
ys_ = [tau(e) for e in xs_]
w("fig_tauc", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Tauc plot for band gap determination">
<line x1="70" y1="20" x2="70" y2="250" stroke="#333" stroke-width="2"/><line x1="70" y1="250" x2="620" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{pts([TX(e) for e in xs_],[TY(y) for y in ys_])}" fill="none" stroke="#7a4a8a" stroke-width="3.5"/>
<line x1="{TX(3.26):.1f}" y1="250" x2="{TX(3.62):.1f}" y2="{TY(4.0):.1f}" stroke="#b3261e" stroke-width="2" stroke-dasharray="6 4"/>
<circle cx="{TX(3.30):.1f}" cy="250" r="6" fill="#b3261e"/><text x="{TX(3.30)-6:.1f}" y="240" text-anchor="end" font-size="13" fill="#b3261e" font-weight="700">E_g = 3.30 eV</text><text x="{TX(3.30)-6:.1f}" y="256" text-anchor="end" font-size="11" fill="#b3261e"></text>
<text x="{TX(3.45):.1f}" y="{TY(2.3):.1f}" font-size="12" fill="#b3261e">extrapolate the</text><text x="{TX(3.45):.1f}" y="{TY(2.3)+15:.1f}" font-size="12" fill="#b3261e">straight part to zero</text>
<text x="345" y="288" text-anchor="middle" font-size="13">photon energy hν (eV)</text><text x="24" y="140" transform="rotate(-90 24,140)" text-anchor="middle" font-size="13">(αhν)² (arb. units)</text>
{"".join(f'<text x="{TX(e):.1f}" y="268" text-anchor="middle" font-size="11">{e:.1f}</text>' for e in (3.0,3.2,3.4,3.6,3.8))}
</svg>''')

# 4. XRD pattern of Ag (fcc), with indices
XX = lambda t: 50 + (t - 30) * 11.5; XY = lambda i: 240 - i * 190
tt = [30 + i * 0.1 for i in range(0, 601)]
peaks = [(38.12, 1.0, "(111)"), (44.30, 0.45, "(200)"), (64.45, 0.30, "(220)"), (77.40, 0.35, "(311)")]
def pat(fw): return [0.03 + sum(a * g(t, c, fw) for c, a, _ in peaks) for t in tt]
labels = "".join(f'<text x="{XX(c):.1f}" y="{XY(a+0.03)-6:.1f}" text-anchor="middle" font-size="12" font-weight="700">{l}</text><text x="{XX(c):.1f}" y="{XY(a+0.03)-20:.1f}" text-anchor="middle" font-size="10" fill="#555">{c:.1f}°</text>' for c, a, l in peaks)
w("fig_xrd_ag", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Powder XRD pattern of silver with Miller indices">
<line x1="50" y1="20" x2="50" y2="240" stroke="#333" stroke-width="2"/><line x1="50" y1="240" x2="620" y2="240" stroke="#333" stroke-width="2"/>
<polyline points="{pts([XX(t) for t in tt],[XY(v) for v in pat(0.6)])}" fill="none" stroke="#1f6f6b" stroke-width="2.5"/>
{labels}
{"".join(f'<text x="{XX(t):.1f}" y="258" text-anchor="middle" font-size="11">{t}</text>' for t in (30,40,50,60,70,80))}
<text x="335" y="285" text-anchor="middle" font-size="13">2θ (degrees), Cu Kα radiation</text><text x="22" y="140" transform="rotate(-90 22,140)" text-anchor="middle" font-size="13">intensity (counts)</text>
</svg>''')

# 5. Peak width vs size (single (111) peak, three sizes)
PX = lambda t: 70 + (t - 34) * 28; PY = lambda i: 250 - i * 190
tt2 = [34 + i * 0.05 for i in range(0, 161)]
fw = lambda D: 0.9 * 0.15406 / (D * math.cos(math.radians(19.06))) * 180 / math.pi
curves = [(50, "#2a5fd0"), (15, "#1f6f6b"), (5, "#a0402f")]
w("fig_xrd_size", f'''<svg viewBox="0 0 640 300" role="img" aria-label="XRD peak broadens as crystallite size decreases">
<line x1="70" y1="20" x2="70" y2="250" stroke="#333" stroke-width="2"/><line x1="70" y1="250" x2="590" y2="250" stroke="#333" stroke-width="2"/>
{"".join(f'<polyline points="{pts([PX(t) for t in tt2],[PY(g(t,38.12,fw(D))*(0.2+0.8*(1 if D==50 else (0.65 if D==15 else 0.35)))*1.0/1.0) for t in tt2])}" fill="none" stroke="{c}" stroke-width="3.5"/>' for D,c in curves)}
<text x="{PX(38.12)+60:.1f}" y="{PY(0.95):.1f}" font-size="12" fill="#2a5fd0" font-weight="700">D = 50 nm: β = {fw(50):.2f}°</text>
<text x="{PX(38.12)+60:.1f}" y="{PY(0.62)-6:.1f}" font-size="12" fill="#1f6f6b" font-weight="700">D = 15 nm: β = {fw(15):.2f}°</text>
<text x="{PX(38.12)+60:.1f}" y="{PY(0.32)-4:.1f}" font-size="12" fill="#a0402f" font-weight="700">D = 5 nm: β = {fw(5):.2f}°</text>
<text x="330" y="285" text-anchor="middle" font-size="13">2θ (degrees) around the (111) peak of Ag</text><text x="26" y="140" transform="rotate(-90 26,140)" text-anchor="middle" font-size="13">intensity</text>
{"".join(f'<text x="{PX(t):.1f}" y="268" text-anchor="middle" font-size="11">{t}</text>' for t in (35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50) if 34<=t<=50)}
</svg>''')
print(sorted(p.name for p in OUT.glob("*.svg")), [round(fw(D),3) for D in (50,15,5)])
