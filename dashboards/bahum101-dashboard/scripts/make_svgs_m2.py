"""Generate Module 2 diagrams into templates/m2/svg/.

Run:  python3 -I scripts/make_svgs_m2.py
Rules: viewBox always set, no HTML tags inside <text>, light paper colours,
arrow markers use userSpaceOnUse so heads stay a fixed size.
"""
import math
import os
import textwrap
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "m2", "svg")
os.makedirs(OUT, exist_ok=True)

PAL = ["#0f766e", "#1d4e89", "#9a3412", "#5b3a8c", "#a16207", "#b4235a", "#1f6b45", "#0369a1", "#6b4423", "#7c3aed"]
ACCENT = "#0f766e"
INK = "#2b2118"
PAPER = "#fffdf8"
LINE = "#cdbf9f"
FONT = 'font-family="Georgia, serif"'

MARKER = ('<defs><marker id="ah" viewBox="0 0 9 9" refX="8" refY="4.5" markerWidth="12" markerHeight="12" '
          'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="#5a4a3a"/></marker></defs>')


def head(w, h, label, title=None):
    s = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{escape(label)}" {FONT}>',
         MARKER, f'<rect width="{w}" height="{h}" fill="{PAPER}"/>']
    if title:
        s.append(f'<text x="{w/2}" y="24" text-anchor="middle" font-size="15.5" font-weight="700" fill="{INK}">{escape(title)}</text>')
    return s


def save(name, parts):
    parts.append("</svg>")
    svg = "\n".join(parts)
    uid = "ah-" + name.replace("_", "-")
    svg = svg.replace('id="ah"', f'id="{uid}"').replace("url(#ah)", f"url(#{uid})")
    assert "<i>" not in svg and "<b>" not in svg
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write(svg)


def wrap(t, width_px, size):
    n = max(6, int(width_px / (size * 0.52)))
    return textwrap.wrap(t, n) or [""]


def txt(x, y, t, size=12, weight="400", anchor="middle", fill=INK):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}">{escape(t)}</text>')


def box(parts, x, y, w, h, headtxt, lines, col, hs=13, ls=11.5, fill="#ffffff", align="middle"):
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="9" fill="{fill}" stroke="{col}" stroke-width="2.2"/>')
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="7" height="{h:.1f}" rx="3" fill="{col}"/>')
    inner = w - 22
    cx = x + 7 + (w - 7) / 2
    yy = y + 8 + hs
    for ln in wrap(headtxt, inner, hs):
        parts.append(txt(cx, yy, ln, hs, "700"))
        yy += hs + 3
    yy += 2
    for l in lines:
        for ln in wrap(l, inner, ls):
            parts.append(txt(cx, yy, ln, ls))
            yy += ls + 4


def need_h(headtxt, lines, w, hs=13, ls=11.5):
    inner = w - 22
    h = 8 + len(wrap(headtxt, inner, hs)) * (hs + 3) + 2
    for l in lines:
        h += len(wrap(l, inner, ls)) * (ls + 4)
    return h + 8


def chain(name, boxes, w=780, title=None, note=None, label=None):
    """Horizontal chain of boxes with arrows, wrapping to rows of at most 4."""
    per = 4 if len(boxes) > 5 else len(boxes)
    rows = [boxes[i:i + per] for i in range(0, len(boxes), per)]
    gap = 34
    bw = (w - 40 - gap * (per - 1)) / per
    y0 = 46 if title else 16
    parts_rows = []
    y = y0
    for r in rows:
        rh = max(need_h(b[0], b[1], bw) for b in r)
        parts_rows.append((y, rh, r))
        y += rh + 34
    h = y - 34 + 18 + (26 if note else 0)
    p = head(w, h, label or title or name, title)
    for ri, (ry, rh, r) in enumerate(parts_rows):
        for i, b in enumerate(r):
            x = 20 + i * (bw + gap)
            col = PAL[(ri * per + i) % len(PAL)]
            box(p, x, ry, bw, rh, b[0], b[1], col)
            if i < len(r) - 1:
                p.append(f'<line x1="{x+bw+3:.1f}" y1="{ry+rh/2:.1f}" x2="{x+bw+gap-3:.1f}" y2="{ry+rh/2:.1f}" stroke="#5a4a3a" stroke-width="2" marker-end="url(#ah)"/>')
        if ri < len(parts_rows) - 1:
            ny = parts_rows[ri + 1][0]
            lastx = 20 + (len(r) - 1) * (bw + gap) + bw / 2
            firstx = 20 + bw / 2
            my = ry + rh + 17
            p.append(f'<path d="M{lastx:.1f},{ry+rh+2} V{my} H{firstx:.1f} V{ny-3}" fill="none" stroke="#5a4a3a" stroke-width="2" marker-end="url(#ah)"/>')
    if note:
        p.append(txt(w / 2, h - 12, note, 12, "400"))
    save(name, p)


