"""Generate Module 3 SVG figures into templates/m3/*.svg"""
import math, pathlib
OUT = pathlib.Path(__file__).parent.parent / "templates" / "m3"; OUT.mkdir(exist_ok=True)
def pts(xs, ys): return " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
def w(n, b): (OUT / f"{n}.svg").write_text(b, encoding="utf-8")

# 1. Band diagrams: metal / semiconductor / insulator
def panel(x0, title, vb, cb, fill_v, fill_c, gaptext, overlap=False):
    s = f'<text x="{x0+90}" y="30" text-anchor="middle" font-size="14" font-weight="700">{title}</text>'
    s += f'<rect x="{x0}" y="{vb[0]}" width="180" height="{vb[1]-vb[0]}" fill="{fill_v}" stroke="#555"/>'
    s += f'<rect x="{x0}" y="{cb[0]}" width="180" height="{cb[1]-cb[0]}" fill="{fill_c}" stroke="#555"/>'
    return s
w("fig_bands", '''<svg viewBox="0 0 720 330" role="img" aria-label="Band diagrams of a metal, a semiconductor and an insulator">
<defs><marker id="b1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs>
<line x1="30" y1="50" x2="30" y2="270" stroke="#333" stroke-width="2"/><text x="20" y="165" transform="rotate(-90 20,165)" text-anchor="middle" font-size="13">electron energy</text>
<text x="130" y="30" text-anchor="middle" font-size="14" font-weight="700">Metal</text>
<rect x="50" y="60" width="170" height="210" fill="#fff" stroke="#555"/><rect x="50" y="112" width="170" height="158" fill="#cfd8e8" stroke="#555"/><text x="135" y="90" text-anchor="middle" font-size="12" fill="#777">empty states</text>
<rect x="50" y="60" width="170" height="52" fill="#fff" opacity=".0"/>
<line x1="50" y1="112" x2="220" y2="112" stroke="#b3261e" stroke-width="2.5" stroke-dasharray="6 4"/><text x="226" y="116" font-size="12" fill="#b3261e">E_F</text>
<text x="135" y="205" text-anchor="middle" font-size="12">bands overlap or</text><text x="135" y="220" text-anchor="middle" font-size="12">are half filled</text><text x="135" y="296" text-anchor="middle" font-size="12">no gap: free e⁻ at E_F</text>
<g transform="translate(250,0)"><text x="130" y="30" text-anchor="middle" font-size="14" font-weight="700">Semiconductor</text>
<rect x="50" y="60" width="170" height="40" fill="#fff" stroke="#555"/><text x="135" y="85" text-anchor="middle" font-size="12">conduction band</text>
<rect x="50" y="205" width="170" height="65" fill="#cfd8e8" stroke="#555"/><text x="135" y="245" text-anchor="middle" font-size="12">valence band (full)</text>
<line x1="235" y1="102" x2="235" y2="203" stroke="#555" stroke-width="1.5" marker-start="url(#b1)" marker-end="url(#b1)"/><text x="132" y="160" text-anchor="middle" font-size="13" font-weight="700">E_g ≈ 0.7–3 eV</text>
<text x="135" y="296" text-anchor="middle" font-size="12">Si 1.12 eV: few e⁻ excited at 300 K</text></g>
<g transform="translate(500,0)"><text x="130" y="30" text-anchor="middle" font-size="14" font-weight="700">Insulator</text>
<rect x="50" y="60" width="170" height="40" fill="#fff" stroke="#555"/><text x="135" y="85" text-anchor="middle" font-size="12">conduction band</text>
<rect x="50" y="235" width="170" height="35" fill="#cfd8e8" stroke="#555"/><text x="135" y="257" text-anchor="middle" font-size="12">valence band (full)</text>
<line x1="235" y1="102" x2="235" y2="233" stroke="#555" stroke-width="1.5" marker-start="url(#b1)" marker-end="url(#b1)"/><text x="132" y="170" text-anchor="middle" font-size="13" font-weight="700">E_g ≳ 4 eV</text>
<text x="135" y="296" text-anchor="middle" font-size="12">diamond 5.5 eV: no carriers</text></g>
</svg>''')

