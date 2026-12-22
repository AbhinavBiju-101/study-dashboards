"""Generates static/hub-anim.css: animated chat backgrounds (tiled SVG layers that scroll) and animated chat-colour rules.
Run: python3 tools/gen_anim.py"""
import random, urllib.parse, os
def uri(svg): return 'url("data:image/svg+xml,' + urllib.parse.quote(svg, safe="/:=' ") .replace('"', "'") + '")'
def tile(w, h, inner): return uri('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (w, h, w, h, inner))
def rnd(seed): return random.Random(seed)
def scatter(w, h, n, seed, fn, margin=8):
    r = rnd(seed); return ''.join(fn(r.uniform(margin, w - margin), r.uniform(margin, h - margin), r) for _ in range(n))

BG = []   # (id, base, [(tile_uri, w, h, dx, dy)], dur, alt, extra_css)
def add(id, base, layers, dur, alt=False, empty_white=False): BG.append((id, base, layers, dur, alt, empty_white))

# rain
def streak(x, y, r): L = r.uniform(18, 34); return '<path d="M%.1f %.1fL%.1f %.1f" stroke="rgba(200,225,255,%.2f)" stroke-width="%.1f" stroke-linecap="round"/>' % (x, y, x - 3, y + L, r.uniform(.35, .7), r.uniform(1, 1.8))
add('rain', 'linear-gradient(#3b5068,#1b2735)', [(tile(90, 100, scatter(90, 100, 4, 1, streak, 12)), 90, 100, 0, 100), (tile(130, 160, scatter(130, 160, 6, 2, streak, 12)), 130, 160, 0, 160), (tile(70, 70, scatter(70, 70, 2, 3, streak, 10)), 70, 70, 0, 70)], 0.9, False, True)
# snow
def flake(x, y, r): s = r.uniform(1.4, 3.2); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(255,255,255,%.2f)"/>' % (x, y, s, r.uniform(.6, .95))
add('snow', 'linear-gradient(#5d7fa8,#c9dcf0)', [(tile(120, 160, scatter(120, 160, 7, 4, flake)), 120, 160, 0, 160), (tile(180, 240, scatter(180, 240, 9, 5, flake)), 180, 240, -180, 240), (tile(90, 120, scatter(90, 120, 4, 6, flake)), 90, 120, 90, 120)], 9)
# starfield
def star(x, y, r): s = r.uniform(.7, 1.7); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(255,255,255,%.2f)"/>' % (x, y, s, r.uniform(.5, 1))
add('starfield', 'radial-gradient(ellipse at 50% 120%,#1b2a6b,#07091a 60%)', [(tile(140, 140, scatter(140, 140, 6, 7, star)), 140, 140, -140, 140), (tile(220, 220, scatter(220, 220, 8, 8, star)), 220, 220, -220, 220), (tile(320, 320, scatter(320, 320, 10, 9, star)), 320, 320, -320, 320)], 16, False, True)
# aurora (soft wide ribbons)
def ribbon(w, h, c1, c2):
    return '<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset=".35" stop-color="%s" stop-opacity=".55"/><stop offset=".65" stop-color="%s" stop-opacity=".5"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient></defs><path d="M0 %d C%d 0 %d %d %d %d V%d C%d %d %d 0 0 %d Z" fill="url(#g)"/>' % (c1, c1, c2, c2, h * .45, w * .3, w * .6, h * .8, w, h * .5, h * .75, w * .6, h, w * .3, h * .45 + h * .2)
add('aurorabg', 'linear-gradient(#08122e,#0b2a3a 70%,#0b3a3a)', [(tile(600, 200, ribbon(600, 200, '#3dffb0', '#7a6bff')), 600, 200, 600, 0), (tile(900, 260, ribbon(900, 260, '#7a6bff', '#3dd6ff')), 900, 260, -900, 0)], 16, False, True)
# bubbles
def bubble(x, y, r): s = r.uniform(3, 9); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(255,255,255,.08)" stroke="rgba(255,255,255,%.2f)" stroke-width="1.2"/>' % (x, y, s, r.uniform(.35, .7))
add('bubblesbg', 'linear-gradient(#0a4a7a,#06233f)', [(tile(110, 150, scatter(110, 150, 4, 10, bubble, 14)), 110, 150, 0, -150), (tile(160, 220, scatter(160, 220, 5, 11, bubble, 14)), 160, 220, 0, -220), (tile(90, 120, scatter(90, 120, 3, 12, bubble, 12)), 90, 120, 0, -120)], 10, False, True)
# embers
def ember(x, y, r): s = r.uniform(1, 2.6); c = r.choice(['#ffb347', '#ff7a2f', '#ffd27a']); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, s, c, r.uniform(.5, 1))
add('embersbg', 'radial-gradient(ellipse at 50% 130%,rgba(255,110,30,.55),transparent 60%),linear-gradient(#12060a,#3b0a08)', [(tile(100, 160, scatter(100, 160, 5, 13, ember)), 100, 160, 30, -160), (tile(160, 240, scatter(160, 240, 7, 14, ember)), 160, 240, -40, -240), (tile(70, 100, scatter(70, 100, 3, 15, ember)), 70, 100, 0, -100)], 7, False, True)
# matrix
def column(x, h, r):
    n = r.randint(5, 9); y0 = r.uniform(0, h - n * 14); o = ''
    for i in range(n): o += '<text x="%.0f" y="%.0f" font-family="monospace" font-size="13" fill="#4dff88" opacity="%.2f">%s</text>' % (x, y0 + i * 14 + 12, .2 + .8 * i / n, r.choice('01ABCDEF/=+*'))
    return o