def cards(name, items, cols=3, w=780, title=None, label=None, note=None):
    gap = 14
    bw = (w - 40 - gap * (cols - 1)) / cols
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    y = 44 if title else 14
    placed = []
    for r in rows:
        rh = max(need_h(b[0], b[1], bw) for b in r)
        placed.append((y, rh, r))
        y += rh + gap
    h = y - gap + 14 + (24 if note else 0)
    p = head(w, h, label or title or name, title)
    for ri, (ry, rh, r) in enumerate(placed):
        for i, b in enumerate(r):
            box(p, 20 + i * (bw + gap), ry, bw, rh, b[0], b[1], PAL[(ri * cols + i) % len(PAL)])
    if note:
        p.append(txt(w / 2, h - 10, note, 12))
    save(name, p)


def hub(name, center, items, w=780, h=500, rx=290, ry=165, bw=180, title=None, label=None):
    cx, cy = w / 2, h / 2 + (12 if title else 0)
    n = len(items)
    p = head(w, h, label or title or name, title)
    pos = []
    for i in range(n):
        a = math.radians(-90 + i * 360 / n)
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for x, y in pos:
        p.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{LINE}" stroke-width="2"/>')
    p.append(f'<ellipse cx="{cx}" cy="{cy}" rx="96" ry="50" fill="{ACCENT}" stroke="#2b2118" stroke-width="2"/>')
    for k, ln in enumerate(center):
        p.append(txt(cx, cy + (k - (len(center) - 1) / 2) * 18 + 5, ln, 14.5, "700", fill="#ffffff"))
    for i, ((x, y), it) in enumerate(zip(pos, items)):
        bh = need_h(it[0], it[1], bw)
        box(p, x - bw / 2, y - bh / 2, bw, bh, it[0], it[1], PAL[(i + 1) % len(PAL)])
    save(name, p)


def bars(name, labels, values, title, unit="", ref=None, ref_label=None, w=780, h=330, fmt="{:g}", colors=None, ymin=0, note=None):
    p = head(w, h, title, title)
    left, right, top, bot = 70, (112 if ref is not None else 30), 50, 58 + (16 if note else 0)
    ph = h - top - bot
    hi = max(values + ([ref] if ref else []))
    span = (hi - ymin) * 1.18
    def Y(v):
        return top + ph - (v - ymin) / span * ph
    raw = span / 4
    mag = 10 ** math.floor(math.log10(raw))
    stepv = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)
    ticks = []
    t0 = math.ceil(ymin / stepv) * stepv
    while t0 <= ymin + span + 1e-9:
        ticks.append(t0)
        t0 += stepv
    for v in ticks:
        yy = Y(v)
        p.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{w-right}" y2="{yy:.1f}" stroke="#e8dfc9" stroke-width="1"/>')
        p.append(txt(left - 8, yy + 4, (f"{v:.2f}" if span < 6 else f"{v:,.0f}"), 10.5, anchor="end"))
    p.append(f'<line x1="{left}" y1="{top+ph}" x2="{w-right}" y2="{top+ph}" stroke="{INK}" stroke-width="1.5"/>')
    n = len(values)
    slot = (w - left - right) / n
    bw = min(70, slot * 0.6)
    for i, (l, v) in enumerate(zip(labels, values)):
        x = left + slot * i + (slot - bw) / 2
        col = (colors[i] if colors else PAL[0])
        p.append(f'<rect x="{x:.1f}" y="{Y(v):.1f}" width="{bw:.1f}" height="{top+ph-Y(v):.1f}" fill="{col}" opacity="0.9"/>')
        p.append(txt(x + bw / 2, Y(v) - 6, fmt.format(v), 11.5, "700"))
        for k, ln in enumerate(wrap(l, slot - 6, 11)):
            p.append(txt(x + bw / 2, top + ph + 16 + k * 13, ln, 11))
    if ref is not None:
        yy = Y(ref)
        p.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{w-right}" y2="{yy:.1f}" stroke="#b4235a" stroke-width="2" stroke-dasharray="6 4"/>')
        p.append(txt(w - right + 6, yy + 4, ref_label or str(ref), 11.5, "700", anchor="start", fill="#b4235a"))
    if unit:
        p.append(f'<text x="16" y="{top+ph/2}" text-anchor="middle" font-size="11" fill="{INK}" transform="rotate(-90 16 {top+ph/2})">{escape(unit)}</text>')
    if note:
        p.append(txt(w / 2, h - 8, note, 11.5))
    save(name, p)


