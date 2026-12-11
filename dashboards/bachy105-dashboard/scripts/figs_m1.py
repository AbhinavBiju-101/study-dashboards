"""Generate Module 1 SVG figures into templates/m1/*.svg (run: python scripts/figs_m1.py)."""
import math, pathlib
OUT = pathlib.Path(__file__).parent.parent / "templates" / "m1"
OUT.mkdir(exist_ok=True)
def pts(xs, ys): return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
def w(name, body): (OUT / f"{name}.svg").write_text(body, encoding="utf-8")
ARW = '<defs><marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker></defs>'

# 1. PV work: reversible isothermal vs irreversible single step (1 mol, 298 K, 5 L -> 15 L, p_ext = 1 atm)
X = lambda v: 70 + v * 33.0
Y = lambda p: 255 - p * 40.0
Vs = [5 + i * 0.1 for i in range(101)]
curve = pts([X(v) for v in Vs], [Y(0.082057 * 298 / v) for v in Vs])
rev_area = f"{X(5):.1f},{Y(0):.1f} " + curve + f" {X(15):.1f},{Y(0):.1f}"
irr = f'<rect x="{X(5):.1f}" y="{Y(1.0):.1f}" width="{X(15)-X(5):.1f}" height="{Y(0)-Y(1.0):.1f}" fill="#a0402f" opacity=".35"/>'
w("fig_pv", f'''<svg viewBox="0 0 640 300" role="img" aria-label="PV diagram: work in reversible and irreversible expansion">
<polygon points="{rev_area}" fill="#1f6f6b" opacity=".18"/>{irr}
<line x1="70" y1="20" x2="70" y2="255" stroke="#333" stroke-width="2"/><line x1="70" y1="255" x2="620" y2="255" stroke="#333" stroke-width="2"/>
<polyline points="{curve}" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<line x1="{X(5):.1f}" y1="{Y(0.082057*298/5):.1f}" x2="{X(5):.1f}" y2="255" stroke="#888" stroke-dasharray="3 3"/><line x1="{X(15):.1f}" y1="{Y(0.082057*298/15):.1f}" x2="{X(15):.1f}" y2="255" stroke="#888" stroke-dasharray="3 3"/>
<line x1="{X(5):.1f}" y1="{Y(1.0):.1f}" x2="{X(15):.1f}" y2="{Y(1.0):.1f}" stroke="#a0402f" stroke-width="2.5"/>
<circle cx="{X(5):.1f}" cy="{Y(0.082057*298/5):.1f}" r="5" fill="#1f6f6b"/><circle cx="{X(15):.1f}" cy="{Y(0.082057*298/15):.1f}" r="5" fill="#1f6f6b"/>
<text x="{X(5)+8:.1f}" y="{Y(0.082057*298/5)-8:.1f}" font-size="12">A: 5 L, 4.89 atm</text><text x="{X(15)-40:.1f}" y="{Y(0.082057*298/15)-10:.1f}" font-size="12">B: 15 L, 1.63 atm</text>
<text x="{X(5)+14:.1f}" y="{Y(2.0):.1f}" font-size="12" fill="#14524f" font-weight="700">reversible isothermal:</text><text x="{X(5)+14:.1f}" y="{Y(2.0)+15:.1f}" font-size="12" fill="#14524f">|w| = 2.72 kJ (green + brown)</text>
<text x="{X(5)+14:.1f}" y="{Y(0.5)+4:.1f}" font-size="12" fill="#7a2d1f">irreversible, p_ext = 1 atm: |w| = 1.01 kJ (brown)</text>
<text x="345" y="288" text-anchor="middle" font-size="13">volume V / L</text><text x="26" y="140" transform="rotate(-90 26,140)" text-anchor="middle" font-size="13">pressure p / atm</text>
</svg>''')