# 2. Doped semiconductor bands
w("fig_doped", '''<svg viewBox="0 0 700 300" role="img" aria-label="n-type and p-type semiconductor band diagrams with donor and acceptor levels">
<defs><marker id="d1" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#2a5fd0"/></marker><marker id="d2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#b3261e"/></marker></defs>
<text x="175" y="26" text-anchor="middle" font-size="14" font-weight="700">n-type (P-doped Si)</text>
<rect x="40" y="40" width="270" height="8" fill="#2a5fd0"/><text x="316" y="48" font-size="12" fill="#2a5fd0">CB</text>
<rect x="40" y="230" width="270" height="8" fill="#a0402f"/><text x="316" y="238" font-size="12" fill="#a0402f">VB</text>
<line x1="60" y1="66" x2="290" y2="66" stroke="#555" stroke-dasharray="3 3" stroke-width="2"/><text x="64" y="84" font-size="12">donor level (≈ 0.045 eV below CB)</text>
<line x1="60" y1="130" x2="290" y2="130" stroke="#999" stroke-dasharray="6 4"/><text x="64" y="124" font-size="11" fill="#777">E_i (intrinsic)</text>
<line x1="60" y1="94" x2="290" y2="94" stroke="#b3261e" stroke-width="2.5" stroke-dasharray="7 4"/><text x="64" y="112" font-size="12" fill="#b3261e">E_F (just below donors, near CB)</text>
<g fill="#2a5fd0"><circle cx="110" cy="66" r="4"/><circle cx="170" cy="66" r="4"/><circle cx="230" cy="66" r="4"/></g>
<path d="M170,60 V50" stroke="#2a5fd0" stroke-width="2.5" marker-end="url(#d1)"/><text x="176" y="200" font-size="12">donor e⁻ easily lifted to CB:</text><text x="176" y="216" font-size="12">electrons = majority carriers</text>
<text x="525" y="26" text-anchor="middle" font-size="14" font-weight="700">p-type (B-doped Si)</text>
<rect x="390" y="40" width="270" height="8" fill="#2a5fd0"/><text x="666" y="48" font-size="12" fill="#2a5fd0">CB</text>
<rect x="390" y="230" width="270" height="8" fill="#a0402f"/><text x="666" y="238" font-size="12" fill="#a0402f">VB</text>
<line x1="410" y1="204" x2="640" y2="204" stroke="#555" stroke-dasharray="3 3" stroke-width="2"/><text x="414" y="196" font-size="12">acceptor level (≈ 0.045 eV above VB)</text>
<line x1="410" y1="130" x2="640" y2="130" stroke="#999" stroke-dasharray="6 4"/><text x="414" y="124" font-size="11" fill="#777">E_i (intrinsic)</text>
<line x1="410" y1="176" x2="640" y2="176" stroke="#b3261e" stroke-width="2.5" stroke-dasharray="7 4"/><text x="414" y="170" font-size="12" fill="#b3261e">E_F (just above acceptors, near VB)</text>
<g fill="#fff" stroke="#a0402f" stroke-width="2"><circle cx="460" cy="233" r="4"/><circle cx="520" cy="233" r="4"/><circle cx="580" cy="233" r="4"/></g>
<path d="M520,226 V210" stroke="#b3261e" stroke-width="2.5" marker-end="url(#d2)"/><text x="470" y="262" font-size="12">VB electrons fill acceptors, leaving holes:</text><text x="470" y="278" font-size="12">holes = majority carriers</text>
</svg>''')

# 3. rho vs T for metal, semiconductor, superconductor
RX = lambda t: 80 + t * 1.5; RY = lambda r: 250 - r * 200
ts = [i*2 for i in range(0, 101)]
metal = pts([RX(t) for t in ts], [RY(0.12 + 0.0043*t) for t in ts])
semi = pts([RX(t) for t in ts if t >= 30], [RY(0.9*math.exp(-0.011*(t-30))+0.06) for t in ts if t >= 30])
sc_x = [RX(t) for t in range(0, 61, 2)]
w("fig_rhoT", f'''<svg viewBox="0 0 640 320" role="img" aria-label="Resistivity versus temperature for a metal, a semiconductor and a superconductor">
<line x1="80" y1="20" x2="80" y2="250" stroke="#333" stroke-width="2"/><line x1="80" y1="250" x2="600" y2="250" stroke="#333" stroke-width="2"/>
<polyline points="{metal}" fill="none" stroke="#1f6f6b" stroke-width="3.5"/>
<polyline points="{semi}" fill="none" stroke="#a0402f" stroke-width="3.5"/>
<path d="M80,{RY(0.0):.1f} H{RX(40):.1f} V{RY(0.06+0.0030*40):.1f} L{RX(130):.1f},{RY(0.06+0.0030*130):.1f}" fill="none" stroke="#2a5fd0" stroke-width="3.5"/>
<circle cx="{RX(40):.1f}" cy="{RY(0.0):.1f}" r="4" fill="#2a5fd0"/><text x="{RX(40)+8:.1f}" y="{RY(0.0)-10:.1f}" font-size="12" fill="#2a5fd0">T_c: ρ drops to exactly 0</text>
<text x="{RX(118):.1f}" y="{RY(0.12+0.0043*118)-10:.1f}" font-size="12" fill="#1f6f6b" font-weight="700" text-anchor="middle">metal: ρ rises with T</text>
<text x="{RX(32):.1f}" y="44" font-size="12" fill="#a0402f" font-weight="700">semiconductor: ρ falls with T</text>
<text x="{RX(100):.1f}" y="{RY(0.06+0.0030*100)+22:.1f}" font-size="12" fill="#2a5fd0" font-weight="700">superconductor (blue)</text>
<text x="330" y="290" text-anchor="middle" font-size="13">temperature T →</text><text x="30" y="140" transform="rotate(-90 30,140)" text-anchor="middle" font-size="13">resistivity ρ</text>
</svg>''')

