"""Generate Module 5 SVG figures into templates/m5/*.svg"""
import math, pathlib
OUT = pathlib.Path(__file__).parent.parent / "templates" / "m5"; OUT.mkdir(exist_ok=True)
def pts(xs, ys): return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
def w(n, b): (OUT / f"{n}.svg").write_text(b, encoding="utf-8")

# 1. H2 potential energy curve (Morse)
De, re, a = 4.75, 0.741, 1.94
X = lambda r: 70 + (r - 0.4) * 190; Y = lambda e: 230 - (e + 0) * 0  # placeholder
EY = lambda e: 70 + (e) * 36           # e in eV, energy measured upward as larger e = higher on screen? invert
def Yp(e): return 250 - (e) * 36       # e = V(r) - (-De) i.e. 0 at bottom, De at asymptote
rs = [0.45 + i * 0.01 for i in range(0, 220)]
V = lambda r: De * (1 - math.exp(-a * (r - re))) ** 2   # 0 at minimum, De at dissociation
curve = pts([X(r) for r in rs], [Yp(min(V(r), 9.5)) for r in rs])
zpe = 0.273
w("fig_h2", f'''<svg viewBox="0 0 640 310" role="img" aria-label="Potential energy curve of H2 (Morse model)">
<defs><marker id="h1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs>
<line x1="70" y1="20" x2="70" y2="270" stroke="#333" stroke-width="2"/><line x1="70" y1="250" x2="620" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{curve}" fill="none" stroke="#3a5fa0" stroke-width="3.5"/>
<line x1="{X(1.5):.1f}" y1="{Yp(De):.1f}" x2="610" y2="{Yp(De):.1f}" stroke="#888" stroke-dasharray="5 4"/><text x="610" y="{Yp(De)-6:.1f}" text-anchor="end" font-size="12" fill="#555">separated atoms H + H</text>
<line x1="{X(re):.1f}" y1="250" x2="{X(re):.1f}" y2="270" stroke="#b3261e" stroke-width="2"/><text x="{X(re):.1f}" y="286" text-anchor="middle" font-size="12" fill="#b3261e" font-weight="700">r_e = 0.741 Å</text>
<line x1="{X(re)+22:.1f}" y1="{Yp(zpe):.1f}" x2="{X(re)+110:.1f}" y2="{Yp(zpe):.1f}" stroke="#2a8a4a" stroke-width="2.5"/><text x="{X(re)+116:.1f}" y="{Yp(zpe)+4:.1f}" font-size="12" fill="#2a8a4a">zero-point level (ZPE = 0.27 eV = 26 kJ/mol)</text>
<line x1="{X(1.35):.1f}" y1="250" x2="{X(1.35):.1f}" y2="{Yp(De):.1f}" stroke="#555" stroke-width="1.5" marker-start="url(#h1)" marker-end="url(#h1)"/><text x="{X(1.35)+8:.1f}" y="{Yp(De/2):.1f}" font-size="13" font-weight="700">D_e = 4.75 eV</text><text x="{X(1.35)+8:.1f}" y="{Yp(De/2)+16:.1f}" font-size="12">(458 kJ/mol)</text>
<line x1="{X(1.75):.1f}" y1="{Yp(zpe):.1f}" x2="{X(1.75):.1f}" y2="{Yp(De):.1f}" stroke="#2a8a4a" stroke-width="1.5" marker-start="url(#h1)" marker-end="url(#h1)"/><text x="{X(1.75)+8:.1f}" y="{Yp((De+zpe)/2)+34:.1f}" font-size="13" font-weight="700" fill="#2a8a4a">D_0 = 4.48 eV</text><text x="{X(1.75)+8:.1f}" y="{Yp((De+zpe)/2)+50:.1f}" font-size="12" fill="#2a8a4a">(432 kJ/mol)</text>
<text x="{X(0.55):.1f}" y="{Yp(8.8):.1f}" font-size="12" fill="#3a5fa0">too close:</text><text x="{X(0.55):.1f}" y="{Yp(8.8)+14:.1f}" font-size="12" fill="#3a5fa0">nuclear repulsion</text>
<text x="345" y="304" text-anchor="middle" font-size="13">H–H distance r (Å) →</text><text x="22" y="140" transform="rotate(-90 22,140)" text-anchor="middle" font-size="13">energy (eV, zero at the minimum)</text>
</svg>''')