# 2. Carnot cycle on p-V axes (1 mol monatomic ideal gas, Th=500 K, Tc=300 K)
R = 0.082057; g = 5/3; Th, Tc = 500.0, 300.0
V1, V2 = 1.0, 2.0; k = (Th/Tc) ** (1/(g-1)); V3, V4 = V2*k, V1*k
CX = lambda v: 70 + v * 112.0
CY = lambda p: 270 - p * 5.2
def iso(T, a, b, n=40): vs = [a + (b-a)*i/n for i in range(n+1)]; return pts([CX(v) for v in vs], [CY(R*T/v) for v in vs])
def adi(Ta, Va, Vb, n=40): vs = [Va + (Vb-Va)*i/n for i in range(n+1)]; return pts([CX(v) for v in vs], [CY(R*Ta/Va*(Va/v)**g) for v in vs])
P = lambda T, V: R*T/V
w("fig_carnot", f'''<svg viewBox="0 0 680 320" role="img" aria-label="Carnot cycle on a pressure-volume diagram">
{ARW.format(i="k1", c="#333")}
<line x1="70" y1="20" x2="70" y2="270" stroke="#333" stroke-width="2"/><line x1="70" y1="270" x2="640" y2="270" stroke="#333" stroke-width="2"/>
<polyline points="{iso(Th,V1,V2)}" fill="none" stroke="#b3261e" stroke-width="3.5"/>
<polyline points="{adi(Th*1.0,V2,V3) if False else adi(P(Th,V2)*V2/R,V2,V3)}" fill="none" stroke="#2a5fd0" stroke-width="3.5"/>
<polyline points="{iso(Tc,V3,V4)}" fill="none" stroke="#2a5fd0" stroke-width="3.5" stroke-dasharray="1 0"/>
<polyline points="{adi(P(Tc,V4)*V4/R,V4,V1)}" fill="none" stroke="#2a5fd0" stroke-width="3.5"/>
<g fill="#222"><circle cx="{CX(V1):.1f}" cy="{CY(P(Th,V1)):.1f}" r="5"/><circle cx="{CX(V2):.1f}" cy="{CY(P(Th,V2)):.1f}" r="5"/><circle cx="{CX(V3):.1f}" cy="{CY(P(Tc,V3)):.1f}" r="5"/><circle cx="{CX(V4):.1f}" cy="{CY(P(Tc,V4)):.1f}" r="5"/></g>
<g font-size="14" font-weight="700"><text x="{CX(V1)-18:.1f}" y="{CY(P(Th,V1))-4:.1f}">1</text><text x="{CX(V2)+8:.1f}" y="{CY(P(Th,V2))-6:.1f}">2</text><text x="{CX(V3)+8:.1f}" y="{CY(P(Tc,V3))-6:.1f}">3</text><text x="{CX(V4)-16:.1f}" y="{CY(P(Tc,V4))+16:.1f}">4</text></g>
<g font-size="12"><text x="{CX(1.4):.1f}" y="{CY(P(Th,1.4))-22:.1f}" fill="#b3261e">1→2 isothermal expansion, T_h, absorbs q_h</text>
<text x="{CX(3.0):.1f}" y="{CY(P(Th,V2)*(V2/3.0)**g)-20:.1f}" fill="#2a5fd0">2→3 adiabatic expansion (cools)</text>
<text x="{CX(2.2):.1f}" y="252" fill="#2a5fd0">3→4 isothermal compression</text><text x="{CX(2.2):.1f}" y="266" fill="#2a5fd0">at T_c, releases q_c</text>
<text x="82" y="196" fill="#2a5fd0">4→1 adiabatic</text><text x="82" y="211" fill="#2a5fd0">compression (heats)</text></g>
<text x="355" y="305" text-anchor="middle" font-size="13">volume V (L)</text><text x="26" y="150" transform="rotate(-90 26,150)" text-anchor="middle" font-size="13">pressure p (atm)</text>
</svg>''')

# 3. Entropy vs T (third law, schematic)
w("fig_entropy", '''<svg viewBox="0 0 640 300" role="img" aria-label="Entropy versus temperature with phase changes (schematic)">
<line x1="70" y1="20" x2="70" y2="260" stroke="#333" stroke-width="2"/><line x1="70" y1="260" x2="620" y2="260" stroke="#333" stroke-width="2"/>
<path d="M70,260 C100,258 120,240 160,200 L200,185" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<path d="M200,185 V150" stroke="#a0402f" stroke-width="3.5" stroke-dasharray="4 3"/>
<path d="M200,150 C260,125 300,112 340,105" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<path d="M340,105 V50" stroke="#a0402f" stroke-width="3.5" stroke-dasharray="4 3"/>
<path d="M340,50 C420,38 500,32 580,28" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<circle cx="70" cy="260" r="5" fill="#b3261e"/><text x="80" y="252" font-size="12" fill="#b3261e">S = 0 at T = 0 (perfect crystal)</text>
<text x="105" y="170" font-size="12">solid</text><text x="240" y="128" font-size="12">liquid</text><text x="420" y="30" font-size="12">gas</text>
<text x="208" y="170" font-size="12" fill="#a0402f">melting: ΔS = ΔH_fus / T_m</text><text x="348" y="80" font-size="12" fill="#a0402f">boiling: ΔS = ΔH_vap / T_b</text>
<text x="345" y="290" text-anchor="middle" font-size="13">temperature T →</text><text x="26" y="140" transform="rotate(-90 26,140)" text-anchor="middle" font-size="13">absolute entropy S</text>
</svg>''')

# 4. dG vs T: four sign cases
GX = lambda t: 80 + t * 0.6
GY = lambda g: 150 - g * 0.55
def line(dh, ds, col, lab, lx, ly):
    return f'<line x1="{GX(0):.1f}" y1="{GY(dh):.1f}" x2="{GX(800):.1f}" y2="{GY(dh-800*ds):.1f}" stroke="{col}" stroke-width="3"/><text x="{lx}" y="{ly}" font-size="12" fill="{col}">{lab}</text>'