# 4. Hysteresis loops soft vs hard
HX = lambda h: 330 + h * 100; HY = lambda b: 160 - b * 100
def loop(hc, br, hs=2.8):
    up = [(h/10, br+(1.0-br)*math.tanh((h/10 - (-hc))*1.0*(1.4/ max(hc,0.3)) ) ) for h in range(-28, 29)]
    # simple parametrisation using tanh branches
    def branch(sign):
        xs = [i/10 for i in range(-28, 29)]
        ys = [math.tanh((x - sign*hc) * (1.8/ (0.4+hc))) for x in xs]
        return xs, ys
    return branch(+1), branch(-1)
def curve(hc, col):
    xs = [i/10 for i in range(-28, 29)]
    k = 2.2/(0.35+hc)
    up = [math.tanh((x + hc)*k) for x in xs]       # increasing field branch
    dn = [math.tanh((x - hc)*k) for x in xs]       # decreasing field branch
    return (f'<polyline points="{pts([HX(x) for x in xs],[HY(y) for y in up])}" fill="none" stroke="{col}" stroke-width="3.5"/>'
            f'<polyline points="{pts([HX(x) for x in xs],[HY(y) for y in dn])}" fill="none" stroke="{col}" stroke-width="3.5"/>')
w("fig_hyst", f'''<svg viewBox="0 0 660 320" role="img" aria-label="Hysteresis loops of a soft and a hard magnet">
<line x1="40" y1="160" x2="620" y2="160" stroke="#333" stroke-width="2"/><line x1="330" y1="20" x2="330" y2="300" stroke="#333" stroke-width="2"/>
{curve(0.3,"#1f6f6b")}{curve(1.5,"#a0402f")}
<text x="620" y="152" text-anchor="end" font-size="13">H (applied field)</text><text x="338" y="30" font-size="13">B (or M)</text>
<text x="{HX(0.3)+4:.1f}" y="{HY(-0.0)+16:.1f}" font-size="11" fill="#1f6f6b">H_c (soft: small)</text>
<text x="{HX(1.5)+4:.1f}" y="{HY(-0.0)+16:.1f}" font-size="11" fill="#a0402f">H_c (hard: large)</text>
<text x="338" y="{HY(0.97)-4:.1f}" font-size="11">saturation</text>
<text x="338" y="{HY(0.9)+38:.1f}" font-size="11">remanence B_r (at H = 0)</text>
<text x="60" y="48" font-size="13" fill="#1f6f6b" font-weight="700">thin loop: soft magnet</text><text x="60" y="64" font-size="12" fill="#1f6f6b">low loss → transformer cores</text>
<text x="60" y="288" font-size="13" fill="#a0402f" font-weight="700">fat loop: hard magnet</text><text x="60" y="304" font-size="12" fill="#a0402f">holds magnetisation → permanent magnets, memory</text>
</svg>''')

# 5. Quantum-dot band gap vs diameter (effective-mass model, CdSe)
e=1.602e-19; hbar=1.0546e-34; m0=9.109e-31; mu=1/(1/0.13+1/0.45)*m0
def eg(d_nm):
    R=d_nm*0.5e-9
    return 1.74 + hbar**2*math.pi**2/(2*mu*R**2)/e - 1.8*e**2/(4*math.pi*10*8.854e-12*R)/e