# 2. 2D potential energy surface contours (double well): V = (x^2-1)^2 + 2 y^2
PX = lambda x: 330 + x * 150; PY = lambda y: 160 - y * 110
levels = [0.1, 0.3, 0.6, 0.9, 1.0, 1.4, 2.0, 3.0]
cols = ["#2a5fd0", "#2a8a4a", "#7a9a2a", "#c9a227", "#b3261e", "#c9732a", "#a05a8a", "#777"]
poly = []
for c, col in zip(levels, cols):
    xs = [i / 100 for i in range(-190, 191)]
    top, bot = [], []
    for x in xs:
        t = c - (x * x - 1) ** 2
        if t >= 0:
            y = math.sqrt(t / 2); top.append((x, y)); bot.append((x, -y))
    # split into continuous segments by x gaps
    segs, cur = [], []
    prev = None
    for (x, y), (_, yb) in zip(top, bot):
        if prev is not None and x - prev > 0.011:
            segs.append(cur); cur = []
        cur.append((x, y, yb)); prev = x
    if cur: segs.append(cur)
    for sg in segs:
        loop = [(x, y) for x, y, yb in sg] + [(x, yb) for x, y, yb in reversed(sg)]
        poly.append(f'<polygon points="{pts([PX(x) for x,y in loop],[PY(y) for x,y in loop])}" fill="none" stroke="{col}" stroke-width="2.2"/>')
w("fig_pes", f'''<svg viewBox="0 0 660 330" role="img" aria-label="Contour map of a two-dimensional potential energy surface with two minima and a saddle point">
<defs><marker id="p1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>
{"".join(poly)}
<path d="M{PX(-1):.1f},{PY(0):.1f} H{PX(0.88):.1f}" stroke="#333" stroke-width="2.5" stroke-dasharray="7 4" marker-end="url(#p1)" fill="none"/>
<circle cx="{PX(-1):.1f}" cy="{PY(0):.1f}" r="6" fill="#2a5fd0"/><circle cx="{PX(1):.1f}" cy="{PY(0):.1f}" r="6" fill="#2a5fd0"/><circle cx="{PX(0):.1f}" cy="{PY(0):.1f}" r="7" fill="#b3261e"/>
<text x="{PX(-1):.1f}" y="{PY(0)+26:.1f}" text-anchor="middle" font-size="13" font-weight="700">reactant (minimum)</text><text x="{PX(1):.1f}" y="{PY(0)+26:.1f}" text-anchor="middle" font-size="13" font-weight="700">product (minimum)</text>
<text x="{PX(0):.1f}" y="{PY(0)-14:.1f}" text-anchor="middle" font-size="13" font-weight="700" fill="#b3261e">transition state</text><text x="{PX(0):.1f}" y="{PY(0)-30:.1f}" text-anchor="middle" font-size="11" fill="#b3261e">(saddle point)</text>
<text x="{PX(-0.4):.1f}" y="{PY(0)-42:.1f}" text-anchor="middle" font-size="11" fill="#333">minimum energy path</text>
<text x="330" y="322" text-anchor="middle" font-size="13">coordinate 1: reaction coordinate (e.g. a bond length) →</text><text x="22" y="165" transform="rotate(-90 22,165)" text-anchor="middle" font-size="13">coordinate 2 (another internal coordinate)</text>
<text x="640" y="40" text-anchor="end" font-size="11" fill="#777">Contours = lines of equal energy (blue low → grey high).</text>
</svg>''')