w("fig_gt", f'''<svg viewBox="0 0 700 310" role="img" aria-label="Delta G versus temperature for four sign combinations of delta H and delta S">
<line x1="80" y1="20" x2="80" y2="290" stroke="#333" stroke-width="2"/><line x1="80" y1="150" x2="620" y2="150" stroke="#333" stroke-width="2"/>
<text x="74" y="154" text-anchor="end" font-size="12">0</text><text x="26" y="90" transform="rotate(-90 26,90)" text-anchor="middle" font-size="13">ΔG (kJ/mol)</text><text x="350" y="305" text-anchor="middle" font-size="13">temperature T (K) →</text>
{line(-60, 0.15, "#1f6f6b", "① ΔH &lt; 0, ΔS &gt; 0: spontaneous at all T", 400, 270)}
{line(60, -0.15, "#a0402f", "② ΔH &gt; 0, ΔS &lt; 0: non-spontaneous at all T", 400, 40)}
{line(-60, -0.15, "#2a5fd0", "③ ΔH &lt; 0, ΔS &lt; 0: spontaneous at LOW T", 340, 106)}
{line(60, 0.15, "#d79a00", "④ ΔH &gt; 0, ΔS &gt; 0: spontaneous at HIGH T", 380, 208)}
<circle cx="{GX(400):.1f}" cy="150" r="4" fill="#333"/><text x="{GX(400)+6:.1f}" y="142" font-size="11">T = ΔH/ΔS</text>
</svg>''')

# 5. concentration vs time for zero/first/second order (same initial rate)
TX = lambda t: 80 + t * 50
TY = lambda c: 250 - c * 210
ts = [i * 0.1 for i in range(101)]
z = pts([TX(t) for t in ts if 1 - 0.1*t >= 0], [TY(1 - 0.1*t) for t in ts if 1 - 0.1*t >= 0])
f1 = pts([TX(t) for t in ts], [TY(math.exp(-0.1*t)) for t in ts])
s2 = pts([TX(t) for t in ts], [TY(1/(1+0.1*t)) for t in ts])
w("fig_orders", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Concentration versus time for zero, first and second order reactions">
<line x1="80" y1="20" x2="80" y2="250" stroke="#333" stroke-width="2"/><line x1="80" y1="250" x2="600" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{z}" fill="none" stroke="#a0402f" stroke-width="3.5"/><polyline points="{f1}" fill="none" stroke="#1f6f6b" stroke-width="3.5"/><polyline points="{s2}" fill="none" stroke="#2a5fd0" stroke-width="3.5"/>
<text x="470" y="{TY(0.04)-4:.1f}" font-size="12" fill="#a0402f">zero: straight line, hits 0</text>
<text x="400" y="{TY(math.exp(-0.1*6.0))-8:.1f}" font-size="12" fill="#1f6f6b">first: exponential, never reaches 0</text>
<text x="360" y="{TY(1/(1+0.1*5))-30:.1f}" font-size="12" fill="#2a5fd0">second: long slow tail</text>
<text x="340" y="288" text-anchor="middle" font-size="13">time t →</text><text x="30" y="140" transform="rotate(-90 30,140)" text-anchor="middle" font-size="13">[A]</text>
<text x="88" y="{TY(1)-4:.1f}" font-size="12">[A]₀ (all three start with the same rate)</text>
</svg>''')

# 6. Maxwell-Boltzmann with Ea
MX = lambda e: 70 + e * 60
MY = lambda f: 250 - f * 330
def mb(kt): return [(e, 2*math.sqrt(e/math.pi)/kt**1.5*math.exp(-e/kt)) for e in [i*0.05 for i in range(1, 161)]]
c1 = mb(1.0); c2 = mb(1.4)
w("fig_mb", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Maxwell-Boltzmann energy distribution at two temperatures with activation energy">
<line x1="70" y1="20" x2="70" y2="250" stroke="#333" stroke-width="2"/><line x1="70" y1="250" x2="600" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{pts([MX(e) for e,f in c1],[MY(f) for e,f in c1])}" fill="none" stroke="#2a5fd0" stroke-width="3.5"/>
<polyline points="{pts([MX(e) for e,f in c2],[MY(f) for e,f in c2])}" fill="none" stroke="#b3261e" stroke-width="3.5"/>
<polygon points="{pts([MX(e) for e,f in c2 if e>=4]+[MX(8)],[MY(f) for e,f in c2 if e>=4]+[MY(0)])}" fill="#b3261e" opacity=".35"/>
<polygon points="{pts([MX(e) for e,f in c1 if e>=4]+[MX(8)],[MY(f) for e,f in c1 if e>=4]+[MY(0)])}" fill="#2a5fd0" opacity=".45"/>
<line x1="{MX(4):.1f}" y1="30" x2="{MX(4):.1f}" y2="250" stroke="#333" stroke-dasharray="5 4" stroke-width="2"/><text x="{MX(4)+6:.1f}" y="46" font-size="13" font-weight="700">E_a</text>
<text x="{MX(0.9):.1f}" y="52" font-size="12" fill="#2a5fd0">T₁ (lower)</text><text x="{MX(1.9):.1f}" y="128" font-size="12" fill="#b3261e">T₂ (higher)</text>
<text x="{MX(4.2):.1f}" y="215" font-size="12">tail beyond E_a = fraction of molecules that can react</text>
<text x="335" y="285" text-anchor="middle" font-size="13">kinetic energy E →</text><text x="30" y="140" transform="rotate(-90 30,140)" text-anchor="middle" font-size="13">fraction of molecules</text>
</svg>''')