def mat(w, h, seed): r = rnd(seed); return ''.join(column(8 + i * 18, h, r) for i in range(w // 18))
add('matrixbg', '#03120a', [(tile(126, 240, mat(126, 240, 16)), 126, 240, 0, 240), (tile(180, 340, mat(180, 340, 17)), 180, 340, 0, 340)], 6, False, True)
# sunset flow (wide gradient, alternate)
BG.append(('sunsetwave', 'linear-gradient(120deg,#ff9966,#ff5e62,#a24bcf,#4b79cf,#2fd0b0,#ff9966)', [], 14, True, False))
# fireflies
def fly(x, y, r): s = r.uniform(1.6, 2.8); return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(225,255,140,.18)"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(240,255,170,.95)"/>' % (x, y, s * 3, x, y, s * .8)
add('fireflybg', 'linear-gradient(#0b1d12,#16361f)', [(tile(150, 190, scatter(150, 190, 4, 18, fly, 18)), 150, 190, 150, -190), (tile(230, 280, scatter(230, 280, 5, 19, fly, 18)), 230, 280, -230, -280)], 18, False, True)
# confetti
def conf(x, y, r): c = r.choice(['#ff5a5f', '#ffb400', '#2fb8ac', '#5a7bff', '#c05cff']); a = r.uniform(0, 180); return '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1" fill="%s" transform="rotate(%.0f %.1f %.1f)"/>' % (x, y, r.uniform(5, 9), r.uniform(3, 5), c, a, x, y)
add('confettibg', '#fff8ee', [(tile(110, 140, scatter(110, 140, 5, 20, conf, 12)), 110, 140, 0, 140), (tile(170, 220, scatter(170, 220, 7, 21, conf, 12)), 170, 220, 170, 220)], 8)
# synth grid
GRID = '<path d="M0 0H48M0 0V48" stroke="rgba(255,60,200,.5)" stroke-width="1.6" fill="none"/>'
add('neongrid', 'radial-gradient(circle at 50% 12%,rgba(255,200,80,.5),transparent 28%),linear-gradient(#1a0536,#4a0f6e)', [(tile(48, 48, GRID), 48, 48, 0, 48), (tile(48, 48, '<path d="M0 0H48" stroke="rgba(60,240,255,.35)" stroke-width="1" fill="none"/>'), 48, 48, 0, 48)], 2.4, False, True)
# clouds
def cloud(x, y, r): return '<g fill="rgba(255,255,255,%.2f)"><ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f"/><ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f"/><ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f"/></g>' % (r.uniform(.55, .85), x, y, 28, 11, x + 22, y - 6, 22, 11, x - 20, y - 3, 18, 9)
add('cloudsbg', 'linear-gradient(#5aa2e0,#cfe8f8)', [(tile(260, 120, scatter(260, 120, 2, 22, cloud, 40)), 260, 120, 260, 0), (tile(380, 190, scatter(380, 190, 3, 23, cloud, 40)), 380, 190, 380, 0)], 40)
# petals
def petal(x, y, r): a = r.uniform(0, 360); return '<path d="M0 0Q5 -6 10 0Q5 6 0 0Z" transform="translate(%.1f %.1f) rotate(%.0f)" fill="rgba(255,150,185,%.2f)"/>' % (x, y, a, r.uniform(.6, .95))
add('petals', 'linear-gradient(#fff1f5,#ffd6e4)', [(tile(130, 170, scatter(130, 170, 5, 24, petal, 14)), 130, 170, -130, 170), (tile(200, 250, scatter(200, 250, 6, 25, petal, 14)), 200, 250, 200, 250)], 11)


# ---------- rich chat colours (epic / legendary): several independent layers, each on its own clock ----------
# every layer's position (or size) is driven by its own registered custom property, so layers can run at different speeds
def sp(x, y, r): s_ = r.uniform(2.2, 4.2); return '<path d="M%.1f %.1fl%.1f %.1f l%.1f %.1f l-%.1f %.1f l-%.1f -%.1fz" fill="rgba(255,255,255,%.2f)"/>' % (x, y - s_, s_ * .3, s_ * .7, s_ * .7, s_ * .3, s_ * .7, s_ * .3, s_ * .3, s_ * .7, r.uniform(.6, 1))
def dots(c, mn=1, mx=2.2): return lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r.uniform(mn, mx), c, r.uniform(.4, .95))
def tongue(c): return lambda x, y, r: '<path d="M%.1f %.1fq-%.1f -%.1f 0 -%.1fq%.1f %.1f 0 %.1fz" fill="%s" opacity="%.2f"/>' % (x, y, 5, 8, 22 * r.uniform(.7, 1.2), 5, 8, 22 * r.uniform(.7, 1.2), c, r.uniform(.25, .5))
def wave(w, h, c, amp, ph=0, sw=2.4):
    d = 'M0 %.1f' % (h / 2 + amp * __import__('math').sin(ph))
    for i in range(1, 33): d += ' L%.1f %.1f' % (w * i / 32, h / 2 + amp * __import__('math').sin(ph + 6.2832 * i / 32))
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (d, c, sw)
SHEEN = lambda a=.7, w=11: 'linear-gradient(105deg,transparent %d%%,rgba(255,255,255,%s) 50%%,transparent %d%%)' % (50 - w, a, 50 + w)
RICH = {}
# layer: (image, size_w, size_h, kind, dur, dist, delay)  kinds: x (slide left by dist px), y (slide up by dist px), sweep (diagonal sheen window), pulse (breathe between size_w and dist)
def L(img, w, h, kind, dur, dist=0, delay=0): return (img, w, h, kind, dur, dist, delay)
FL = lambda base: (base, 300, 100, 'xp', 8, 0, 0)   # base gradient drifting
RICH['neon'] = ('linear-gradient(90deg,#00c6ff,#7a5cff,#ff2fb3,#7a5cff,#00c6ff)', [
    L(SHEEN(.55, 6), 240, 100, 'sweep', 3.2), L(tile(70, 60, scatter(70, 60, 3, 31, sp)), 70, 60, 'x', 5, 70), L('linear-gradient(0deg,rgba(255,255,255,.14) 0 1px,transparent 1px 3px)', 100, 3, 'y', 1.2, 3)], 6)
RICH['magma'] = ('linear-gradient(90deg,#7a0f0f,#ff5a1f,#ffb347,#ff5a1f,#7a0f0f)', [
    L(tile(60, 70, scatter(60, 70, 3, 32, tongue('#ffe08a'), 12)), 60, 70, 'y', 2.6, 70), L(tile(90, 70, scatter(90, 70, 3, 33, tongue('#ff7a2f'), 12)), 90, 70, 'y', 4.2, 70), L(tile(50, 60, scatter(50, 60, 3, 34, dots('#fff0a0', .8, 1.6))), 50, 60, 'y', 1.7, 60), L(SHEEN(.25, 14), 260, 100, 'sweep', 6.5)], 5)
RICH['toxic'] = ('linear-gradient(90deg,#2a7a1f,#7ed93a,#d4f23a,#7ed93a,#2a7a1f)', [
    L(tile(60, 60, scatter(60, 60, 3, 35, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(255,255,255,.15)" stroke="rgba(255,255,255,.55)" stroke-width="1"/>' % (x, y, r.uniform(2, 5)), 8)), 60, 60, 'y', 3.2, 60), L(tile(90, 60, scatter(90, 60, 3, 36, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="rgba(255,255,255,.12)" stroke="rgba(255,255,255,.45)" stroke-width="1"/>' % (x, y, r.uniform(3, 6)), 9)), 90, 60, 'y', 5.4, 60), L(SHEEN(.35, 10), 240, 100, 'sweep', 4.4)], 7)
RICH['glacier'] = ('linear-gradient(90deg,#3a7ab8,#8fd8f0,#e8f8ff,#8fd8f0,#3a7ab8)', [
    L(tile(80, 70, scatter(80, 70, 5, 37, dots('#fff', .8, 1.9))), 80, 70, 'y', 6, -70), L(tile(120, 70, scatter(120, 70, 4, 38, sp)), 120, 70, 'x', 9, 120), L(SHEEN(.75, 6), 240, 100, 'sweep', 5.2)], 9)
RICH['aurora'] = ('linear-gradient(135deg,#17a589,#6c5ce7)', [
    L(tile(160, 40, wave(160, 40, 'rgba(160,255,220,.5)', 9, 0, 5)), 160, 40, 'x', 7, 160), L(tile(220, 40, wave(220, 40, 'rgba(190,170,255,.5)', 8, 2, 4)), 220, 40, 'x', 11, -220), L(tile(90, 60, scatter(90, 60, 3, 39, sp)), 90, 60, 'x', 6.5, 90)], 8)
RICH['venom'] = ('linear-gradient(135deg,#2fb84a,#6b2fa8)', [
    L('repeating-linear-gradient(115deg,transparent 0 12px,rgba(255,255,255,.12) 12px 18px)', 60, 100, 'x', 2.6, 60), L(tile(80, 70, scatter(80, 70, 3, 40, lambda x, y, r: '<path d="M%.1f %.1fq-3 6 0 9q3 -3 0 -9z" fill="rgba(210,255,160,.7)"/>' % (x, y), 12)), 80, 70, 'y', 3.8, -70), L(SHEEN(.35, 10), 250, 100, 'sweep', 4.8)], 6)
RICH['chrome'] = ('linear-gradient(135deg,#6a7280,#3a4250)', [
    L(SHEEN(.7, 8), 220, 100, 'sweep', 3.4), L(SHEEN(.35, 18), 320, 100, 'sweep', 5.6, 0, 1.4), L(tile(70, 60, scatter(70, 60, 3, 41, sp)), 70, 60, 'x', 8, 70)], 7)
RICH['emeraldshine'] = ('linear-gradient(135deg,#1f9e6a,#0b5a3a)', [
    L(SHEEN(.65, 8), 230, 100, 'sweep', 3.8), L(tile(80, 60, scatter(80, 60, 4, 42, sp)), 80, 60, 'x', 6.5, -80), L(tile(50, 50, scatter(50, 50, 3, 43, dots('#d8ffe8', .8, 1.5))), 50, 50, 'y', 4, 50)], 7)
# legendary: 4-6 layers on different clocks
RICH['rainbow'] = ('linear-gradient(90deg,#ff5a5f,#ffb400,#7ed957,#2fb8ac,#5a7bff,#c05cff,#ff5a5f)', [
    L(SHEEN(.8, 7), 240, 100, 'sweep', 3.6), L(tile(60, 60, scatter(60, 60, 3, 44, sp)), 60, 60, 'x', 3.5, 60), L(tile(100, 60, scatter(100, 60, 4, 45, sp)), 100, 60, 'x', 7, -100), L(tile(70, 50, scatter(70, 50, 3, 46, dots('rgba(255,255,255,.9)', .8, 1.6))), 70, 50, 'y', 4.5, -50),
    L('radial-gradient(circle,rgba(255,255,255,.45),transparent 62%)', 60, 60, 'pulse', 2.4, 130), L('linear-gradient(0deg,transparent,rgba(255,255,255,.22) 50%,transparent)', 100, 80, 'y', 9, 80)], 3.5)
RICH['nebula'] = ('linear-gradient(90deg,#1a0d33,#5a2fc0,#e04a9a,#2fd0e8,#5a2fc0,#1a0d33)', [
    L(tile(120, 50, scatter(120, 50, 5, 47, dots('#fff', .5, 1.3))), 120, 50, 'x', 22, 120), L(tile(80, 50, scatter(80, 50, 4, 48, sp)), 80, 50, 'x', 9, 80), L('radial-gradient(ellipse at 30% 50%,rgba(255,120,220,.35),transparent 60%)', 140, 100, 'x', 14, 140), L('radial-gradient(ellipse at 70% 40%,rgba(80,220,255,.3),transparent 55%)', 180, 100, 'x', 19, -180),
    L('linear-gradient(115deg,transparent 46%,rgba(255,255,255,.85) 50%,transparent 54%)', 300, 100, 'sweep', 7.5, 0, 2.5), L('radial-gradient(circle,rgba(255,255,255,.35),transparent 60%)', 40, 40, 'pulse', 3.4, 90)], 10)
RICH['gilded'] = ('linear-gradient(135deg,#d4a017,#8a6508)', [
    L(SHEEN(.85, 7), 230, 100, 'sweep', 3.8), L(SHEEN(.35, 20), 340, 100, 'sweep', 6.6, 0, 2), L(tile(60, 50, scatter(60, 50, 4, 49, sp)), 60, 50, 'x', 4.4, 60), L(tile(90, 50, scatter(90, 50, 4, 50, sp)), 90, 50, 'x', 8.2, -90), L(tile(60, 50, scatter(60, 50, 3, 51, dots('#fff3b0', .8, 1.6))), 60, 50, 'y', 5, 50),
    L('radial-gradient(circle,rgba(255,240,170,.5),transparent 62%)', 50, 50, 'pulse', 2.8, 120)], 4)
RICH['gold'] = ('linear-gradient(135deg,#d4a017,#8a6508)', [
    L('repeating-linear-gradient(45deg,rgba(255,255,255,.08) 0 2px,transparent 2px 14px)', 40, 40, 'x', 6, 40), L('repeating-linear-gradient(-45deg,rgba(60,30,0,.12) 0 2px,transparent 2px 14px)', 40, 40, 'x', 9, -40), L(SHEEN(.75, 8), 250, 100, 'sweep', 4.4), L(tile(70, 50, scatter(70, 50, 3, 52, sp)), 70, 50, 'x', 7, 70), L('radial-gradient(circle,rgba(255,236,160,.45),transparent 62%)', 50, 50, 'pulse', 3.2, 120)], 4)
RICH['champion'] = ('linear-gradient(135deg,#ffd54a,#d4371e)', [
    L(tile(60, 70, scatter(60, 70, 3, 53, tongue('#fff0a0'), 12)), 60, 70, 'y', 2.2, 70), L(tile(90, 70, scatter(90, 70, 3, 54, tongue('#ff7a2f'), 12)), 90, 70, 'y', 3.6, 70), L(tile(50, 60, scatter(50, 60, 4, 55, dots('#fff3b0', .8, 1.7))), 50, 60, 'y', 1.6, 60),
    L(SHEEN(.7, 8), 250, 100, 'sweep', 4), L('radial-gradient(circle,rgba(255,255,200,.5),transparent 62%)', 50, 50, 'pulse', 1.8, 120), L(tile(70, 50, scatter(70, 50, 3, 56, sp)), 70, 50, 'x', 6, 70)], 4)
RICH['mythic'] = ('linear-gradient(135deg,#1a0d33,#6a2fc0 45%,#e04a9a 75%,#2fd0e8)', [
    L(tile(130, 50, scatter(130, 50, 6, 57, dots('#fff', .5, 1.4))), 130, 50, 'x', 24, 130), L(tile(80, 50, scatter(80, 50, 4, 58, sp)), 80, 50, 'x', 8, 80), L('radial-gradient(ellipse at 30% 50%,rgba(224,74,154,.45),transparent 60%)', 150, 100, 'x', 13, 150), L('radial-gradient(ellipse at 70% 50%,rgba(47,208,232,.4),transparent 55%)', 190, 100, 'x', 17, -190),
    L('linear-gradient(115deg,transparent 42%,rgba(255,255,255,.9) 50%,transparent 58%)', 280, 100, 'sweep', 6, 0, 1), L('linear-gradient(90deg,transparent,rgba(255,215,90,.4),transparent)', 200, 100, 'sweep', 9.5, 0, 4), L('radial-gradient(circle,rgba(255,255,255,.4),transparent 60%)', 40, 40, 'pulse', 2.6, 90)], 9)

def rich_css():
    o = []; props = []
    for id, (base, layers, bdur) in RICH.items():
        imgs, sizes, poss, anims, kfs = [], [], [], [], []
        n = len(layers)
        for i, (img, w, h, kind, dur, dist, delay) in enumerate(layers):
            v = 'r%s%d' % (id, i)
            imgs.append(img)
            if kind == 'sweep':
                sizes.append('%dpx 100%%' % w); poss.append('var(--%s) 0' % v); props.append((v, '<percentage>', '130%'))
                kfs.append('@keyframes %s{0%%{--%s:130%%}55%%,100%%{--%s:-30%%}}' % (v, v, v))
                anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
            elif kind == 'pulse':
                sizes.append('var(--%s) var(--%s)' % (v, v)); poss.append('center'); props.append((v, '<length>', '%dpx' % w))
                kfs.append('@keyframes %s{0%%,100%%{--%s:%dpx}50%%{--%s:%dpx}}' % (v, v, w, v, dist))
                anims.append('%s %ss ease-in-out %ss infinite' % (v, dur, delay))
            elif kind == 'x':
                sizes.append('%dpx %dpx' % (w, h)); poss.append('var(--%s) 0' % v); props.append((v, '<length>', '0px'))
                kfs.append('@keyframes %s{from{--%s:0px}to{--%s:%dpx}}' % (v, v, v, dist))
                anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
            else:  # y
                sizes.append('%dpx %dpx' % (w, h)); poss.append('0 var(--%s)' % v); props.append((v, '<length>', '0px'))
                kfs.append('@keyframes %s{from{--%s:0px}to{--%s:%dpx}}' % (v, v, v, -dist))
                anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
        vb = 'rb' + id
        props.append((vb, '<percentage>', '0%'))
        kfs.append('@keyframes %s{from{--%s:0%%}to{--%s:100%%}}' % (vb, vb, vb))
        anims.append('%s %ss ease-in-out infinite alternate' % (vb, bdur))
        imgs.append(base); sizes.append('300%% 300%%'); poss.append('var(--%s) 50%%' % vb)
        body = 'background-image:%s!important;background-size:%s!important;background-position:%s!important;background-repeat:%s!important;animation:%s!important' % (','.join(imgs), ','.join(sizes), ','.join(poss), ','.join(['no-repeat' if l[3] in ('sweep', 'pulse') else 'repeat' for l in layers] + ['no-repeat']), ','.join(anims))
        sel = ','.join(['#hc[data-thanim=%s] .hc-m.mine' % id, '#hc .hc-m.theirs[data-th=%s]' % id, '.rw-bub[data-an=%s]' % id, '.cth .rw-bub[data-an=%s]' % id] + ['#hc[data-thanim=%s][data-thui] %s' % (id, k) for k in ('.hc-head', '.hc-send', '.hc-fab', '.hc-n')])
        o.append('%s{%s}' % (sel, body)); o += kfs
    pr = ['@property --%s{syntax:"%s";inherits:false;initial-value:%s}' % p for p in props]
    return '\n'.join(pr + o + ['@media (prefers-reduced-motion:reduce){[data-thanim] .hc-m.mine,.rw-bub[data-an]{animation:none!important}}'])

def nlayers(css):
    d = 0; n = 1
    for ch in css:
        d += ch == '('; d -= ch == ')'
        if ch == ',' and d == 0: n += 1
    return n
def px(v): return '%dpx' % v if v else '0'
out = ['/* GENERATED by tools/gen_anim.py: animated chat backgrounds + chat-colour animations */']
for id, base, layers, dur, alt, white in BG:
    sel = '.bgp[data-hcbg=%s],#hc .hc-msgs[data-hcbg=%s]' % (id, id)
    if layers:
        imgs = ','.join(l[0] + ' 0 0/%dpx %dpx' % (l[1], l[2]) for l in layers) + ',' + base
        nb = nlayers(base); frm = ','.join('0 0' for _ in layers) + ',0 0' * nb; to = ','.join('%s %s' % (px(l[3]), px(l[4])) for l in layers) + ',0 0' * nb   # the base gradient is the last layer and must stay put
        out.append('%s{background:%s;animation:ab-%s %ss linear infinite}' % (sel, imgs, id, dur))
        out.append('@keyframes ab-%s{from{background-position:%s}to{background-position:%s}}' % (id, frm, to))
    else:
        out.append('%s{background:%s;background-size:500%% 500%%;animation:ab-%s %ss ease-in-out infinite alternate}' % (sel, base, id, dur))
        out.append('@keyframes ab-%s{from{background-position:0%% 30%%}to{background-position:100%% 70%%}}' % id)
    if white: out.append('#hc .hc-msgs[data-hcbg=%s] .hc-empty{color:#fff}' % id)
out.append('@media (prefers-reduced-motion:reduce){.bgp[data-hcbg],#hc .hc-msgs[data-hcbg]{animation:none!important}}')
# chat colours: flow (moving gradient) and shine (moving highlight over a base)
out.append('''
#hc[data-thanim=flow] .hc-m.mine,#hc .hc-m.theirs[data-th=flow],.rw-bub[data-an=flow],.cth .rw-bub[data-an=flow],#hc[data-thanim=flow][data-thui] .hc-head,#hc[data-thanim=flow][data-thui] .hc-send,#hc[data-thanim=flow][data-thui] .hc-fab,#hc[data-thanim=flow][data-thui] .hc-n{background-size:300% 300%!important;animation:th-flow 7s ease-in-out infinite alternate}
#hc[data-thanim=shine] .hc-m.mine,#hc .hc-m.theirs[data-th=shine],.rw-bub[data-an=shine],#hc[data-thanim=shine][data-thui] .hc-head,#hc[data-thanim=shine][data-thui] .hc-send,#hc[data-thanim=shine][data-thui] .hc-fab{background-size:260% 100%,100% 100%!important;background-repeat:no-repeat!important;animation:th-shine 3.6s linear infinite}
@keyframes th-flow{from{background-position:0% 50%}to{background-position:100% 50%}}
@keyframes th-shine{from{background-position:120% 0,0 0}to{background-position:-40% 0,0 0}}
@media (prefers-reduced-motion:reduce){[data-thanim] .hc-m.mine,.rw-bub[data-an]{animation:none!important}}
/* league badge animations (obsidian + mythic) */
.lg-glow{opacity:.12;animation:lg-glow 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
.lg-fl{animation:lg-fl 3.4s ease-in-out infinite}.lg-tw{animation:lg-tw 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}.lg-tw2{animation-delay:-1.1s}
.lg-wl{animation:lg-wl 2.6s ease-in-out infinite;transform-box:view-box;transform-origin:26px 34px}.lg-wr{animation:lg-wr 2.6s ease-in-out infinite;transform-box:view-box;transform-origin:38px 34px}
.lg-sh{animation:lg-sh 3.8s ease-in-out infinite}
@keyframes lg-glow{0%,100%{opacity:.08;transform:scale(.92)}50%{opacity:.34;transform:scale(1.06)}}
@keyframes lg-fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.6px)}}
@keyframes lg-tw{0%,100%{opacity:.2;transform:scale(.6)}50%{opacity:1;transform:scale(1.15)}}
@keyframes lg-wl{0%,100%{transform:rotate(0)}50%{transform:rotate(-9deg)}}
@keyframes lg-wr{0%,100%{transform:rotate(0)}50%{transform:rotate(9deg)}}
@keyframes lg-sh{0%,55%{transform:translateX(-30px)}100%{transform:translateX(90px)}}
@media (prefers-reduced-motion:reduce){.lg-glow,.lg-fl,.lg-tw,.lg-wl,.lg-wr,.lg-sh{animation:none}}''')

# ---------- rich chat BACKGROUNDS (epic / legendary): every layer owns a registered custom property and its own clock ----------
# layer: (image, w, h, kind, dur, dx, dy, delay)   kinds: m (slide by dx,dy px - use whole tile multiples so it loops), sway (to dx,dy and back),
#        sweep (diagonal window, x%), ysweep (window, y%), pulse (breathe between w and dx px)
def M(img, w, h, dx, dy, dur, delay=0): return (img, w, h, 'm', dur, dx, dy, delay)
def SW(img, w, h, dx, dy, dur, delay=0): return (img, w, h, 'sway', dur, dx, dy, delay)
def XS(img, w, dur, delay=0): return (img, w, 0, 'sweep', dur, 0, 0, delay)
def YS(img, h, dur, delay=0): return (img, 0, h, 'ysweep', dur, 0, 0, delay)
def PU(img, w, big, dur, delay=0, pos='center'): return (img, w, w, 'pulse', dur, big, pos, delay)
RBG = {}   # id -> (base, [layers], base_anim_seconds or 0, white_text)
def T(w, h, n, seed, fn, m=8): return tile(w, h, scatter(w, h, n, seed, fn, m))
def spark(x, y, r):
    s_ = r.uniform(2.5, 5); return '<path d="M%.1f %.1fl%.1f %.1f l%.1f %.1f l-%.1f %.1f l-%.1f -%.1fz" fill="rgba(255,255,255,%.2f)"/>' % (x, y - s_, s_ * .3, s_ * .7, s_ * .7, s_ * .3, s_ * .7, s_ * .3, s_ * .3, s_ * .7, r.uniform(.6, 1))
def dot(c, a, b): return lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r.uniform(a, b), c, r.uniform(.4, 1))
def SH(a, w=6, ang=105, c='255,255,255'): return 'linear-gradient(%ddeg,transparent %d%%,rgba(%s,%s) 50%%,transparent %d%%)' % (ang, 50 - w, c, a, 50 + w)
def GLOW(c, a, at=None): return 'radial-gradient(circle closest-side,rgba(%s,%s),transparent)' % (c, a)
def HLINES(c, a, gap): return 'repeating-linear-gradient(0deg,rgba(%s,%s) 0 1px,transparent 1px %dpx)' % (c, a, gap)
def band(w, h, c, amp, ph, sw): return tile(w, h, wave(w, h, c, amp, ph, sw))
def vstreak(w, h, c, n, seed):
    r = rnd(seed); o = ''
    for _ in range(n):
        x = r.uniform(0, w); ww = r.uniform(6, 26); o += '<rect x="%.1f" y="0" width="%.1f" height="%d" fill="%s" opacity="%.2f"/>' % (x, ww, h, c, r.uniform(.04, .16))
    return tile(w, h, o)
def smoke(x, y, r): return '<ellipse cx="%.0f" cy="%.0f" rx="%.0f" ry="%.0f" fill="rgba(255,190,140,%.2f)"/>' % (x, y, r.uniform(26, 48), r.uniform(14, 26), r.uniform(.04, .09))
def glyph(x, y, r): return '<text x="%.0f" y="%.0f" font-family="monospace" font-size="%d" fill="#7dffa8" opacity="%.2f">%s</text>' % (x, y, r.choice([11, 15, 20]), r.uniform(.15, .6), r.choice('01ｱｲｳｴｵ{}<>/#'))
def hconf(x, y, r): return conf(x, y, r)
def sfish(x, y, r): return '<path d="M%.0f %.0fq8 -6 16 0q-8 6 -16 0zM%.0f %.0fl6 -4v8z" fill="rgba(180,240,255,%.2f)"/>' % (x, y, x + 16, y, r.uniform(.15, .35))
def blade(x, y, r): return '<path d="M%.1f %.1fl2 -26" stroke="rgba(120,255,200,%.2f)" stroke-width="2" stroke-linecap="round" fill="none"/>' % (x, y, r.uniform(.15, .4))
def retro(w, h): return tile(w, h, '<path d="M0 %d H%d" stroke="rgba(60,240,255,.5)" stroke-width="1.6"/>' % (h - 1, w))
def vgrid(w, h): return tile(w, h, '<path d="M0 0V%d" stroke="rgba(255,60,200,.45)" stroke-width="1.6"/>' % h)

RBG['starfield'] = ('radial-gradient(ellipse at 50% 120%,#1b2a6b,#07091a 60%)', [
    XS(SH(.95, 2, 115), 220, 7, 0), XS(SH(.7, 2, 110, '200,220,255'), 180, 11, 5), PU(GLOW('255,120,220', .35), 140, 280, 7, 0, '25% 40%'), PU(GLOW('90,150,255', .35), 120, 260, 9, 3, '75% 60%'),
    M(T(140, 140, 6, 7, star), 140, 140, -140, 140, 14), M(T(220, 220, 8, 8, star), 220, 220, -220, 220, 22), M(T(320, 320, 10, 9, star), 320, 320, -320, 320, 34),
    SW(T(160, 160, 4, 90, spark, 12), 160, 160, 40, 20, 6, 0), M(T(260, 160, 3, 91, dot('#ffd9a0', 1, 2.2)), 260, 160, 260, -160, 48)], 0, True)
RBG['bubblesbg'] = ('linear-gradient(#0a4a7a,#06233f)', [
    XS(SH(.22, 14, 100, '180,240,255'), 260, 9, 0), XS(SH(.16, 10, 112, '180,240,255'), 200, 13, 4), SW(band(200, 60, 'rgba(160,230,255,.22)', 10, 0, 4), 200, 60, 80, 0, 7, 0), SW(band(280, 70, 'rgba(120,200,255,.16)', 12, 2, 5), 280, 70, -110, 0, 11, 2),
    M(T(110, 150, 4, 10, bubble, 14), 110, 150, 0, -150, 10), M(T(160, 220, 5, 11, bubble, 14), 160, 220, 0, -220, 15), M(T(90, 120, 3, 12, bubble, 12), 90, 120, 0, -120, 6),
    M(T(300, 200, 3, 92, sfish, 20), 300, 200, -300, 0, 26), M(T(120, 90, 6, 93, dot('#bfeaff', .6, 1.4)), 120, 90, 120, -90, 12)], 0, True)
RBG['confettibg'] = ('linear-gradient(#fff8ee,#ffe9d2)', [
    XS(SH(.5, 9, 100, '255,255,255'), 200, 6, 0), PU(GLOW('255,200,90', .35), 120, 240, 5, 0, '20% 30%'), PU(GLOW('120,170,255', .3), 110, 230, 7, 2, '80% 70%'),
    M(T(110, 140, 5, 20, conf, 12), 110, 140, 0, 140, 8), M(T(170, 220, 7, 21, conf, 12), 170, 220, 170, 220, 12), M(T(90, 110, 4, 94, conf, 10), 90, 110, -90, 110, 5),
    SW(T(140, 140, 4, 95, spark, 12), 140, 140, 30, 20, 4, 0), M(T(200, 260, 3, 96, lambda x, y, r: '<path d="M%.0f %.0fq10 14 0 28q-10 14 0 28" stroke="rgba(255,90,95,.45)" stroke-width="4" fill="none" stroke-linecap="round"/>' % (x, y), 20), 200, 260, 60, 260, 16)], 0, False)
RBG['fireflybg'] = ('linear-gradient(#0b1d12,#16361f)', [
    PU(GLOW('255,250,190', .3), 100, 220, 6, 0, '78% 16%'), SW(band(240, 90, 'rgba(200,240,200,.08)', 18, 0, 26), 240, 90, 120, 0, 14, 0), SW(band(320, 110, 'rgba(200,240,200,.06)', 20, 2, 30), 320, 110, -160, 0, 20, 5),
    M(T(150, 190, 4, 18, fly, 18), 150, 190, 150, -190, 18), M(T(230, 280, 5, 19, fly, 18), 230, 280, -230, -280, 28), SW(T(180, 180, 4, 97, fly, 18), 180, 180, 60, -40, 5, 1), SW(T(260, 220, 4, 98, fly, 18), 260, 220, -50, 60, 8, 2),
    M(T(160, 60, 10, 99, blade, 6), 160, 60, 160, 0, 40)], 0, True)
RBG['sunsetwave'] = ('linear-gradient(120deg,#ff9966,#ff5e62,#a24bcf,#4b79cf,#2fd0b0,#ff9966)', [
    PU(GLOW('255,240,190', .5), 160, 360, 6, 0, '50% 110%'), XS(SH(.35, 12, 100), 280, 9, 0),
    M(band(160, 40, 'rgba(255,255,255,.28)', 8, 0, 3), 160, 40, 160, 0, 6), M(band(240, 50, 'rgba(255,255,255,.2)', 10, 2, 3), 240, 50, -240, 0, 10), M(band(120, 30, 'rgba(255,255,255,.18)', 6, 1, 2), 120, 30, 120, 0, 4),
    SW(T(120, 90, 4, 100, spark, 10), 120, 90, 30, 10, 3.5, 0)], 14, False)
RBG['aurorabg'] = ('linear-gradient(#08122e,#0b2a3a 70%,#0b3a3a)', [
    XS(SH(.9, 1.5, 118), 200, 6, 1), XS(SH(.6, 1.5, 108, '200,255,240'), 160, 10, 5), PU(GLOW('60,255,180', .28), 160, 330, 8, 0, '50% 105%'), PU(GLOW('140,110,255', .25), 100, 220, 10, 4, '20% 20%'),
    M(tile(600, 200, ribbon(600, 200, '#3dffb0', '#7a6bff')), 600, 200, 600, 0, 16), M(tile(900, 260, ribbon(900, 260, '#7a6bff', '#3dd6ff')), 900, 260, -900, 0, 24), M(tile(760, 180, ribbon(760, 180, '#ff7ad0', '#7a6bff')), 760, 180, 760, 0, 34),
    SW(vstreak(240, 120, '#aaffdd', 7, 101), 240, 120, 90, 0, 9, 0), SW(vstreak(340, 120, '#c9b8ff', 6, 102), 340, 120, -120, 0, 13, 3),
    SW(T(170, 150, 6, 103, star, 10), 170, 150, 12, 10, 5, 0), M(T(260, 200, 8, 104, star, 10), 260, 200, 260, 0, 90), XS(SH(.85, .6, 150), 120, 9, 3)], 0, True)
RBG['matrixbg'] = ('linear-gradient(#03120a,#03120a)', [
    YS('linear-gradient(0deg,transparent,rgba(125,255,168,.22) 50%,transparent)', 140, 5, 0), YS('linear-gradient(0deg,transparent,rgba(125,255,168,.12) 50%,transparent)', 90, 8, 3), PU(GLOW('60,255,130', .18), 140, 300, 5, 0, '50% 50%'),
    M(tile(126, 240, mat(126, 240, 16)), 126, 240, 0, 240, 6), M(tile(180, 340, mat(180, 340, 17)), 180, 340, 0, 340, 9), M(T(220, 300, 18, 105, glyph, 6), 220, 300, 0, 300, 14),
    M(T(120, 160, 14, 106, glyph, 6), 120, 160, 0, 160, 4), M(tile(300, 420, mat(300, 420, 18)), 300, 420, 0, 420, 16),
    M(HLINES('125,255,168', .07, 4), 100, 4, 0, 4, 1.2), SW(T(200, 120, 3, 107, lambda x, y, r: '<rect x="%.0f" y="%.0f" width="%d" height="3" fill="rgba(180,255,200,.5)"/>' % (x, y, r.choice([40, 70, 110])), 6), 200, 120, 60, 0, 3, 0)], 0, True)
RBG['neongrid'] = ('radial-gradient(circle at 50% 12%,rgba(255,200,80,.55),transparent 30%),linear-gradient(#1a0536,#4a0f6e)', [
    XS(SH(.5, 3, 100, '60,240,255'), 160, 4, 0), XS(SH(.45, 3, 108, '255,60,200'), 200, 6, 2), PU(GLOW('255,180,80', .35), 120, 280, 4, 0, '50% 12%'), PU(GLOW('255,60,200', .25), 140, 320, 5, 1, '50% 100%'),
    M(retro(48, 48), 48, 48, 0, 48, 2.4), M(vgrid(48, 48), 48, 48, 48, 0, 8), M(tile(48, 48, GRID), 48, 48, 0, 48, 2.4),
    M(T(200, 120, 3, 108, lambda x, y, r: '<path d="M%.0f %.0fl-10 30" stroke="rgba(60,240,255,.6)" stroke-width="2" stroke-linecap="round"/>' % (x, y), 10), 200, 120, -40, 120, 1.6), SW(T(150, 130, 7, 109, star, 8), 150, 130, 10, 8, 3, 0),
    YS('linear-gradient(0deg,transparent,rgba(255,60,200,.28) 50%,transparent)', 80, 3.2, 1), M(T(180, 180, 4, 110, spark, 12), 180, 180, 180, -180, 10)], 0, True)
RBG['embersbg'] = ('radial-gradient(ellipse at 50% 130%,rgba(255,110,30,.6),transparent 60%),linear-gradient(#12060a,#3b0a08)', [
    XS(SH(.35, 3, 80, '255,170,80'), 180, 5, 0), PU(GLOW('255,120,40', .4), 140, 320, 2.6, 0, '50% 115%'), PU(GLOW('255,200,90', .3), 90, 220, 3.4, 1, '20% 110%'), PU(GLOW('255,90,30', .3), 90, 240, 4.1, 2, '85% 110%'),
    M(T(100, 160, 5, 13, ember), 100, 160, 30, -160, 7), M(T(160, 240, 7, 14, ember), 160, 240, -40, -240, 10), M(T(70, 100, 3, 15, ember), 70, 100, 0, -100, 4),
    SW(T(130, 160, 5, 111, ember, 10), 130, 160, 40, -30, 3, 0), M(T(240, 360, 3, 112, smoke, 30), 240, 360, 20, -360, 22), M(band(90, 120, 'rgba(255,200,120,.14)', 10, 0, 6), 90, 120, 0, -120, 5), M(T(200, 240, 4, 113, spark, 12), 200, 240, -30, -240, 9),
    YS('linear-gradient(0deg,rgba(255,130,40,.28),transparent 70%)', 220, 4, 0)], 0, True)

def rbg_css():
    o = []; props = []
    for id, (base, layers, bdur, white) in RBG.items():
        imgs, sizes, poss, anims, kfs = [], [], [], [], []
        for i, (img, w, h, kind, dur, dx, dy, delay) in enumerate(layers):
            v = 'q%s%d' % (id, i); imgs.append(img)
            if kind == 'sweep':
                sizes.append('%dpx 100%%' % w); poss.append('var(--%s) 0' % v); props.append((v, '<percentage>', '130%'))
                kfs.append('@keyframes %s{0%%{--%s:130%%}55%%,100%%{--%s:-30%%}}' % (v, v, v)); anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
            elif kind == 'ysweep':
                sizes.append('100%% %dpx' % h); poss.append('0 var(--%s)' % v); props.append((v, '<percentage>', '130%'))
                kfs.append('@keyframes %s{from{--%s:-30%%}to{--%s:130%%}}' % (v, v, v)); anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
            elif kind == 'pulse':
                sizes.append('var(--%s) var(--%s)' % (v, v)); poss.append(dy); props.append((v, '<length>', '%dpx' % w))
                kfs.append('@keyframes %s{0%%,100%%{--%s:%dpx}50%%{--%s:%dpx}}' % (v, v, w, v, dx)); anims.append('%s %ss ease-in-out %ss infinite' % (v, dur, delay))
            else:
                sizes.append('%dpx %dpx' % (w, h)); poss.append('calc(var(--%s)*%dpx) calc(var(--%s)*%dpx)' % (v, dx, v, dy)); props.append((v, '<number>', '0'))
                if kind == 'm': kfs.append('@keyframes %s{from{--%s:0}to{--%s:1}}' % (v, v, v)); anims.append('%s %ss linear %ss infinite' % (v, dur, delay))
                else: kfs.append('@keyframes %s{0%%,100%%{--%s:0}50%%{--%s:1}}' % (v, v, v)); anims.append('%s %ss ease-in-out %ss infinite' % (v, dur, delay))
        nb = nlayers(base)
        if bdur:
            vb = 'qb' + id; props.append((vb, '<percentage>', '0%')); kfs.append('@keyframes %s{from{--%s:0%%}to{--%s:100%%}}' % (vb, vb, vb))
            anims.append('%s %ss ease-in-out infinite alternate' % (vb, bdur)); imgs.append(base); sizes.append('300% 300%'); poss.append('var(--%s) 50%%' % vb)
        else:
            imgs.append(base); sizes += ['100% 100%'] * nb; poss += ['0 0'] * nb
        sel = '.bgp[data-hcbg=%s],#hc .hc-msgs[data-hcbg=%s]' % (id, id)
        o.append('%s{background-image:%s!important;background-size:%s!important;background-position:%s!important;background-repeat:%s!important;animation:%s!important}' % (sel, ','.join(imgs), ','.join(sizes), ','.join(poss), ','.join(['no-repeat' if l[3] in ('sweep', 'ysweep', 'pulse') else 'repeat' for l in layers] + ['no-repeat'] * nb), ','.join(anims)))
        o += kfs
        if white: o.append('#hc .hc-msgs[data-hcbg=%s] .hc-empty{color:#fff}' % id)
    pr = ['@property --%s{syntax:"%s";inherits:false;initial-value:%s}' % p for p in props]
    return '\n'.join(pr + o + ['@media (prefers-reduced-motion:reduce){.bgp[data-hcbg],#hc .hc-msgs[data-hcbg]{animation:none!important}}'])

out.append(rich_css())
out.append(rbg_css())
open(os.path.join(os.path.dirname(__file__), '..', 'static', 'hub-anim.css'), 'w').write('\n'.join(out) + '\n')
print([b[0] for b in BG])