# 3. Ethane torsional profile
TX = lambda p: 70 + p * 1.5; TY = lambda e: 250 - e * 14
ps = list(range(0, 361, 3))
e = lambda p: 6 * (1 + math.cos(math.radians(3 * p)))   # V3 = 12 kJ/mol  (eclipsed at 0 deg)
w("fig_ethane", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Torsional potential energy of ethane">
<line x1="70" y1="20" x2="70" y2="250" stroke="#333" stroke-width="2"/><line x1="70" y1="250" x2="620" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{pts([TX(p) for p in ps],[TY(e(p)) for p in ps])}" fill="none" stroke="#3a5fa0" stroke-width="3.5"/>
{"".join(f'<circle cx="{TX(p):.1f}" cy="{TY(0):.1f}" r="5" fill="#2a8a4a"/>' for p in (60,180,300))}{"".join(f'<circle cx="{TX(p):.1f}" cy="{TY(12):.1f}" r="5" fill="#b3261e"/>' for p in (0,120,240,360))}
<text x="{TX(60):.1f}" y="{TY(0)+18:.1f}" text-anchor="middle" font-size="11" fill="#2a8a4a" font-weight="700">staggered</text><text x="{TX(180):.1f}" y="{TY(0)+18:.1f}" text-anchor="middle" font-size="11" fill="#2a8a4a" font-weight="700">staggered</text><text x="{TX(300):.1f}" y="{TY(0)+18:.1f}" text-anchor="middle" font-size="11" fill="#2a8a4a" font-weight="700">staggered</text>
<text x="{TX(120):.1f}" y="{TY(12)-10:.1f}" text-anchor="middle" font-size="11" fill="#b3261e" font-weight="700">eclipsed</text><text x="{TX(240):.1f}" y="{TY(12)-10:.1f}" text-anchor="middle" font-size="11" fill="#b3261e" font-weight="700">eclipsed</text>
<line x1="{TX(150):.1f}" y1="{TY(0):.1f}" x2="{TX(150):.1f}" y2="{TY(12):.1f}" stroke="#555" stroke-width="1.5" stroke-dasharray="3 3"/><text x="{TX(150)+6:.1f}" y="{TY(6):.1f}" font-size="12" font-weight="700">barrier ≈ 12 kJ/mol</text>
{"".join(f'<text x="{TX(p):.1f}" y="268" text-anchor="middle" font-size="11">{p}°</text>' for p in (0,60,120,180,240,300,360))}
<text x="345" y="292" text-anchor="middle" font-size="13">H–C–C–H dihedral angle (torsion) →</text><text x="26" y="140" transform="rotate(-90 26,140)" text-anchor="middle" font-size="13">relative energy (kJ/mol)</text>
<text x="76" y="{TY(12)-2:.1f}" font-size="11" fill="#777">12</text><text x="76" y="{TY(0)-4:.1f}" font-size="11" fill="#777">0</text>
</svg>''')

# 4. Cyclohexane conformations energy ladder
w("fig_cyclohexane", '''<svg viewBox="0 0 660 330" role="img" aria-label="Relative energies of cyclohexane conformations">
<line x1="60" y1="20" x2="60" y2="300" stroke="#333" stroke-width="2"/><text x="24" y="160" transform="rotate(-90 24,160)" text-anchor="middle" font-size="13">relative energy (kJ/mol)</text>
<g stroke-width="5" stroke-linecap="round">
<line x1="110" y1="290" x2="210" y2="290" stroke="#2a8a4a"/><line x1="230" y1="205" x2="330" y2="205" stroke="#c9a227"/><line x1="350" y1="175" x2="450" y2="175" stroke="#c9732a"/><line x1="470" y1="105" x2="570" y2="105" stroke="#b3261e"/></g>
<g font-size="13" text-anchor="middle" font-weight="700"><text x="160" y="278" fill="#2a8a4a">chair</text><text x="280" y="193" fill="#a07800">twist-boat</text><text x="400" y="163" fill="#a05a1e">boat</text><text x="520" y="93" fill="#b3261e">half-chair</text></g>
<g font-size="12" text-anchor="middle"><text x="160" y="310">0 (global minimum)</text><text x="280" y="225">≈ 23</text><text x="400" y="195">≈ 29 (transition state</text><text x="400" y="210">between twist-boats)</text><text x="520" y="125">≈ 45 (ring-flip</text><text x="520" y="140">transition state)</text></g>
<text x="90" y="60" font-size="12" fill="#555">Chair ⇌ twist-boat ⇌ chair: flipping the ring requires passing the ≈ 45 kJ/mol barrier,</text><text x="90" y="76" font-size="12" fill="#555">which at 298 K is crossed about 10⁵ times per second (see 3.6).</text>
</svg>''')
print(sorted(p.name for p in OUT.glob("*.svg")))