# 7. Reaction profile with and without catalyst
w("fig_profile", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Energy profile of a reaction with and without a catalyst">
{ARW.format(i="p1", c="#555")}
<line x1="50" y1="20" x2="50" y2="270" stroke="#333" stroke-width="2"/><line x1="50" y1="270" x2="610" y2="270" stroke="#333" stroke-width="2"/>
<path d="M60,170 H170 C230,170 250,50 310,50 C360,50 380,225 440,225 H580" fill="none" stroke="#a0402f" stroke-width="3.5"/>
<path d="M60,170 H170 C220,170 250,112 310,112 C360,112 380,225 440,225 H580" fill="none" stroke="#1f6f6b" stroke-width="3.5" stroke-dasharray="7 4"/>
<line x1="120" y1="170" x2="120" y2="54" stroke="#555" stroke-width="1.5" marker-end="url(#p1)"/><text x="128" y="118" font-size="13" fill="#a0402f" font-weight="700" paint-order="stroke" stroke="#fff" stroke-width="4">E_a (uncatalysed)</text>
<line x1="500" y1="170" x2="500" y2="223" stroke="#555" stroke-width="1.5" marker-end="url(#p1)"/><text x="508" y="200" font-size="13">ΔH (unchanged)</text>
<text x="345" y="100" font-size="13" fill="#1f6f6b" font-weight="700" paint-order="stroke" stroke="#fff" stroke-width="4">E_a (catalysed): lower hump</text>
<text x="62" y="190" font-size="12">reactants</text><text x="500" y="244" font-size="12">products</text><text x="285" y="44" font-size="12" text-anchor="middle">transition state</text>
<text x="330" y="292" text-anchor="middle" font-size="13">reaction coordinate →</text><text x="22" y="150" transform="rotate(-90 22,150)" text-anchor="middle" font-size="13">potential energy</text>
</svg>''')

# 8. Arrhenius plot
AX = lambda x: 90 + (x - 0.0030) / (0.0036 - 0.0030) * 480
AY = lambda y: 250 - (y + 12) / 8 * 210
xs = [0.0031 + i * 0.0001 for i in range(0, 5)]
lnk = lambda x: 25 - 6014 * x          # Ea ≈ 50 kJ/mol
w("fig_arrhenius", f'''<svg viewBox="0 0 640 300" role="img" aria-label="Arrhenius plot of ln k versus 1/T">
<line x1="80" y1="20" x2="80" y2="250" stroke="#333" stroke-width="2"/><line x1="80" y1="250" x2="600" y2="250" stroke="#333" stroke-width="2"/>
<line x1="{AX(0.00305):.1f}" y1="{AY(lnk(0.00305)):.1f}" x2="{AX(0.00355):.1f}" y2="{AY(lnk(0.00355)):.1f}" stroke="#1f6f6b" stroke-width="3.5"/>
{''.join(f'<circle cx="{AX(x):.1f}" cy="{AY(lnk(x)+(0.12 if i%2 else -0.1)):.1f}" r="5" fill="#a0402f"/>' for i,x in enumerate(xs))}
<text x="{AX(0.0032):.1f}" y="{AY(lnk(0.0032))-26:.1f}" font-size="13" fill="#1f6f6b" font-weight="700">slope = −E_a / R</text>
<text x="100" y="40" font-size="12">intercept (at 1/T = 0) = ln A</text>
<text x="590" y="244" text-anchor="end" font-size="12">low T →</text><text x="100" y="244" font-size="12">← high T</text>
<text x="340" y="288" text-anchor="middle" font-size="13">1/T (K⁻¹) →</text><text x="30" y="140" transform="rotate(-90 30,140)" text-anchor="middle" font-size="13">ln k</text>
</svg>''')
print("figures:", sorted(p.name for p in OUT.glob("*.svg")))