QX=lambda d: 70+(d-2.5)*85; QY=lambda g: 260-(g-1.5)*75
ds=[2.5+i*0.1 for i in range(0,61)]
w("fig_qd", f'''<svg viewBox="0 0 640 320" role="img" aria-label="Band gap of a CdSe quantum dot versus diameter, effective mass model">
<line x1="70" y1="20" x2="70" y2="260" stroke="#333" stroke-width="2"/><line x1="70" y1="260" x2="600" y2="260" stroke="#333" stroke-width="2"/>
<line x1="70" y1="{QY(1.74):.1f}" x2="600" y2="{QY(1.74):.1f}" stroke="#777" stroke-dasharray="5 4"/><text x="80" y="{QY(1.74)+16:.1f}" font-size="12" fill="#555">bulk CdSe: 1.74 eV (≈ 713 nm)</text>
<polyline points="{pts([QX(d) for d in ds],[QY(eg(d)) for d in ds])}" fill="none" stroke="#7a4a8a" stroke-width="3.5"/>
<g font-size="12" fill="#333"><circle cx="{QX(4):.1f}" cy="{QY(eg(4)):.1f}" r="5" fill="#2a8a4a"/><text x="{QX(4)+8:.1f}" y="{QY(eg(4))-6:.1f}">4 nm: 2.54 eV → ~490 nm (blue-green)</text>
<circle cx="{QX(6):.1f}" cy="{QY(eg(6)):.1f}" r="5" fill="#e08a1e"/><text x="{QX(6)+8:.1f}" y="{QY(eg(6))-10:.1f}">6 nm: 2.07 eV → ~600 nm (orange)</text>
<circle cx="{QX(8):.1f}" cy="{QY(eg(8)):.1f}" r="5" fill="#c0392b"/><text x="{QX(8)-8:.1f}" y="{QY(eg(8))-14:.1f}" text-anchor="end">8 nm: 1.91 eV → ~650 nm (red)</text></g>
<text x="335" y="298" text-anchor="middle" font-size="13">dot diameter d (nm) →</text><text x="28" y="140" transform="rotate(-90 28,140)" text-anchor="middle" font-size="13">band gap E_g (eV)</text>
<text x="{QX(2.6):.1f}" y="{QY(eg(2.6))+16:.1f}" font-size="12">smaller dot: larger gap, bluer</text>
</svg>''')

# 6. Surface atom fraction vs diameter (log x)
SX=lambda d: 70+ (math.log10(d)-math.log10(1))*160; SY=lambda f: 260-f*220
ds=[10**(i/20) for i in range(0,61)]
frac=lambda d: max(0,1-((d-0.576)/d)**3) if d>0.6 else 1
w("fig_sav", f'''<svg viewBox="0 0 640 320" role="img" aria-label="Fraction of atoms at the surface versus particle diameter for gold">
<line x1="70" y1="20" x2="70" y2="260" stroke="#333" stroke-width="2"/><line x1="70" y1="260" x2="600" y2="260" stroke="#333" stroke-width="2"/>
<polyline points="{pts([SX(d) for d in ds],[SY(min(1,frac(d))) for d in ds])}" fill="none" stroke="#b8860b" stroke-width="3.5"/>
<g font-size="12"><text x="{SX(1):.1f}" y="276" text-anchor="middle">1 nm</text><text x="{SX(10):.1f}" y="276" text-anchor="middle">10 nm</text><text x="{SX(100):.1f}" y="276" text-anchor="middle">100 nm</text><text x="{SX(1000):.1f}" y="276" text-anchor="middle">1 µm</text>
<text x="64" y="{SY(0):.1f}" text-anchor="end">0</text><text x="64" y="{SY(0.5):.1f}" text-anchor="end">50 %</text><text x="64" y="{SY(1.0):.1f}" text-anchor="end">100 %</text></g>
<circle cx="{SX(3):.1f}" cy="{SY(frac(3)):.1f}" r="5" fill="#b3261e"/><text x="{SX(3)+8:.1f}" y="{SY(frac(3))-4:.1f}" font-size="12">3 nm: ~47 % at surface</text>
<circle cx="{SX(10):.1f}" cy="{SY(frac(10)):.1f}" r="5" fill="#b3261e"/><text x="{SX(10)+8:.1f}" y="{SY(frac(10))-6:.1f}" font-size="12">10 nm: ~16 %</text>
<circle cx="{SX(100):.1f}" cy="{SY(frac(100)):.1f}" r="5" fill="#b3261e"/><text x="{SX(100)+8:.1f}" y="{SY(frac(100))-8:.1f}" font-size="12">100 nm: ~1.7 %</text>
<text x="335" y="306" text-anchor="middle" font-size="13">particle diameter (log scale) →</text><text x="22" y="140" transform="rotate(-90 22,140)" text-anchor="middle" font-size="13">atoms at the surface</text>
</svg>''')
print(sorted(p.name for p in OUT.glob("*.svg")))