def ranges(name, rows, lo, hi, step, title, w=780, note=None, unit=""):
    """rows: (label, start, end, colour_index, marker_or_None, tag)"""
    rh = 34
    top = 50
    left = 230
    right = 30
    h = top + rh * len(rows) + 46 + (18 if note else 0)
    p = head(w, h, title, title)
    span = hi - lo
    def X(v):
        return left + (v - lo) / span * (w - left - right)
    v = lo
    while v <= hi:
        p.append(f'<line x1="{X(v):.1f}" y1="{top-6}" x2="{X(v):.1f}" y2="{top+rh*len(rows)}" stroke="#e8dfc9" stroke-width="1"/>')
        p.append(txt(X(v), top + rh * len(rows) + 16, f"{v:g}", 10.5))
        v += step
    if unit:
        p.append(txt((left + w - right) / 2, top + rh * len(rows) + 33, unit, 11))
    for i, (lab, a, b, ci, mk, tag) in enumerate(rows):
        y = top + i * rh
        col = PAL[ci % len(PAL)]
        p.append(txt(left - 10, y + 20, lab, 12, "700", anchor="end"))
        p.append(f'<rect x="{X(a):.1f}" y="{y+7}" width="{max(3, X(b)-X(a)):.1f}" height="20" rx="4" fill="{col}" opacity="0.85"/>')
        if mk is not None:
            p.append(f'<circle cx="{X(mk):.1f}" cy="{y+17}" r="5.5" fill="#ffffff" stroke="{INK}" stroke-width="2"/>')
        if tag:
            tx = X(b) + 6
            anchor = "start"
            if tx > w - 150:
                tx = X(a) - 6
                anchor = "end"
            p.append(txt(tx, y + 21, tag, 10.5, anchor=anchor))
    if note:
        p.append(txt(w / 2, h - 6, note, 11.5))
    save(name, p)


def timeline(name, events, w=780, title=None, h=None, label=None):
    """events: (label, sublabel). Evenly spaced along a line, alternating above/below."""
    n = len(events)
    h = h or 280
    mid = h / 2 + (10 if title else 0)
    p = head(w, h, label or title or name, title)
    p.append(f'<line x1="24" y1="{mid}" x2="{w-24}" y2="{mid}" stroke="{INK}" stroke-width="3"/>')
    slot = (w - 80) / (n - 1) if n > 1 else 0
    for i, (a, b) in enumerate(events):
        x = 40 + slot * i
        up = i % 2 == 0
        col = PAL[i % len(PAL)]
        p.append(f'<circle cx="{x:.1f}" cy="{mid}" r="7" fill="{col}" stroke="#ffffff" stroke-width="2"/>')
        y1, y2 = (mid - 12, mid - 44) if up else (mid + 12, mid + 44)
        p.append(f'<line x1="{x:.1f}" y1="{y1}" x2="{x:.1f}" y2="{y2}" stroke="{col}" stroke-width="2"/>')
        ww = min(slot * 2 - 40, 132)
        ww = max(ww, 96)
        bx = min(max(x - ww / 2, 6), w - ww - 6)
        lines = wrap(b, ww - 8, 10.5)
        bh = 22 + len(lines) * 13
        by = y2 - bh if up else y2
        p.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{ww:.1f}" height="{bh}" rx="7" fill="#ffffff" stroke="{col}" stroke-width="1.8"/>')
        p.append(txt(bx + ww / 2, by + 15, a, 12, "700"))
        for k, ln in enumerate(lines):
            p.append(txt(bx + ww / 2, by + 28 + k * 13, ln, 10.5))
    save(name, p)


