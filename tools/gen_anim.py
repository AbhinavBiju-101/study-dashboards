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

def px(v): return '%dpx' % v if v else '0'
out = ['/* GENERATED by tools/gen_anim.py: animated chat backgrounds + chat-colour animations */']
for id, base, layers, dur, alt, white in BG:
    sel = '.bgp[data-hcbg=%s],#hc .hc-msgs[data-hcbg=%s]' % (id, id)
    if layers:
        imgs = ','.join(l[0] + ' 0 0/%dpx %dpx' % (l[1], l[2]) for l in layers) + ',' + base
        frm = ','.join('0 0' for _ in layers); to = ','.join('%s %s' % (px(l[3]), px(l[4])) for l in layers)
        out.append('%s{background:%s;animation:ab-%s %ss linear infinite}' % (sel, imgs, id, dur))
        out.append('@keyframes ab-%s{from{background-position:%s}to{background-position:%s}}' % (id, frm, to))
    else:
        out.append('%s{background:%s;background-size:500%% 500%%;animation:ab-%s %ss ease-in-out infinite alternate}' % (sel, base, id, dur))
        out.append('@keyframes ab-%s{from{background-position:0%% 30%%}to{background-position:100%% 70%%}}' % id)
    if white: out.append('#hc .hc-msgs[data-hcbg=%s] .hc-empty{color:#fff}' % id)
out.append('@media (prefers-reduced-motion:reduce){.bgp[data-hcbg],#hc .hc-msgs[data-hcbg]{animation:none!important}}')
# chat colours: flow (moving gradient) and shine (moving highlight over a base)
out.append('''
#hc[data-thanim=flow] .hc-m.mine,.rw-bub[data-an=flow],.cth .rw-bub[data-an=flow],#hc[data-thanim=flow][data-thui] .hc-head,#hc[data-thanim=flow][data-thui] .hc-send,#hc[data-thanim=flow][data-thui] .hc-fab,#hc[data-thanim=flow][data-thui] .hc-n{background-size:300% 300%!important;animation:th-flow 7s ease-in-out infinite alternate}
#hc[data-thanim=shine] .hc-m.mine,.rw-bub[data-an=shine],#hc[data-thanim=shine][data-thui] .hc-head,#hc[data-thanim=shine][data-thui] .hc-send,#hc[data-thanim=shine][data-thui] .hc-fab{background-size:260% 100%,100% 100%!important;background-repeat:no-repeat!important;animation:th-shine 3.6s linear infinite}
@keyframes th-flow{from{background-position:0% 50%}to{background-position:100% 50%}}
@keyframes th-shine{from{background-position:120% 0,0 0}to{background-position:-40% 0,0 0}}
@media (prefers-reduced-motion:reduce){[data-thanim] .hc-m.mine,.rw-bub[data-an]{animation:none!important}}''')
open(os.path.join(os.path.dirname(__file__), '..', 'static', 'hub-anim.css'), 'w').write('\n'.join(out) + '\n')
print([b[0] for b in BG])
