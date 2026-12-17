"""Generate reusable hub-and-spoke SVG diagrams into templates/m1/svg/.

Run:  python3 -I scripts/make_svgs.py
Colours are set via attributes (light theme only), viewBox always set.
"""
import math
import os
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "templates", "m1", "svg")
os.makedirs(OUT, exist_ok=True)

PALETTE = ["#9a3412", "#1d4e89", "#1f6b45", "#5b3a8c", "#a16207", "#0f766e",
           "#b4235a", "#4d5b1a", "#7c3aed", "#b45309", "#0369a1", "#6b4423"]


def hub(name, center, items, w=780, h=540, rx=300, ry=190, bw=158, bh=50, start=-90, title=None):
    cx, cy = w / 2, h / 2 + (8 if title else 0)
    n = len(items)
    parts = [f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" role="img" '
             f'aria-label="{escape(title or name)}" font-family="Georgia, serif">']
    parts.append(f'<rect width="{w}" height="{h}" fill="#fffdf8"/>')
    if title:
        parts.append(f'<text x="{w/2}" y="24" text-anchor="middle" font-size="16" font-weight="700" fill="#2b2118">{escape(title)}</text>')
    pos = []
    for i in range(n):
        a = math.radians(start + i * 360 / n)
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for i, (x, y) in enumerate(pos):
        parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="#cdbf9f" stroke-width="2"/>')
    # centre
    cl = center
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="92" ry="52" fill="#9a3412" stroke="#7c2a0e" stroke-width="2"/>')
    for k, line in enumerate(cl):
        y = cy + (k - (len(cl) - 1) / 2) * 18 + 5
        parts.append(f'<text x="{cx}" y="{y:.1f}" text-anchor="middle" font-size="15" font-weight="700" fill="#ffffff">{escape(line)}</text>')
    for i, ((x, y), it) in enumerate(zip(pos, items)):
        col = PALETTE[i % len(PALETTE)]
        parts.append(f'<rect x="{x-bw/2:.1f}" y="{y-bh/2:.1f}" width="{bw}" height="{bh}" rx="9" fill="#ffffff" stroke="{col}" stroke-width="2.4"/>')
        parts.append(f'<rect x="{x-bw/2:.1f}" y="{y-bh/2:.1f}" width="8" height="{bh}" rx="3" fill="{col}"/>')
        for k, line in enumerate(it):
            ly = y + (k - (len(it) - 1) / 2) * 16 + 5
            weight = "700" if k == 0 else "400"
            size = 13 if k == 0 else 11.5
            parts.append(f'<text x="{x+4:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="#2b2118">{escape(line)}</text>')
    parts.append("</svg>")
    with open(os.path.join(OUT, name + ".svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("wrote", name)


# 1. anatomy of a TK definition (5 spokes)
hub("tk_definition", ["Traditional", "Knowledge"], [
    ["WHAT", "knowledge, skills,", "practices, know-how"],
    ["TIME", "handed down across", "generations"],
    ["WHO", "held by a community,", "not one inventor"],
    ["WHERE", "rooted in a place", "and its resources"],
    ["WHY", "part of identity,", "livelihood, belief"],
], h=470, rx=290, ry=165, bh=56, bw=190, title="Five questions that every definition of TK answers")

# 2. scope of TK (12 spokes)
hub("tk_scope", ["Scope of", "Traditional", "Knowledge"], [
    ["Agriculture", "& food", "seeds, millets, rotation"],
    ["Medicine", "& health", "Ayurveda, Siddha, Yoga"],
    ["Water", "management", "eri, johad, stepwells"],
    ["Architecture", "& planning", "Vastu, temple, vernacular"],
    ["Metals", "& materials", "iron pillar, wootz, bronze"],
    ["Textiles", "& crafts", "weaving, dyeing, pottery"],
    ["Maths &", "astronomy", "zero, calendars, Jyotisha"],
    ["Performing", "arts", "dance, music, theatre"],
    ["Ecology &", "conservation", "sacred groves, commons"],
    ["Governance", "& law", "Dharmashastra, Arthashastra"],
    ["Language &", "literature", "grammar, epics, folk song"],
    ["Philosophy &", "spirituality", "darshanas, yoga, ethics"],
], w=840, h=640, rx=330, ry=235, bw=170, bh=58, title="Where traditional knowledge shows up")

# 3. Features of Indian culture hub (8 spokes)
hub("features_hub", ["Features of", "Indian", "Culture"], [
    ["Unity in", "diversity", "many, yet one"],
    ["Spirituality", "& dharma", "meaning and duty"],
    ["Tolerance", "& pluralism", "many paths accepted"],
    ["Continuity", "& adaptability", "old roots, new forms"],
    ["Family &", "social bonds", "ashramas, samskaras"],
    ["Arts &", "languages", "classical and folk"],
    ["Festivals", "& customs", "seasons and values"],
    ["Core values", "ahimsa, seva", "world as one family"],
], w=820, h=540, rx=320, ry=200, bw=176, bh=56, title="Eight recurring features of Indian culture")

# 4. Vedangas (6 limbs around the Veda)
hub("vedangas", ["The Veda", "and its six", "limbs"], [
    ["Shiksha", "phonetics, sound", "and accent"],
    ["Kalpa", "ritual procedure", "step by step"],
    ["Vyakarana", "grammar", "Panini"],
    ["Nirukta", "etymology and", "word meaning, Yaska"],
    ["Chandas", "metre and rhythm", "Pingala"],
    ["Jyotisha", "astronomy and", "timing of rites"],
], w=780, h=470, rx=285, ry=165, bw=188, bh=58, title="The six Vedangas: support sciences for the Veda")