def stack(name, layers, w=780, title=None, label=None, lw=520, side=None):
    """Vertical stack of wide bars (e.g. levels, pyramid-like) with optional right-hand note column."""
    y = 46 if title else 14
    placed = []
    for hd, lines in layers:
        hh = need_h(hd, lines, lw)
        placed.append((y, hh, hd, lines))
        y += hh + 10
    h = y + 6
    p = head(w, h, label or title or name, title)
    for i, (yy, hh, hd, lines) in enumerate(placed):
        box(p, 20, yy, lw, hh, hd, lines, PAL[i % len(PAL)])
    if side:
        sx = 20 + lw + 20
        sw = w - sx - 20
        sh = h - (46 if title else 14) - 10
        p.append(f'<rect x="{sx}" y="{46 if title else 14}" width="{sw}" height="{sh}" rx="10" fill="#f7efe0" stroke="#d9ccb4"/>')
        yy = (46 if title else 14) + 22
        for k, s in enumerate(side):
            for ln in wrap(s, sw - 24, 12 if k else 13):
                p.append(txt(sx + 12, yy, ln, 13 if k == 0 else 12, "700" if k == 0 else "400", anchor="start"))
                yy += 17
            yy += 4
    save(name, p)


def table_svg(name, header, rows, colw, w=780, title=None, label=None):
    """Simple grid table as a diagram."""
    y = 44 if title else 14
    hh = 30
    p0 = []
    h_est = y + hh
    rls = []
    for r in rows:
        mx = 1
        for c, cw in zip(r, colw):
            mx = max(mx, len(wrap(c, cw - 12, 11.5)))
        rls.append(mx * 15 + 12)
        h_est += rls[-1]
    h = h_est + 14
    p = head(w, h, label or title or name, title)
    x0 = 20
    x = x0
    for i, (hd, cw) in enumerate(zip(header, colw)):
        p.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{hh}" fill="{ACCENT}"/>')
        p.append(txt(x + cw / 2, y + 20, hd, 12.5, "700", fill="#ffffff"))
        x += cw
    yy = y + hh
    for ri, r in enumerate(rows):
        x = x0
        for ci, (c, cw) in enumerate(zip(r, colw)):
            fill = "#ffffff" if ri % 2 == 0 else "#f7efe0"
            p.append(f'<rect x="{x}" y="{yy}" width="{cw}" height="{rls[ri]}" fill="{fill}" stroke="#d9ccb4"/>')
            for k, ln in enumerate(wrap(c, cw - 12, 11.5)):
                if ci == 0:
                    p.append(txt(x + 8, yy + 19 + k * 15, ln, 11.5, "700", anchor="start"))
                else:
                    p.append(txt(x + 8, yy + 19 + k * 15, ln, 11.5, anchor="start"))
            x += cw
        yy += rls[ri]
    save(name, p)


if __name__ == "__main__":
    import importlib.util, sys
    here = os.path.dirname(os.path.abspath(__file__))
    spec = importlib.util.spec_from_file_location("m2_diagrams", os.path.join(here, "m2_diagrams.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["m2_diagrams"] = mod
    spec.loader.exec_module(mod)
    mod.build(sys.modules[__name__])
    print("wrote", len(os.listdir(OUT)), "svgs")
