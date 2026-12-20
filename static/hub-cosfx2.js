/* Epic and legendary cosmetic animation recipes (loaded after hub-cosfx.js).
 * Each recipe: function (main, dark, uid) -> { back, front, replace, mot:[kind@ox,oy@seconds,...] }
 *   back/front : SVG drawn behind / in front of the item (item-local coordinates, same as the drawing)
 *   replace    : true = the recipe draws the item itself (used when its parts must move on their own)
 *   mot        : motion presets applied to the whole item, outermost first
 * Epics get 1-2 layered effects, legendaries get 3-5 on different clocks (ambient loop, slow cycle, rare event).
 * Everything is CSS keyframes or SMIL motion paths; SMIL is skipped when the visitor prefers reduced motion. */
(function (w) {
  'use strict';
  var Cos = w.HubCos; if (!Cos) return;
  var RM = false; try { RM = w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  /* ---------- primitives ---------- */
  function T(x, y, s, inner) { return '<g transform="translate(' + x + ' ' + y + ')' + (s && s !== 1 ? ' scale(' + s + ')' : '') + '">' + inner + '</g>'; }
  function st(d, dur) { return ' style="' + (d != null ? 'animation-delay:' + d + 's;' : '') + (dur ? 'animation-duration:' + dur + 's' : '') + '"'; }
  function tw(x, y, s, c, d, dur) { return T(x, y, s, '<path class="cz-tw" d="M0 -7 2 -2 7 0 2 2 0 7-2 2-7 0-2-2Z" fill="' + c + '"' + st(d || 0, dur) + '/>'); }
  function glint(x1, y1, x2, y2, c, d, dur) { return T(x1, y1, 1, '<path class="cz-gl" d="M0 -6 1.6 -1.6 6 0 1.6 1.6 0 6-1.6 1.6-6 0-1.6-1.6Z" fill="' + c + '" style="--dx:' + (x2 - x1) + 'px;--dy:' + (y2 - y1) + 'px;animation-delay:' + (d || 0) + 's;animation-duration:' + (dur || 3) + 's"/>'); }
  function glow(x, y, r, c, op, dur, d) { return T(x, y, 1, '<circle class="cz-glow" r="' + r + '" fill="' + c + '" fill-opacity="' + (op || .3) + '"' + st(d || 0, dur) + '/>'); }
  function fl(x, y, s, c1, c2, d, rot) { return T(x, y, s, '<g transform="rotate(' + (rot || 0) + ')"><g class="cz-fl"' + st(d || 0) + '><path d="M-8 0Q-15 -14 -5 -30Q-3 -17 3 -23Q11 -10 8 0Z" fill="' + c1 + '"/><path d="M-4 0Q-7 -9 -1 -17Q4 -9 4 0Z" fill="' + c2 + '"/></g></g>'); }
  function emb(x, y, spread, c, n, dur, rise) {
    var o = ''; dur = dur || 2.4;
    for (var i = 0; i < n; i++) { var dx = (n < 2 ? 0 : (i / (n - 1) - .5) * 2 * spread) + ((i * 7) % 5 - 2); o += '<circle class="cz-rise" cx="' + (x + dx).toFixed(1) + '" cy="' + y + '" r="' + (1.4 + (i % 3) * .55) + '" fill="' + c + '" style="--ry:' + (rise || -40) + 'px;animation-duration:' + dur + 's;animation-delay:' + (-i * dur / n).toFixed(2) + 's"/>'; }
    return o;
  }
  function fall(x, y, spread, c, n, dur, shape, drop) {
    var o = ''; dur = dur || 3.6;
    for (var i = 0; i < n; i++) {
      var dx = (n < 2 ? 0 : (i / (n - 1) - .5) * 2 * spread);
      o += '<g transform="translate(' + (x + dx).toFixed(1) + ' ' + y + ')"><g class="cz-fall" style="--fy:' + (drop || 60) + 'px;--fx:' + (i % 2 ? 12 : -12) + 'px;animation-duration:' + dur + 's;animation-delay:' + (-i * dur / n).toFixed(2) + 's">' +
        (shape === 'star' ? '<path d="M0 -4 1 -1 4 0 1 1 0 4-1 1-4 0-1-1Z" fill="' + c + '"/>' : shape === 'plus' ? '<path d="M-1.5 -4.5h3v3h3v3h-3v3h-3v-3h-3v-3h3z" fill="' + c + '"/>' : shape === 'drop' ? '<path d="M0 -5Q4 1 0 4Q-4 1 0 -5Z" fill="' + c + '"/>' : '<ellipse rx="4.5" ry="1.9" fill="' + c + '" transform="rotate(' + (i * 40 - 60) + ')"/>') + '</g></g>';
    }
    return o;
  }
  function rings(cx, cy, rx, ry, c, n, dur, sw, d0) {
    var o = ''; for (var i = 0; i < n; i++) o += '<ellipse class="cz-rg" cx="' + cx + '" cy="' + cy + '" rx="' + rx + '" ry="' + ry + '" fill="none" stroke="' + c + '" stroke-width="' + (sw || 2) + '" style="animation-duration:' + dur + 's;animation-delay:' + (-(i * dur / n) + (d0 || 0)).toFixed(2) + 's"/>';
    return o;
  }
  function bolt(x, y, rot, len, c, d, dur, sw) {
    var k = len / 5, pts = [[0, 0], [k * .55, -k], [-k * .45, -k * 1.9], [k * .6, -k * 3], [-k * .3, -k * 4], [0, -len]];
    return '<g transform="translate(' + x + ' ' + y + ') rotate(' + rot + ')"><polyline class="cz-bz" points="' + pts.map(function (p) { return p[0].toFixed(1) + ',' + p[1].toFixed(1); }).join(' ') + '" fill="none" stroke="' + c + '" stroke-width="' + (sw || 2.4) + '" stroke-linejoin="round" stroke-linecap="round" style="animation-delay:' + (d || 0) + 's;animation-duration:' + (dur || 2.4) + 's"/></g>';
  }
  function ev(inner, dur, k, d) { return '<g class="cz-ev' + (k || 1) + '" style="animation-duration:' + dur + 's;animation-delay:' + (d || 0) + 's">' + inner + '</g>'; }
  function smoke(x, y, c, n, dur, op) { var o = ''; for (var i = 0; i < n; i++) o += '<circle class="cz-sm" cx="' + (x + (i % 3 - 1) * 4) + '" cy="' + y + '" r="5" fill="' + c + '" style="--so:' + (op || .45) + ';animation-duration:' + dur + 's;animation-delay:' + (-i * dur / n).toFixed(2) + 's"/>'; return o; }
  function orbit(cx, cy, rx, ry, dur, n, fn, tilt) {
    var o = ''; for (var i = 0; i < n; i++) {
      var shape = fn(i);
      if (RM) { var a = i / n * 6.283; o += T(cx + Math.cos(a) * rx, cy + Math.sin(a) * ry, 1, shape); continue; }
      o += '<g><animateMotion dur="' + dur + 's" repeatCount="indefinite" begin="' + (-(i * dur / n)).toFixed(2) + 's" path="M' + (cx - rx) + ' ' + cy + 'a' + rx + ' ' + ry + ' 0 1 1 ' + (2 * rx) + ' 0a' + rx + ' ' + ry + ' 0 1 1 ' + (-2 * rx) + ' 0"/>' + shape + '</g>';
    }
    return tilt ? '<g transform="rotate(' + tilt + ' ' + cx + ' ' + cy + ')">' + o + '</g>' : o;
  }
  function onpath(path, dur, shape, d) { if (RM) return ''; return '<g><animateMotion dur="' + dur + 's" repeatCount="indefinite" begin="' + (d || 0) + 's" path="' + path + '"/>' + shape + '</g>'; }
  function dot(r, c, op) { return '<circle r="' + r + '" fill="' + c + '" opacity="' + (op == null ? 1 : op) + '"/>'; }
  function star(r, c) { return '<path d="M0 ' + -r + ' ' + r * .28 + ' ' + -r * .28 + ' ' + r + ' 0 ' + r * .28 + ' ' + r * .28 + ' 0 ' + r + ' ' + -r * .28 + ' ' + r * .28 + ' ' + -r + ' 0 ' + -r * .28 + ' ' + -r * .28 + 'Z" fill="' + c + '"/>'; }
  function rays(n, r1, r2, c, op) { var o = ''; for (var i = 0; i < n; i++) { var a = i / n * 6.283, cs = Math.cos(a), sn = Math.sin(a); o += '<path d="M' + (cs * r1).toFixed(1) + ' ' + (sn * r1).toFixed(1) + 'L' + (cs * r2).toFixed(1) + ' ' + (sn * r2).toFixed(1) + '" stroke="' + c + '" stroke-width="2.6" stroke-linecap="round" opacity="' + (op || .6) + '"/>'; } return o; }
  function spinr(x, y, dur, inner, rev) { return T(x, y, 1, '<g class="cz-spin" style="animation-duration:' + dur + 's' + (rev ? ';animation-direction:reverse' : '') + '">' + inner + '</g>'); }
  function scan(x1, x2, y0, y1, c, dur, sw, d) { return '<g><line class="cz-scan" x1="' + x1 + '" x2="' + x2 + '" y1="' + y0 + '" y2="' + y0 + '" stroke="' + c + '" stroke-width="' + (sw || 2) + '" stroke-linecap="round" style="--sy:' + (y1 - y0) + 'px;animation-duration:' + dur + 's;animation-delay:' + (d || 0) + 's"/></g>'; }

  /* ---------- CSS ---------- */
  var CSS = [
    '.hchar .cz-tw,.hchar .cz-gl,.hchar .cz-glow,.hchar .cz-fl,.hchar .cz-rg,.hchar .cz-rise,.hchar .cz-fall,.hchar .cz-sm,.hchar .cz-spin,.hchar .cz-scan,.hchar .cz-bz,.hchar [class^=cz-ev]{transform-box:fill-box;transform-origin:center}',
    '.hchar .cz-fl{transform-origin:50% 100%}',
    '.hchar.ca .cz-tw{animation:cz-tw 2.4s ease-in-out infinite}',
    '.hchar.ca .cz-gl{animation:cz-gl 3s ease-in-out infinite}',
    '.hchar.ca .cz-glow{animation:cz-glow 2.6s ease-in-out infinite}',
    '.hchar.ca .cz-fl{animation:cz-fl .55s ease-in-out infinite alternate}',
    '.hchar.ca .cz-rg{animation:cz-rg 2.4s ease-out infinite}',
    '.hchar.ca .cz-rise{animation:cz-rise 2.4s ease-out infinite}',
    '.hchar.ca .cz-fall{animation:cz-fall 3.6s linear infinite}',
    '.hchar.ca .cz-sm{animation:cz-sm 3s ease-out infinite}',
    '.hchar.ca .cz-spin{animation:cz-spin 12s linear infinite}',
    '.hchar.ca .cz-scan{animation:cz-scan 3s ease-in-out infinite}',
    '.hchar.ca .cz-bz{animation:cz-bz 2.4s steps(1) infinite}',
    '.hchar.ca .cz-ev1{animation:cz-ev1 8s linear infinite}.hchar.ca .cz-ev2{animation:cz-ev2 10s linear infinite}.hchar.ca .cz-ev3{animation:cz-ev3 9s linear infinite}',
    '.hchar:not(.ca) [class^=cz-ev]{opacity:0}',
    /* attack / win / lose */
    '.hchar.ca[data-pose=attack] .cz-glow{animation-duration:.45s}.hchar.ca[data-pose=attack] .cz-fl{animation-duration:.16s}.hchar.ca[data-pose=attack] .cz-bz{animation-duration:.5s}.hchar.ca[data-pose=attack] .cz-rg{animation-duration:.9s}.hchar.ca[data-pose=attack] .cz-rise{animation-duration:1s}.hchar.ca[data-pose=attack] .cz-spin{animation-duration:2.5s}',
    '.hchar.ca[data-pose=win] .cz-tw,.hchar.ca[data-pose=win] .cz-gl{animation-duration:.9s}.hchar.ca[data-pose=win] .cz-rg{animation-duration:1.2s}',
    /* item-level motions */
    '.hchar.ca .cm-flapbig{transform-origin:0 112px;animation:cm-flapbig 9s ease-in-out infinite}',
    '.hchar.ca .cm-undul{transform-origin:0 110px;animation:cm-undul 5.5s ease-in-out infinite}',
    '.hchar.ca .cm-breath{animation:cm-breath 4.4s ease-in-out infinite}',
    '.hchar.ca .cm-hue{animation:cm-hue 7s ease-in-out infinite}',
    '.hchar.ca .cm-holo{animation:cm-holo 7s steps(1) infinite}',
    '.hchar.ca .cm-nod{transform-origin:0 -26px;animation:cm-nod 6s ease-in-out infinite}',
    '.hchar.ca .cm-swing{transform-origin:0 110px;animation:cm-swing 3.2s ease-in-out infinite}',
    '.hchar.ca .cm-swingr{transform-origin:0 110px;animation:cm-swing 3.2s ease-in-out -1.6s infinite reverse}',
    '.hchar.ca .cm-halo{animation:cm-halo 5s ease-in-out infinite}',
    '.hchar.ca[data-pose=attack] .cm-flapbig{animation-duration:2.2s}',
    '@keyframes cz-tw{0%,100%{transform:scale(.15) rotate(0);opacity:0}50%{transform:scale(1) rotate(45deg);opacity:1}}',
    '@keyframes cz-gl{0%{transform:translate(0,0) scale(0);opacity:0}14%{transform:translate(calc(var(--dx)*.14),calc(var(--dy)*.14)) scale(1);opacity:1}56%{transform:translate(var(--dx),var(--dy)) scale(.55);opacity:0}100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(0)}}',
    '@keyframes cz-glow{0%,100%{transform:scale(.82);opacity:.65}50%{transform:scale(1.16);opacity:1}}',
    '@keyframes cz-fl{0%{transform:scale(1,1) skewX(-3deg)}50%{transform:scale(.9,1.14) skewX(3deg)}100%{transform:scale(1.06,.94) skewX(-1deg)}}',
    '@keyframes cz-rg{0%{transform:scale(.15);opacity:0}12%{opacity:.9}100%{transform:scale(1.35);opacity:0}}',
    '@keyframes cz-rise{0%{transform:translateY(0) scale(1);opacity:0}15%{opacity:1}100%{transform:translateY(var(--ry,-40px)) scale(.3);opacity:0}}',
    '@keyframes cz-fall{0%{transform:translate(0,0) rotate(0);opacity:0}12%{opacity:1}88%{opacity:.8}100%{transform:translate(var(--fx,10px),var(--fy,60px)) rotate(160deg);opacity:0}}',
    '@keyframes cz-sm{0%{transform:translateY(0) scale(.5);opacity:0}20%{opacity:var(--so,.45)}100%{transform:translateY(-34px) scale(2.1);opacity:0}}',
    '@keyframes cz-spin{to{transform:rotate(360deg)}}',
    '@keyframes cz-scan{0%{transform:translateY(0);opacity:0}8%{opacity:.95}50%{transform:translateY(var(--sy));opacity:.95}58%{opacity:0}100%{transform:translateY(0);opacity:0}}',
    '@keyframes cz-bz{0%,60%,100%{opacity:0}62%{opacity:1}66%{opacity:.2}70%{opacity:1}78%{opacity:0}}',
    '@keyframes cz-ev1{0%,60%{opacity:0}64%{opacity:1}72%{opacity:.9}80%,100%{opacity:0}}',
    '@keyframes cz-ev2{0%,78%{opacity:0}82%{opacity:1}90%{opacity:.8}96%,100%{opacity:0}}',
    '@keyframes cz-ev3{0%,26%{opacity:0}30%{opacity:1}40%{opacity:.9}50%,100%{opacity:0}}',
    '@keyframes cm-flapbig{0%,100%{transform:scaleX(1)}6%{transform:scaleX(.8)}12%{transform:scaleX(1)}18%{transform:scaleX(.8)}24%{transform:scaleX(1.02)}58%{transform:scaleX(1)}66%{transform:scaleX(.52) skewY(2deg)}78%{transform:scaleX(1.1)}88%{transform:scaleX(1)}}',
    '@keyframes cm-undul{0%,100%{transform:rotate(-2.5deg) skewY(-1deg)}33%{transform:rotate(2deg) skewY(1.4deg)}66%{transform:rotate(-.5deg) skewY(-1.6deg)}}',
    '@keyframes cm-breath{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.4px)}}',
    '@keyframes cm-hue{0%,100%{filter:hue-rotate(0deg)}50%{filter:hue-rotate(55deg)}}',
    '@keyframes cm-holo{0%,92%,100%{transform:none;opacity:1}93%{transform:translateX(3px);opacity:.55}95%{transform:translateX(-4px) skewX(6deg);opacity:.8}97%{transform:translateX(2px);opacity:.4}}',
    '@keyframes cm-nod{0%,100%{transform:rotate(0)}30%{transform:rotate(-5deg)}34%{transform:rotate(-5deg)}60%{transform:rotate(5deg)}64%{transform:rotate(5deg)}80%{transform:rotate(0)}}',
    '@keyframes cm-swing{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(7deg)}}',
    '@keyframes cm-halo{0%,100%{filter:brightness(1) drop-shadow(0 0 0 rgba(255,230,140,0))}50%{filter:brightness(1.25) drop-shadow(0 0 5px rgba(255,230,140,.8))}}',
    '@media (prefers-reduced-motion:reduce){.hchar.ca [class*=cz-],.hchar.ca [class*=cm-]{animation:none!important}}'
  ].join('');
  try { var sty = document.createElement('style'); sty.id = 'hchar-cosfx2'; sty.textContent = CSS; document.head.appendChild(sty); } catch (e) {}

  /* ---------- recipes ---------- */
  var R = {};
  var GOLD = '#ffd54a', PALE = '#fff6bf', FIRE1 = '#ff7a2f', FIRE2 = '#ffd54a', ICE = '#9af0ff';

  /* ===== EPIC ===== */
  R.warrior_laurel = function () { return { mot: ['breath'], front: glint(-30, -12, 30, -12, '#fff6bf', 0, 4) + tw(-26, -22, .7, GOLD, 1) + tw(27, -22, .7, GOLD, 2.2) }; };
  R.warrior_axes = function () { return { mot: ['swing@0,110@5.5'], front: glint(-34, 92, -20, 80, '#fff', 0, 4) + glint(34, 92, 20, 80, '#fff', 2, 4) }; };
  R.warrior_hammer = function () { return { back: glow(0, -66, 30, '#ffe36a', .22, 1.6), front: rings(0, -66, 26, 18, '#ffe36a', 2, 2.4, 1.6) + bolt(-24, -66, -55, 24, '#ffe36a', 0, 1.9) + bolt(24, -66, 55, 24, '#ffe36a', .8, 2.3) + bolt(0, -80, 0, 18, '#fff6a8', 1.4, 2.6) + emb(0, -58, 18, '#ffe36a', 4, 1.6, -26) }; };
  R.warrior_phoenixmantle = function () { return { mot: ['tilt'], front: fl(-26, 128, .55, FIRE1, FIRE2, 0) + fl(-9, 130, .5, FIRE1, FIRE2, .2) + fl(9, 130, .5, FIRE1, FIRE2, .1) + fl(26, 128, .55, FIRE1, FIRE2, .3) + emb(0, 126, 28, '#ffb347', 5, 2.2, -34) + glint(-30, 104, 30, 118, '#fff0b0', 1, 4.5) }; };
  R.warrior_thunder = function () { return {
    front: '<ellipse class="cz-glow" cx="6" cy="-200" rx="62" ry="34" fill="#fff" fill-opacity=".18" style="animation-duration:3.4s"/>' + fall(-34, -172, 42, '#9ec8ff', 6, 1.1, 'drop', 52) + fall(-10, -168, 40, '#9ec8ff', 5, 1.3, 'drop', 52) + bolt(10, -168, 8, 56, '#fff6a8', 0, 3.2, 3) + bolt(-26, -170, -10, 40, '#ffe36a', 1.4, 4.1, 2.2) + ev('<ellipse cx="6" cy="-200" rx="66" ry="36" fill="#fff" opacity=".45"/>', 3.2, 1) }; };
  R.warrior_battleaxe = function () { return { back: glow(0, -52, 28, '#cfe4ff', .14, 3), front: glint(-30, -64, -30, -34, '#fff', 0, 3.2) + glint(30, -64, 30, -34, '#fff', 1.6, 3.2) + tw(0, -74, .7, '#fff', .8, 3) }; };
  R.archer_falcon = function () { return { mot: ['nod@0,-27@7'], front: tw(-12, -44, .5, '#ffe9a0', 0, 2.8) + fall(0, -30, 22, '#c9a36a', 3, 4.2, 'leaf', 30) }; };
  R.archer_wings = function () { return { mot: ['flapbig'], front: fall(-80, 140, 8, '#e8dcc0', 2, 4.4, 'leaf', 70) + fall(80, 140, 8, '#e8dcc0', 2, 4.4, 'leaf', 70) + glint(-70, 100, -30, 130, '#fff', 1, 4.8) + glint(70, 100, 30, 130, '#fff', 3, 4.8) }; };
  R.archer_crystalbow = function () { return { back: glow(14, 0, 36, '#9af0ff', .18, 3), front: onpath('M0 -48Q34 0 0 48', 3.4, T(0, 0, 1, star(6, '#fff'))) + tw(0, -50, .8, '#d8f6ff', 0, 2.4) + tw(0, 50, .8, '#d8f6ff', 1.2, 2.4) + glint(6, -40, 26, 0, '#fff', .6, 3.4) }; };
  R.archer_eaglepauldron = function () { return { mot: ['tilt@-34,102@4.4'], front: glint(-44, 108, -26, 138, '#fff', 0, 3.8) + fall(-36, 140, 6, '#d8b878', 1, 4.8, 'leaf', 44) }; };
  R.archer_glade = function () {
    var ff = orbit(0, -70, 62, 52, 14, 4, function (i) { return glow(0, 0, 5, '#e8ff8a', .5, 1.8 + i * .4, i * .5) + dot(1.8, '#f7ffc4'); }) + orbit(0, -40, 40, 36, 9, 3, function (i) { return glow(0, 0, 4, '#c8ff8a', .5, 1.4 + i * .3, i * .3) + dot(1.5, '#f0ffc0'); });
    return { front: ff + emb(0, 0, 54, '#e8ff8a', 6, 4, -60) }; };
  R.archer_thornbow = function () { return { back: glow(18, 0, 38, '#7bd07a', .14, 3.4), front: fall(26, -40, 12, '#7bd07a', 3, 3.8, 'leaf', 50) + tw(30, -44, .7, '#c8ff8a', .3, 3.2) + tw(30, 44, .7, '#c8ff8a', 1.6, 3.2) }; };
  R.wizard_owl = function () { return { mot: ['nod@0,-27@6.5'], front: tw(-5, -46, .45, '#fff3a0', 0, 3.4) + tw(5, -46, .45, '#fff3a0', .15, 3.4) + fall(0, -30, 10, '#bfa27a', 2, 4.4, 'leaf', 36) }; };
  R.wizard_arcanewings = function () { return { mot: ['flapbig', 'hue'], front: emb(-70, 130, 16, '#d8b0ff', 4, 3.4, -50) + emb(70, 130, 16, '#d8b0ff', 4, 3.4, -50) + tw(-60, 110, .8, '#fff', 0, 2.6) + tw(60, 110, .8, '#fff', 1.3, 2.6) }; };
  R.wizard_moonstaff = function () { return { back: glow(-3, -70, 26, '#bfe6ff', .22, 3.6), front: orbit(-3, -70, 30, 11, 6, 2, function (i) { return star(4, i ? '#fff' : '#bfe6ff'); }) + tw(-3, -92, .8, '#fff', .8, 3) }; };
  R.wizard_healsash = function () { return { mot: ['tilt@0,114@4.2'], front: fall(0, 150, 14, '#7ef0a0', 3, 3.2, 'plus', -44) + glint(-20, 120, 22, 150, '#e9ffe9', 1, 4.6) }; };
  R.wizard_starfall = function () { return { front: fall(0, -190, 64, '#ffe9a0', 7, 3.4, 'star', 80) + ev('<g transform="translate(-60 -150) rotate(35)"><rect width="46" height="2.4" rx="1.2" fill="#fff6c8"/></g>', 8, 1) + ev('<g transform="translate(20 -190) rotate(35)"><rect width="40" height="2.2" rx="1.1" fill="#fff6c8"/></g>', 8, 2, 3) }; };
  R.wizard_dragonstaff = function () { return { back: glow(0, -72, 26, '#ff7a2f', .3, 1.4), front: fl(0, -62, 1.1, FIRE1, FIRE2, 0) + fl(-9, -66, .7, FIRE1, FIRE2, .25, -20) + fl(9, -66, .7, FIRE1, FIRE2, .4, 20) + smoke(0, -92, '#5a4a6a', 3, 3, .4) + emb(0, -86, 12, '#ffb347', 4, 1.8, -30) + ev(rings(0, -72, 30, 30, '#ffb347', 1, 2, 2.4), 8, 3) }; };
  R.engineer_antenna = function () { return { front: rings(0, -68, 16, 8, '#9af0ff', 3, 2.4, 1.6) + glow(0, -70, 6, '#ff4a6a', .6, 1.2) + tw(-16, -58, .5, ICE, 0, 1.6) }; };
  R.engineer_drone = function () { return { mot: ['hover'], front: '<ellipse class="cz-glow" cx="46" cy="90" rx="9" ry="1.6" fill="#fff" fill-opacity=".6" style="animation-duration:.18s"/><ellipse class="cz-glow" cx="62" cy="90" rx="9" ry="1.6" fill="#fff" fill-opacity=".6" style="animation-duration:.2s"/>' + glow(54, 101, 4, '#ff4a6a', .8, 1.2) + ev('<path d="M54 106L40 140H68Z" fill="#9af0ff" opacity=".25"/>', 6, 3) }; };
  R.engineer_plasma = function () { return { back: glow(0, -86, 18, '#5ae3ff', .35, 1.2), front: rings(0, -86, 12, 12, '#9af0ff', 2, 1.6, 1.6) + ev(bolt(0, -86, 0, 56, '#dffaff', 0, 9, 3.2), 6, 2) + emb(0, -92, 8, '#9af0ff', 4, 1.4, -24) }; };
  R.engineer_harness = function () { return { mot: ['tilt@0,108@5'], front: glow(-9, 122, 3, '#5ae3ff', .9, 1.6) + glow(0, 122, 3, '#ffd54a', .9, 1.6, .4) + glow(9, 122, 3, '#ff4a6a', .9, 1.6, .8) + glint(-18, 112, 18, 160, '#fff', .5, 4.4) }; };
  R.engineer_orbitgears = function () { return { mot: ['spin@0,-90@18'], front: tw(-80, -92, .7, '#ffd54a', 0, 2.2) + tw(70, -130, .7, '#ffd54a', 1.1, 2.2) + emb(0, -62, 60, '#ffd54a', 4, 2.4, -22) }; };
  R.engineer_lasertorch = function () { return { back: glow(0, -98, 14, '#ff4a6a', .35, .8), front: tw(0, -100, 1, '#fff', 0, 1.8) + ev('<path d="M0 -98V-190" stroke="#ff9ab0" stroke-width="7" stroke-linecap="round" opacity=".6"/><path d="M0 -98V-190" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>', 5, 1) + emb(0, -98, 6, '#ff9ab0', 3, 1.2, -24) }; };
  R.striker_flamecrest = function () { return { mot: ['tilt@0,-22@3'], front: fl(-12, -58, .8, FIRE1, FIRE2, 0) + fl(0, -68, 1, FIRE1, FIRE2, .2) + fl(12, -58, .8, FIRE1, FIRE2, .35) + emb(0, -70, 12, '#ffb347', 4, 1.9, -34) }; };
  R.striker_shockcape = function () {
    var lines = ''; for (var i = 0; i < 4; i++) lines += '<rect class="cz-fall" x="' + (i % 2 ? 52 : -86) + '" y="' + (130 + i * 18) + '" width="30" height="2" rx="1" fill="#fff" opacity=".55" style="--fx:' + (i % 2 ? 24 : -24) + 'px;--fy:0px;animation-duration:1.6s;animation-delay:' + (-i * .4) + 's"/>';
    return { mot: ['swing@0,110@2.8'], front: lines + glint(-30, 120, 30, 200, '#fff', 1, 5) }; };
  R.striker_spikes = function () { return { front: glint(-12, -12, 12, 12, '#fff', 0, 2.8) + tw(0, -18, .7, '#fff', 1, 2.2) + ev(rings(0, 0, 24, 24, '#ffd0a0', 1, 1.4, 2.4), 7, 1) }; };
  R.striker_blackbelt = function () { return { mot: ['tilt@0,146@4'], front: glint(-24, 158, 24, 158, '#fff', 0, 3.6) }; };
  R.striker_chirings = function () { return { front: rings(0, 0, 96, 19, '#7fe3ff', 3, 2.8, 2.2) + emb(0, 0, 60, '#bff3ff', 5, 2.4, -50) }; };
  R.striker_flamefists = function () { return { back: glow(0, -14, 26, FIRE1, .3, 1.2), front: fl(0, -8, 1.3, FIRE1, FIRE2, 0) + fl(-9, -6, .8, FIRE1, FIRE2, .2, -15) + fl(9, -6, .8, FIRE1, FIRE2, .3, 15) + emb(0, -34, 10, '#ffb347', 5, 1.5, -32) + ev(rings(0, -8, 30, 30, '#ffb347', 1, 1.6, 3), 7, 1) }; };

  /* ===== LEGENDARY (several layers on different clocks) ===== */
  R.warrior_bloodmoon = function () { return { mot: ['breath'], back: glow(0, -118, 104, '#ff3a3a', .12, 5), front:
    glow(0, -118, 92, '#ff5a5a', .1, 3.2, 1) + emb(0, -30, 80, '#ff5a5a', 8, 4.5, -70) + fall(-40, -40, 70, '#b01818', 4, 5, 'drop', 70) +
    onpath('M-110 -170Q-40 -230 40 -160T120 -190', 9, T(0, 0, 1, '<path d="M-8 0Q-3 -6 0 -2Q3 -6 8 0Q3 -2 0 3Q-3 -2 -8 0Z" fill="#1a0505"/>')) + onpath('M120 -120Q40 -60 -40 -130T-120 -100', 13, T(0, 0, .8, '<path d="M-8 0Q-3 -6 0 -2Q3 -6 8 0Q3 -2 0 3Q-3 -2 -8 0Z" fill="#1a0505"/>'), 2) +
    ev('<circle cx="0" cy="-118" r="100" fill="none" stroke="#ff4040" stroke-width="3"/><circle cx="0" cy="-118" r="86" fill="#ff2a2a" opacity=".12"/>', 12, 1) + ev(rings(0, -118, 98, 98, '#ff7a7a', 1, 3, 2), 12, 2, 0) + tw(-70, -170, .8, '#ffb0b0', 0, 3) + tw(66, -80, .7, '#ffb0b0', 1.7, 3.4) }; };
  R.warrior_moonblade = function () { return { back: glow(0, -52, 34, '#bfe6ff', .22, 4) + ev('<ellipse cx="0" cy="-52" rx="20" ry="58" fill="#e8f6ff" opacity=".35"/>', 8, 1), front:
    glint(0, -10, 0, -92, '#fff', 0, 4) + glint(0, -92, 0, -10, '#cfeaff', 2, 4) + tw(0, -104, 1, '#e8f6ff', .4, 2.6) +
    orbit(0, -52, 24, 40, 7, 3, function (i) { return star(3.4 - i * .5, '#d8f0ff'); }) + emb(8, -30, 8, '#bfe6ff', 5, 3.2, -46) + fall(10, -70, 10, '#bfe6ff', 3, 3.6, 'star', 60) +
    ev(rings(0, -60, 40, 14, '#bfe6ff', 1, 1.6, 2.2) + '<path d="M-28 -90Q0 -112 28 -90" fill="none" stroke="#fff" stroke-width="2.4" opacity=".9"/>', 10, 2), mot: ['beat'] }; };
  R.warrior_dragonhelm = function () { return { mot: ['nod@0,-24@8'], front:
    smoke(-34, -66, '#6a6a7a', 3, 3.4, .45) + smoke(34, -66, '#6a6a7a', 3, 3.4, .45) + emb(-36, -84, 4, '#ffb347', 3, 2.2, -30) + emb(36, -84, 4, '#ffb347', 3, 2.2, -30) +
    glow(-11, -48, 4, '#ff7a2f', .95, 1.8) + glow(11, -48, 4, '#ff7a2f', .95, 1.8, .2) +
    ev(fl(0, -30, 1.8, FIRE1, FIRE2, 0, 0) + fl(-12, -28, 1.3, FIRE1, FIRE2, .1, -25) + fl(12, -28, 1.3, FIRE1, FIRE2, .15, 25) + emb(0, -50, 16, '#ffd54a', 6, .8, -40), 7, 1) + glint(-30, -80, 30, -40, '#fff', 1, 5) }; };
  R.warrior_dragonwings = function () { return { mot: ['flapbig'], back: glow(0, 110, 96, '#ff3a1a', .1, 4), front:
    emb(-78, 120, 12, '#ffb347', 5, 3, -46) + emb(78, 120, 12, '#ffb347', 5, 3, -46) + emb(-40, 100, 20, '#ff7a2f', 4, 3.6, -40) + emb(40, 100, 20, '#ff7a2f', 4, 3.6, -40) +
    smoke(-88, 80, '#7a3a2a', 3, 4, .35) + smoke(88, 80, '#7a3a2a', 3, 4, .35) +
    glint(-86, 74, -30, 118, '#ffe0b0', 0, 4.4) + glint(86, 74, 30, 118, '#ffe0b0', 2.2, 4.4) + ev(emb(0, 110, 70, '#ffd54a', 10, 1.2, -70), 9, 2) }; };
  R.archer_gale = function () { return { mot: ['spin@0,-90@14'], front:
    orbit(0, -90, 66, 18, 4.6, 4, function (i) { return '<ellipse rx="5" ry="2" fill="#bfeec0" opacity=".85" transform="rotate(' + (i * 50) + ')"/>'; }) + orbit(0, -130, 48, 12, 6, 3, function (i) { return '<ellipse rx="4" ry="1.7" fill="#dff7d8" opacity=".8"/>'; }) +
    rings(0, -80, 70, 16, '#cfeec8', 2, 3.2, 2.2) + ev(rings(0, -60, 90, 22, '#fff', 2, 1.6, 3), 9, 3) }; };
  R.archer_sunbow = function () { return { mot: ['beat'], back: glow(8, 0, 46, GOLD, .22, 3.4) + spinr(8, 0, 22, rays(14, 36, 54, GOLD, .5)) + spinr(8, 0, 30, rays(10, 30, 44, '#fff3b0', .35), true), front:
    tw(14, -34, .9, PALE, 0, 2.2) + tw(14, 34, .8, PALE, 1.1, 2.2) + tw(26, 0, .6, '#fff', .6, 2.6) + emb(14, 0, 8, GOLD, 6, 2.6, -50) +
    ev('<path d="M17 0H78" stroke="#fff3b0" stroke-width="5" stroke-linecap="round" opacity=".9"/><path d="M68 -6L82 0L68 6Z" fill="#fff"/>' + glow(17, 0, 12, GOLD, .7, 1) + rings(17, 0, 20, 20, '#ffe48a', 1, 1.6, 2.4), 6, 1) + ev(rings(8, 0, 60, 60, GOLD, 1, 2.4, 2.4), 12, 2) }; };
  R.archer_phoenixplume = function () { return { mot: ['hue', 'tilt@0,-28@3.4'], back: glow(0, -70, 36, FIRE1, .2, 2.4), front:
    fl(-14, -78, .8, FIRE1, FIRE2, 0, -14) + fl(0, -90, 1.1, FIRE1, FIRE2, .2) + fl(14, -78, .8, FIRE1, FIRE2, .4, 14) + emb(0, -86, 20, '#ffb347', 8, 2.6, -56) + tw(0, -98, .9, '#fff', .5, 2) +
    ev('<path d="M-30 -60Q-60 -100 -20 -104Q0 -140 20 -104Q60 -100 30 -60Q0 -80 -30 -60Z" fill="#ff7a2f" opacity=".5"/>', 10, 2) + glint(-30, -50, 30, -90, '#fff6bf', 1, 4.4) }; };
  R.archer_flamewings = function () { return { mot: ['flapbig'], back: glow(0, 110, 92, '#ff6a1a', .08, 3.6), front:
    fl(-80, 138, .9, FIRE1, FIRE2, 0, -10) + fl(-60, 144, .8, FIRE1, FIRE2, .3, -5) + fl(60, 144, .8, FIRE1, FIRE2, .15, 5) + fl(80, 138, .9, FIRE1, FIRE2, .4, 10) +
    emb(-70, 120, 22, '#ffb347', 6, 3, -52) + emb(70, 120, 22, '#ffb347', 6, 3, -52) + fall(-70, 144, 14, '#ff9a3d', 3, 4, 'leaf', 80) + fall(70, 144, 14, '#ff9a3d', 3, 4, 'leaf', 80) +
    ev(emb(0, 110, 80, '#ffd54a', 12, 1.2, -80) + rings(0, 112, 90, 40, '#ffb347', 1, 1.6, 2.6), 10, 2) }; };
  R.wizard_orbs = function () {
    var orb = function (i) { var c = ['#ffd54a', '#ff9a5a', '#fff2a0'][i]; return glow(0, 0, 13, c, .5, 1.8 + i * .3) + dot(6, '#fff2b8') + dot(3.2, '#fff'); };
    return { replace: true, back: '', front: orbit(0, -108, 80, 22, 11, 3, orb) + orbit(0, -108, 50, 14, 6.5, 2, function () { return star(3.5, '#ffe9a0'); }) + rings(0, -108, 84, 24, '#ffd54a', 1, 4, 1.4) + emb(0, -100, 70, '#ffd54a', 6, 3.4, -30) + ev(glow(0, -108, 40, '#fff2a0', .28, 1.2) + rings(0, -108, 70, 20, '#fff2a0', 2, 1.4, 2.4), 9, 1) }; };
  R.wizard_starstaff = function () { return { back: glow(0, -70, 26, '#ffe9a0', .22, 2.8) + spinr(0, -84, 14, rays(8, 14, 26, '#ffe9a0', .6)), front:
    orbit(0, -84, 24, 9, 5, 3, function (i) { return star(3 - i * .5, '#fff3c0'); }) + fall(0, -86, 24, '#ffe9a0', 6, 3.2, 'star', 90) + tw(0, -96, .9, '#fff', 0, 2) +
    ev(fall(0, -84, 40, '#fff3c0', 9, .9, 'star', 70) + rings(0, -84, 40, 40, '#ffe9a0', 2, 1.4, 2.2), 8, 1) + glint(0, 10, 0, -70, '#fff6c8', 2, 5) }; };
  R.wizard_astral = function () { return { mot: ['halo'], back: glow(0, -54, 46, '#b080ff', .16, 3.6), front:
    tw(-34, -58, .9, '#fff', 0, 2.6) + tw(-17, -66, .7, '#ffe9a0', .8, 2.6) + tw(0, -72, 1, '#fff', .4, 2.6) + tw(17, -66, .7, '#ffe9a0', 1.3, 2.6) + tw(34, -58, .9, '#fff', 1.8, 2.6) +
    orbit(0, -54, 48, 9, 7, 3, function (i) { return star(2.8, '#e8dcff'); }) + glint(-44, -48, 44, -48, '#fff', 1, 5) + ev(glow(0, -60, 44, '#ffe9a0', .25, 1) + rings(0, -54, 50, 12, '#e8dcff', 2, 1.4, 2), 11, 3) }; };
  R.wizard_constellation = function () {
    var P = [[-24, 120], [-8, 142], [14, 128], [24, 168], [0, 186], [-26, 200], [18, 206]], L = [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [4, 6]], lines = '', dots = '';
    L.forEach(function (l, i) { lines += '<line class="cz-glow" x1="' + P[l[0]][0] + '" y1="' + P[l[0]][1] + '" x2="' + P[l[1]][0] + '" y2="' + P[l[1]][1] + '" stroke="#cfe0ff" stroke-width="1.2" stroke-opacity=".6" style="animation-delay:' + (i * .5) + 's;animation-duration:5s"/>'; });
    P.forEach(function (p, i) { dots += tw(p[0], p[1], .55 + (i % 3) * .15, '#fff', i * .45, 2.4 + (i % 3) * .5); });
    return { mot: ['swing@0,108@4.6'], front: lines + dots + ev('<g transform="translate(-30 112) rotate(48)"><rect width="70" height="2.6" rx="1.3" fill="#fff"/></g>', 9, 1) + fall(0, 110, 36, '#cfe0ff', 3, 4.4, 'star', 80) }; };
  R.engineer_hologram = function () { return { mot: ['holo'], front:
    scan(-56, 56, 8, -184, '#9af0ff', 4.4, 2.6) + scan(-50, 50, 8, -184, '#dffaff', 4.4, 1.2, .15) + rings(0, -90, 56, 12, '#9af0ff', 2, 3.6, 1.4) + emb(0, 8, 46, '#9af0ff', 8, 3.6, -150) + ev('<rect x="-60" y="-186" width="120" height="196" fill="#9af0ff" opacity=".12"/>', 7, 2) + tw(-50, -120, .6, '#dffaff', 0, 2) + tw(52, -40, .6, '#dffaff', 1, 2) }; };
  R.engineer_tesla = function () { return { back: glow(0, -78, 26, '#5ae3ff', .3, 1.2), front:
    rings(0, -78, 22, 22, '#9af0ff', 2, 2.2, 1.8) + bolt(0, -78, -72, 30, '#9af0ff', 0, 1.8) + bolt(0, -78, 72, 30, '#9af0ff', .5, 2.1) + bolt(0, -88, 0, 24, '#dffaff', 1, 2.4) + bolt(0, -78, -130, 40, '#9af0ff', 1.3, 3) +
    ev(bolt(4, -78, 160, 110, '#dffaff', 0, 9, 3.4) + glow(0, -78, 36, '#fff', .6, .6), 6, 2) + emb(0, -62, 10, '#9af0ff', 4, 1.4, -30) }; };
  R.engineer_holovisor = function () { return { mot: ['holo'], front: scan(-28, 28, -22, 18, '#9af0ff', 2.6, 2.2) + glow(-12, -2, 6, '#9af0ff', .55, 1.8) + glow(12, -2, 6, '#9af0ff', .55, 1.8, .3) + glint(-28, 0, 28, 0, '#fff', 1, 3.6) +
    ev('<rect x="-30" y="-8" width="60" height="4" fill="#dffaff" opacity=".6"/>', 8, 3) + tw(30, -22, .5, ICE, 0, 2.4) }; };
  R.engineer_mecharms = function (m, d, u) {
    var g = Cos.BY.engineer_mecharms.draw(m, d), id = 'mca' + u;
    var half = function (side, cls) { return '<g clip-path="url(#' + id + side + ')"><g class="cx cm-' + cls + '">' + g + '</g></g>'; };
    return { replace: true, back: '<defs><clipPath id="' + id + 'L"><rect x="-120" y="60" width="120" height="90"/></clipPath><clipPath id="' + id + 'R"><rect x="0" y="60" width="120" height="90"/></clipPath></defs>' + half('L', 'swing') + half('R', 'swingr'),
      front: glow(-78, 100, 8, '#5ae3ff', .5, 1.4) + glow(78, 100, 8, '#5ae3ff', .5, 1.4, .5) + tw(-80, 94, .7, '#fff', 0, 1.6) + tw(80, 94, .7, '#fff', .8, 1.6) + glint(-60, 98, -24, 98, '#fff', 0, 3.2) + glint(60, 98, 24, 98, '#fff', 1.6, 3.2) + emb(-78, 110, 8, '#9af0ff', 3, 2, -26) + emb(78, 110, 8, '#9af0ff', 3, 2, -26) }; };

  R.striker_lightning = function () { return { mot: [], back: glow(0, -100, 100, '#ffe36a', .05, 1.4), front:
    bolt(-60, -10, -14, 60, '#ffe36a', 0, 1.7, 3) + bolt(62, -10, 12, 60, '#ffe36a', .6, 2) + bolt(-40, -60, -25, 50, '#fff6a8', 1.1, 2.4) + bolt(44, -90, 20, 50, '#fff6a8', .3, 2.8) + bolt(-24, -150, -10, 46, '#ffe36a', 1.7, 3.1) + bolt(30, -170, 8, 40, '#ffe36a', 2.2, 3.4) +
    rings(0, 4, 70, 14, '#ffe36a', 2, 1.8, 2.4) + emb(0, -10, 60, '#ffe36a', 8, 1.6, -80) + ev(glow(0, -100, 90, '#fff6a8', .14, 1) + bolt(0, 6, 0, 210, '#fff', 0, 11, 4.4), 6, 2) }; };
  R.striker_goldgloves = function () { return { mot: ['beat'], back: glow(0, 0, 28, GOLD, .22, 2.4), front:
    orbit(0, 0, 24, 24, 3, 3, function (i) { return star(3.4, i ? PALE : '#fff'); }) + glint(-14, -14, 14, 14, '#fff', 0, 2.6) + glint(14, -14, -14, 14, '#fff', 1.3, 2.6) + tw(0, -22, .8, PALE, .5, 1.8) +
    ev(rings(0, 0, 30, 30, GOLD, 2, 1.2, 3.4) + glow(0, 0, 34, '#fff', .55, .5), 7, 1) + emb(0, -14, 12, GOLD, 5, 2, -34) }; };
  R.striker_dragonhair = function () { return { mot: ['tilt@0,12@2.6', 'halo'], back: glow(0, -30, 62, GOLD, .22, 2), front:
    fl(-34, -56, .9, GOLD, '#fff3a0', 0, -20) + fl(-14, -68, 1, GOLD, '#fff3a0', .15, -6) + fl(14, -68, 1, GOLD, '#fff3a0', .3, 6) + fl(34, -56, .9, GOLD, '#fff3a0', .45, 20) +
    emb(0, -62, 40, '#fff3a0', 8, 2.2, -50) + ev(rings(0, -30, 60, 40, GOLD, 2, 1.4, 3) + glow(0, -30, 66, GOLD, .22, .6), 7, 1) + glint(-50, -40, 50, -40, '#fff', 1, 4.2) }; };
  R.striker_spiritdragon = function () { return { mot: ['undul'], back: glow(-34, 110, 50, '#7fe3ff', .07, 4), front:
    onpath('M-30 60C-60 90 -10 130 -36 170', 5, T(0, 0, 1, glow(0, 0, 5, '#bff3ff', .6, 1.2) + dot(2, '#fff'))) + onpath('M-36 170C-10 130 -60 90 -30 60', 7, T(0, 0, 1, dot(1.6, '#bff3ff')), 1) +
    smoke(-30, 40, '#bff3ff', 3, 3.8, .35) + emb(-36, 180, 10, '#7fe3ff', 5, 3, -50) + glow(-30, 34, 5, '#ffe36a', .9, 1.6) + tw(-48, 90, .7, '#fff', 0, 2.4) + tw(-22, 130, .6, '#fff', 1.2, 2.4) +
    ev(smoke(-30, 30, '#e8fbff', 5, 1.6, .7) + emb(-32, 30, 14, '#7fe3ff', 6, 1, -44), 8, 1) }; };

  /* ---------- set 2: Frostguard / Duskstalker / Void Sorcerer / Steamwright / Neon Fighter ---------- */
  var VIO = '#a06aff', VPALE = '#d9b8ff', CY = '#00e5ff', MG = '#ff2fb3', BRASS = '#ffd54a';
  R.warrior_frosthelm = function () { return { front: glint(-15, -50, 15, -30, '#fff', 0, 3.2) + tw(0, -64, .6, '#fff', .5, 2.4) + tw(-18, -54, .5, ICE, 1.4, 2.6) + emb(0, -30, 20, '#d8f4ff', 3, 3, -30) }; };
  R.warrior_frostmantle = function () { return { mot: ['sway@0,108'], front: fall(0, 120, 34, '#fff', 4, 3.4, 'star', 70) + tw(-30, 150, .5, '#fff', .6, 2.8) + tw(24, 176, .5, '#fff', 1.7, 2.8) }; };
  R.warrior_rimeplate = function () { return { front: glint(-34, 108, -22, 120, '#fff', 0, 3.4) + glint(34, 108, 22, 120, '#fff', 1.6, 3.4) + tw(0, 127, .5, '#fff', .8, 2.4) }; };
  R.warrior_blizzard = function () { return { back: glow(0, -80, 70, '#bfe6ff', .08, 3.2), front: fall(0, -170, 64, '#fff', 12, 3.4, 'star', 170) + rings(0, 2, 66, 12, '#bfe6ff', 2, 3, 2) + smoke(-40, -4, '#e8f6ff', 3, 4, .3) + smoke(44, -4, '#e8f6ff', 3, 4.6, .3) }; };
  R.warrior_glacier = function () { return { mot: [], back: glow(0, -50, 28, '#7fd0ff', .28, 2.2), front: glint(0, -12, 0, -80, '#fff', 0, 2.8) + glint(-6, -40, 14, -60, '#fff', 1.4, 3.2) + fall(0, -70, 12, '#d8f4ff', 5, 2.4, 'star', 50) + smoke(0, -40, '#e8fbff', 3, 3.2, .35) + tw(0, -90, .7, '#fff', .3, 1.8) + ev(rings(0, -50, 14, 38, '#bfe6ff', 2, 1.2, 2.4) + glow(0, -50, 40, '#fff', .45, .6), 7, 1) }; };

  R.archer_duskhood = function () { return { mot: ['breath'], front: glow(-8, -4, 5, '#ffe36a', .9, 2.4) + glow(8, -4, 5, '#ffe36a', .9, 2.4, .2) + ev('<rect x="-12" y="-6" width="24" height="3.4" rx="1.7" fill="#2c3a3e"/>', 6, 3) + emb(0, -44, 14, '#9fb4bc', 3, 3.4, -24) }; };
  R.archer_ravencloak = function () { return { mot: ['flutter'], front: fall(0, 130, 42, '#23262c', 4, 3.8, 'drop', 70) + glint(-30, 150, 30, 190, '#9fb4cc', 0, 4) + ev(fall(0, 120, 46, '#3b4a5a', 6, 1.6, 'drop', 90), 9, 1) }; };
  R.archer_moonsash = function () { return { front: glow(0, 126, 14, '#e8f6ff', .3, 2.6) + tw(-3, 122, .7, '#fff', 0, 2.2) + glint(-26, 112, 24, 170, '#fff', 1.4, 4) }; };
  R.archer_fireflies = function () { return { back: glow(0, -80, 70, '#c8ff6a', .06, 3), front: orbit(0, -90, 62, 26, 7, 4, function (i) { return glow(0, 0, 6, '#c8ff6a', .5, 1.6 + i * .3, i * .3) + '<circle r="2.6" fill="#f4ffb0"/>'; }, -8) + orbit(0, -40, 50, 16, 5.4, 3, function () { return '<circle r="2.2" fill="#f4ffb0"/>'; }, 6) + emb(0, 0, 50, '#e8ff8a', 6, 2.8, -60) }; };
  R.archer_moonbow = function () { return { mot: [], back: glow(14, 0, 34, '#bfe6ff', .18, 3), front: glint(2, -58, 2, 58, '#fff', 0, 2.6) + tw(30, 0, .8, '#fff6bf', .4, 2.2) + emb(2, 56, 8, '#e8f6ff', 4, 2.4, -40) + ev(rings(2, 0, 14, 58, '#e8f6ff', 2, 1.4, 2.4) + glow(2, 0, 46, '#fff', .3, .6), 7, 1) + orbit(24, 0, 20, 52, 5, 2, function () { return '<circle r="2" fill="#fff"/>'; }) }; };

  R.wizard_voidcrown = function () { return { mot: ['hover'], back: glow(0, -34, 24, VIO, .25, 2.4), front: glow(0, -34, 9, VPALE, .6, 1.6) + orbit(0, -42, 34, 8, 4.4, 3, function () { return '<path d="M0 -4 3 0 0 4-3 0Z" fill="' + VPALE + '"/>'; }) + tw(-26, -54, .5, VPALE, 0, 2.4) + tw(26, -54, .5, VPALE, 1.2, 2.4) }; };
  R.wizard_voidrift = function () { return { mot: ['sway@0,108'], front: rings(0, 152, 20, 34, VPALE, 2, 3, 1.6) + orbit(0, 152, 14, 26, 3.4, 3, function () { return '<circle r="1.8" fill="#fff"/>'; }) + tw(-6, 140, .45, '#fff', 0, 2) + tw(5, 160, .4, '#fff', 1, 2.4) + smoke(0, 126, VIO, 2, 3.8, .3) }; };
  R.wizard_voidheart = function () { return { front: glow(0, 134, 18, VIO, .35, 2, 0) + rings(0, 134, 12, 12, VPALE, 2, 2.4, 1.6) + tw(0, 134, .5, '#fff', .5, 2) }; };
  R.wizard_horizon = function () { return { back: glow(0, -90, 80, VIO, .07, 3.4), front: rings(0, 2, 70, 13, VPALE, 3, 3.4, 2) + orbit(0, 2, 60, 11, 4.6, 4, function (i) { return glow(0, 0, 5, VIO, .5, 1.6, i * .3) + '<circle r="2.4" fill="' + VPALE + '"/>'; }) + orbit(0, -90, 46, 100, 9, 3, function () { return '<circle r="2" fill="#fff"/>'; }, 8) + fall(0, -190, 50, VPALE, 7, 3.2, 'star', 190) }; };
  R.wizard_singularity = function () { return { mot: ['pulse'], back: glow(0, -64, 36, VIO, .22, 2), front: rings(0, -64, 26, 26, VPALE, 3, 2.6, 2) + orbit(0, -64, 26, 7, 3.2, 3, function (i) { return '<circle r="2.6" fill="' + (i ? VPALE : '#fff') + '"/>'; }, -24) + orbit(0, -64, 40, 40, 6, 3, function () { return '<path d="M0 -3 2 0 0 3-2 0Z" fill="#fff"/>'; }) + smoke(0, -50, '#3a2a5a', 3, 3, .35) + tw(0, -84, .7, VPALE, .4, 2.2) + ev(glow(0, -64, 60, '#fff', .35, .5) + rings(0, -64, 40, 40, VIO, 2, 1.4, 3), 8, 1) }; };

  R.engineer_tophat = function () { return { mot: ['tilt'], front: smoke(12, -62, '#e8e8e8', 3, 3.4, .4) + glint(-14, -60, 14, -34, '#fff6bf', 0, 3.6) + tw(12, -36, .45, '#fff6bf', .6, 2.2) }; };
  R.engineer_steampack = function () { return { mot: ['bob'], front: smoke(-22, 76, '#f4f4f4', 4, 2.6, .55) + smoke(22, 70, '#f4f4f4', 4, 3, .55) + emb(0, 168, 14, '#ffe9b0', 4, 2, -20) + ev(smoke(-22, 76, '#fff', 6, 1.2, .75) + smoke(22, 70, '#fff', 6, 1.2, .75), 7, 1) + glow(0, 136, 14, '#ffe36a', .2, 1.8) }; };
  R.engineer_gaugevest = function () { return { front: glow(0, 138, 15, '#ffe36a', .2, 1.4) + ev('<path d="M-6 144A10 10 0 0 1 6 144" fill="none" stroke="#ff4a3a" stroke-width="4"/>', 5, 3) + tw(-8, 130, .45, '#fff', 0, 2.4) }; };
  R.engineer_steamvents = function () { return { front: smoke(-50, -6, '#fff', 4, 2.4, .55) + smoke(50, -6, '#fff', 4, 2.8, .55) + smoke(0, 0, '#fff', 4, 2.2, .55) + ev(smoke(-50, -6, '#fff', 6, 1.2, .8) + smoke(50, -6, '#fff', 6, 1.2, .8) + smoke(0, 0, '#fff', 6, 1.2, .8), 5, 1) + rings(0, 2, 64, 11, '#ffe9b0', 2, 3, 1.6) }; };
  R.engineer_teslawrench = function () { return { mot: [], back: glow(0, -26, 20, '#7ad7ff', .22, 1.6), front: bolt(0, -80, -60, 26, '#9af0ff', 0, 1.6) + bolt(0, -80, 60, 26, '#9af0ff', .5, 1.9) + bolt(0, -80, 0, 22, '#dffaff', 1, 2.3) + rings(0, -20, 10, 3, '#9af0ff', 2, 1.4, 1.4) + glow(0, -80, 12, '#dffaff', .5, 1, 0) + emb(0, -50, 10, '#9af0ff', 4, 1.6, -30) + glint(-12, -78, 12, -60, '#fff', .6, 2.4) + ev(bolt(2, -80, 150, 90, '#dffaff', 0, 9, 3) + glow(0, -80, 34, '#fff', .55, .5), 6, 2) }; };

  R.striker_neonvisor = function () { return { back: glow(0, 2, 22, CY, .18, 2), front: ev('<rect x="-26" y="-2" width="52" height="4" fill="#fff" opacity=".7"/>', 3, 2) + glint(-22, 2, 22, 2, '#fff', 0, 2.4) + glow(-16, 4, 4, MG, .6, 1.4) + glow(16, 4, 4, CY, .6, 1.4, .3) }; };
  R.striker_neonstream = function () { return { mot: ['flap@0,110@2.2'], front: glow(-30, 190, 18, MG, .16, 2) + glow(30, 190, 18, CY, .16, 2.4) + emb(-40, 200, 10, CY, 4, 2.2, -30) + emb(38, 200, 10, MG, 4, 2.4, -30) + glint(-40, 120, -30, 196, '#fff', 0, 2.8) + glint(38, 120, 30, 196, '#fff', 1.2, 2.8) }; };
  R.striker_arcreactor = function () { return { front: glow(0, 134, 22, CY, .3, 1.4) + rings(0, 134, 15, 15, CY, 2, 1.8, 2) + tw(0, 134, .8, '#fff', .2, 1.6) }; };
  R.striker_neongrid = function () { return { back: glow(0, -60, 70, MG, .06, 2.4), front: rings(0, 2, 70, 13, CY, 3, 2.4, 2) + rings(0, 2, 46, 8, MG, 2, 2.4, 1.6) + emb(0, -4, 60, CY, 8, 2.2, -90) + emb(0, -4, 50, MG, 6, 2.6, -70) + ev(glow(0, -60, 80, '#fff', .12, .8) + rings(0, 2, 78, 15, '#fff', 2, 1.2, 3), 6, 1) }; };
  R.striker_plasmafists = function () { return { mot: ['beat'], back: glow(0, -10, 30, CY, .25, 1.4), front: fl(-12, -10, .9, '#7ad7ff', '#fff', 0) + fl(0, -12, 1.1, '#7ad7ff', '#fff', .2) + fl(12, -10, .9, '#7ad7ff', '#fff', .4) + orbit(0, 0, 22, 22, 2.4, 3, function (i) { return '<circle r="2.6" fill="' + (i ? MG : CY) + '"/>'; }) + emb(0, -20, 14, CY, 5, 1.6, -30) + glint(-14, -14, 14, 14, '#fff', .6, 2.2) + ev(rings(0, 0, 30, 30, CY, 2, 1.2, 3.4) + glow(0, 0, 38, '#fff', .55, .5), 7, 1) }; };

  /* ---------- set 3: Crimson Samurai / Verdant Druid / Alchemist / Clockwork / Sunfist Monk ---------- */
  var SAK = '#ffb3cc', LEAFG = '#6fbf5a', MINT = '#6adf8a', QI = '#ffe36a';
  R.warrior_kabuto = function () { return { front: glint(-18, -44, 18, -60, '#fff6bf', 0, 3.4) + tw(0, -70, .6, GOLD, .5, 2.4) + glint(-30, 6, 30, 6, '#fff', 1.6, 4) }; };
  R.warrior_sashimono = function () { return { mot: ['sway@0,60@3.4'], front: glint(8, 70, 40, 140, '#fff', 0, 4) + glow(24, 108, 16, '#ffd54a', .16, 2.4) + fall(24, 70, 14, SAK, 3, 3.4, 'star', 90) }; };
  R.warrior_doarmor = function () { return { front: glint(-22, 120, 22, 150, '#fff6bf', 0, 3.6) + tw(-30, 112, .5, GOLD, 1, 2.4) + tw(30, 112, .5, GOLD, 2, 2.4) }; };
  R.warrior_sakura = function () { return { back: glow(0, -80, 66, '#ffb3cc', .08, 3), front: fall(0, -170, 60, SAK, 12, 4.6, 'drop', 180) + rings(0, 2, 62, 11, SAK, 2, 3, 1.8) + emb(0, -4, 50, '#fff', 5, 3, -70) }; };
  R.warrior_katana = function () { return { back: glow(0, -50, 22, '#e8f6ff', .2, 2.4), front: glint(0, -8, 2, -90, '#fff', 0, 2.2) + glint(-4, -60, 6, -30, '#fff', 1.2, 2.8) + tw(2, -94, .6, '#fff', .3, 1.8) + ev(rings(0, -50, 8, 44, '#e8f6ff', 2, 1, 2.4) + glow(0, -50, 34, '#fff', .45, .5), 6, 1) + ev('<path d="M-30 -80Q0 -10 40 -80" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/>', 8, 2) + fall(0, -80, 10, SAK, 4, 3.2, 'drop', 70) }; };

  R.archer_antlerwreath = function () { return { mot: ['breath'], front: tw(-18, -66, .5, '#fff6bf', 0, 2.6) + tw(18, -66, .5, '#fff6bf', 1.2, 2.6) + fall(0, -40, 24, LEAFG, 3, 3.6, 'drop', 60) }; };
  R.archer_leafcape = function () { return { mot: ['flutter'], front: fall(0, 130, 40, LEAFG, 5, 3.4, 'drop', 80) + glint(-24, 140, 24, 190, '#e8ffd8', 0, 4) + emb(0, 200, 30, '#b8f08a', 4, 3, -30) }; };
  R.archer_barkplate = function () { return { front: tw(-14, 120, .45, '#e8ffd8', 0, 2.6) + tw(14, 124, .45, '#e8ffd8', 1.2, 2.6) + glow(0, 150, 8, '#ff7a8a', .35, 2.4) }; };
  R.archer_pollen = function () { return { back: glow(0, -80, 66, '#ffe36a', .06, 3), front: orbit(0, -80, 56, 30, 8, 5, function (i) { return glow(0, 0, 6, '#ffe36a', .5, 1.8, i * .3) + '<circle r="2.4" fill="#fff3a0"/>'; }, 10) + emb(0, 0, 50, '#ffe36a', 8, 3, -120) + rings(0, 2, 58, 10, '#ffe36a', 2, 3, 1.6) }; };
  R.archer_vinebow = function () { return { back: glow(14, 0, 34, '#9be86a', .14, 3), front: glint(2, -58, 2, 58, '#fff', 0, 2.8) + fall(30, -40, 14, '#6fbf5a', 5, 3, 'drop', 90) + orbit(28, 0, 14, 48, 5.2, 3, function () { return '<circle r="2.4" fill="#ffd54a"/>'; }) + tw(38, -14, .6, '#ff7a8a', .5, 2.2) + tw(38, 16, .6, '#ffd54a', 1.4, 2.2) + ev(rings(2, 0, 14, 60, '#b8f08a', 2, 1.4, 2.4) + glow(2, 0, 50, '#fff', .3, .6), 7, 1) }; };

  R.wizard_alchhat = function () { return { front: glint(-18, -26, -4, -12, '#fff', 0, 3) + glint(4, -26, 18, -12, '#fff', 1.4, 3) + smoke(0, -44, '#cfeaff', 2, 3.4, .35) }; };
  R.wizard_cauldronpack = function () { return { mot: ['bob'], front: T(34, -26, 1, smoke(0, 104, '#b8ffd0', 4, 2.8, .55) + emb(0, 108, 16, MINT, 6, 2.2, -50) + glow(0, 110, 22, MINT, .22, 2) + ev(smoke(0, 104, '#fff', 6, 1.2, .8) + emb(0, 108, 20, '#b8ffd0', 8, 1.2, -70), 8, 1)) }; };
  R.wizard_vialbelt = function () { return { front: glow(-14, 124, 6, '#ff6a8a', .4, 2, 0) + glow(-2, 136, 6, '#6ad7ff', .4, 2, .4) + glow(10, 148, 6, '#ffe36a', .4, 2, .8) + glow(20, 158, 6, '#9be86a', .4, 2, 1.2) + tw(-2, 130, .45, '#fff', .6, 2.4) }; };
  R.wizard_alchemist = function () { return { back: glow(0, -70, 70, '#3fc8a0', .07, 3), front: rings(0, 2, 66, 12, '#3fc8a0', 2, 3, 2) + orbit(0, 2, 46, 8, 5, 3, function () { return '<path d="M0 -4 3.5 3H-3.5Z" fill="#ffe36a"/>'; }) + emb(0, -2, 50, MINT, 8, 2.6, -100) + ev(glow(0, -60, 76, '#fff', .18, .8) + rings(0, 2, 74, 14, '#ffe36a', 2, 1.2, 3), 7, 1) }; };
  R.wizard_flaskstaff = function () { return { mot: [], back: glow(0, -62, 26, '#3fc8ff', .26, 2), front: emb(0, -72, 10, '#9be8ff', 7, 2, -34) + smoke(0, -88, '#cfeaff', 3, 2.6, .5) + tw(-18, -74, .6, '#fff', 0, 2) + tw(16, -80, .5, '#fff', 1, 2.2) + glow(0, -54, 12, '#3fc8ff', .6, 1.4) + ev(glow(0, -68, 44, '#fff', .55, .5) + emb(0, -80, 14, '#cfeaff', 10, 1, -60) + rings(0, -66, 22, 22, '#3fc8ff', 2, 1.2, 3), 7, 1) + orbit(0, -66, 24, 10, 4, 2, function () { return '<circle r="2.2" fill="#9be8ff"/>'; }, -20) }; };

  R.engineer_gearcrown = function () { return { front: orbit(0, -40, 26, 26, 6, 2, function () { return glow(0, 0, 4, '#ffd54a', .5, 1.6) + '<circle r="1.8" fill="#fff6bf"/>'; }) + glint(-14, -54, 14, -26, '#fff6bf', 0, 3.2) + smoke(0, -66, '#e8e8e8', 2, 3, .35) }; };
  R.engineer_clockwings = function () { return { mot: ['flapbig@0,112@3'], front: glint(-60, 130, -30, 170, '#fff6bf', 0, 3.4) + glint(60, 130, 30, 170, '#fff6bf', 1.4, 3.4) + glow(-38, 132, 7, '#ffe36a', .4, 1.6) + glow(38, 132, 7, '#ffe36a', .4, 1.6, .5) + emb(0, 180, 40, '#ffe9b0', 4, 2.6, -30) }; };
  R.engineer_chronometer = function () { return { front: glow(0, 138, 17, '#ffe36a', .2, 1.8) + rings(0, 138, 15, 15, '#ffe9b0', 2, 2, 1.4) + tw(-8, 130, .45, '#fff', .3, 2.4) }; };
  R.engineer_gearring = function () { return { front: rings(0, 2, 64, 11, '#ffd54a', 2, 3, 1.8) + orbit(0, -90, 56, 100, 10, 4, function (i) { return '<circle r="' + (5 + i % 2 * 2) + '" fill="#c98a2a" stroke="#6a4412" stroke-width="1.4"/><circle r="1.8" fill="#f4ead0"/>'; }, 6) + emb(0, 0, 50, '#ffe9b0', 5, 3, -80) }; };
  R.engineer_pendulum = function () { return { mot: ['swing@0,20@4'], back: glow(0, -66, 30, '#ffe36a', .14, 2.4), front: rings(0, -66, 10, 10, '#ffe9b0', 2, 2, 1.6) + glint(-22, -80, 22, -52, '#fff', 0, 3) + tw(0, -92, .6, '#fff6bf', .5, 2) + orbit(0, -66, 30, 14, 4, 3, function () { return '<circle r="2.2" fill="#ffd54a"/>'; }) + ev(rings(0, -66, 34, 34, GOLD, 2, 1.2, 3.4) + glow(0, -66, 44, '#fff', .45, .5), 7, 1) + emb(0, -52, 20, '#ffe9b0', 5, 2, -30) }; };

  R.striker_kasa = function () { return { mot: ['tilt'], front: glint(-36, -14, 36, -14, '#fff', 0, 4) + fall(0, -30, 34, '#e8c878', 2, 3.4, 'drop', 40) }; };
  R.striker_windscarf = function () { return { mot: ['flap@0,110@1.8'], front: glint(-50, 130, -20, 190, '#fff', 0, 3) + emb(-50, 190, 10, '#ffb3a0', 4, 2, -30) }; };
  R.striker_prayerbeads = function () { return { front: glow(0, 146, 8, QI, .5, 2.4) + tw(0, 146, .5, '#fff', 0, 2.2) + glint(-18, 116, 18, 116, '#fff', 1, 3.4) }; };
  R.striker_qiaura = function () { return { back: glow(0, -90, 80, QI, .08, 2.6), front: rings(0, 2, 64, 11, QI, 3, 2.8, 2) + orbit(0, -90, 56, 100, 6, 4, function (i) { return glow(0, 0, 6, QI, .5, 1.6, i * .3) + '<circle r="2.4" fill="#fff6bf"/>'; }, 10) + emb(0, -2, 50, QI, 8, 2.4, -150) + ev(glow(0, -90, 90, '#fff', .16, .8) + rings(0, 2, 72, 13, '#fff', 2, 1.2, 3), 7, 1) }; };
  R.striker_windstaff = function () { return { mot: ['swing@0,10@3.4'], back: glow(0, -30, 30, '#bfe6ff', .14, 2.4), front: rings(0, -30, 18, 50, '#bfe6ff', 2, 2.2, 1.6) + onpath('M-26 -60Q0 -80 26 -60', 3, '<circle r="2.6" fill="#fff"/>') + glint(-4, -84, 4, 20, '#fff', 0, 2.4) + emb(0, 22, 12, '#e8f6ff', 4, 2.2, -20) + ev('<path d="M-40 -70Q0 -20 40 -70M-40 -30Q0 20 40 -30" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/>' + glow(0, -30, 56, '#bfe6ff', .3, .5), 6, 1) }; };

  /* ---------- loose cosmetics (no set): light motion for commons, one or two effects for rares, a few layers for epics ---------- */
  var MO = Cos.MOTION || {};
  MO.warrior_bandana = 'flutter'; MO.warrior_travelcloak = 'sway'; MO.warrior_club = 'swing@0,20@5.5';
  MO.archer_beret = 'tilt'; MO.archer_satchel = 'bob'; MO.archer_huntermantle = 'sway';
  MO.wizard_flowerpin = 'bob'; MO.wizard_quillpack = 'sway'; MO.wizard_wizscarf = 'flutter'; MO.wizard_runemantle = 'sway';
  MO.engineer_minelamp = 'blink'; MO.engineer_cablepack = 'bob'; MO.engineer_mallet = 'swing@0,20@5';
  MO.striker_towel = 'sway'; MO.striker_sash = 'flutter'; MO.striker_furcollar = 'breath'; MO.striker_nunchaku = 'swing@0,20@3.2';
  R.warrior_greathelm = function () { return { front: glint(-22, -30, 22, -10, '#fff', 0, 3.8) + glow(0, -14, 6, '#ffb3a0', .12, 3) }; };
  R.warrior_coif = function () { return { front: glint(-20, 114, 20, 130, '#fff', 0, 3.6) + tw(0, 124, .45, '#fff', 1.4, 2.8) }; };
  R.warrior_spear = function () { return { mot: ['bob'], front: glint(0, -108, 0, -82, '#fff', 0, 2.6) + tw(0, -112, .6, '#fff', .6, 2.2) }; };
  R.warrior_fervor = function () { return { back: glow(0, -50, 64, '#ff6a4a', .08, 1.8), front: rings(0, 2, 60, 10, '#ff6a4a', 3, 2.2, 2) + emb(0, -2, 52, '#ffb347', 9, 1.9, -90) + fall(0, -130, 56, '#ff6a4a', 5, 2.6, 'star', 130) + ev(glow(0, -40, 70, '#fff', .16, .7) + rings(0, 2, 66, 12, '#ffd9a0', 2, 1.2, 3), 8, 1) }; };
  R.archer_scope = function () { return { front: glint(4, -20, 20, -2, '#fff', 0, 2.8) + tw(12, -10, .5, '#fff', 1, 2.2) }; };
  R.archer_crossbow = function () { return { front: glint(-28, -34, 28, -34, '#fff', 0, 3.2) + ev(bolt(0, -64, 0, 14, '#fff', 0, 5, 2), 5, 2) }; };
  R.archer_windstep = function () { return { front: rings(0, 2, 58, 9, '#bff4dc', 2, 2.6, 2) + fall(0, -180, 50, '#8fe8a8', 6, 3.6, 'drop', 190) + orbit(0, -60, 46, 16, 5, 3, function () { return '<circle r="2.2" fill="#e8fff4"/>'; }, 12) + emb(0, -4, 52, '#bff4dc', 6, 2.4, -80) }; };
  R.wizard_spectacles = function () { return { front: glint(-14, -10, -6, 0, '#fff', 0, 3) + glint(6, -10, 14, 0, '#fff', 1.4, 3) }; };
  R.wizard_crystalball = function () { return { mot: ['bob'], back: glow(0, -10, 24, '#9fd0ff', .3, 2.4), front: orbit(0, -10, 12, 6, 3.2, 3, function () { return '<circle r="1.8" fill="#fff"/>'; }) + tw(8, -22, .5, '#fff', .4, 2) + glow(0, -10, 8, '#c8a8ff', .4, 2, .6) }; };
  R.wizard_sparkstorm = function () { return { back: glow(0, -80, 66, '#b98bff', .07, 2.6), front: rings(0, 2, 60, 10, '#b98bff', 2, 2.6, 2) + tw(-52, -30, .8, '#e8d8ff', 0, 1.8) + tw(46, -64, .8, '#e8d8ff', .6, 1.8) + tw(-34, -110, .8, '#e8d8ff', 1.2, 1.8) + tw(50, -150, .8, '#e8d8ff', .3, 1.8) + tw(-14, -180, .8, '#e8d8ff', .9, 1.8) + orbit(0, -90, 52, 90, 6, 3, function () { return '<circle r="2.2" fill="#fff"/>'; }, 8) + ev(glow(0, -80, 80, '#fff', .15, .7), 7, 1) }; };
  R.engineer_headset = function () { return { front: glow(-2, 18, 4, '#ff8a3a', .7, 1.2) + glint(-28, -30, 28, -30, '#fff', 0, 3.4) }; };
  R.engineer_solder = function () { return { front: smoke(0, -64, '#dfe6ee', 3, 2.4, .5) + glow(0, -60, 8, '#ffd54a', .5, 1.2) + emb(0, -60, 6, '#ffb347', 4, 1.4, -30) }; };
  R.engineer_circuitvest = function () { return { front: glow(-4, 132, 6, '#5ae3ff', .5, 1.6) + glow(10, 146, 6, '#5ae3ff', .5, 1.6, .5) + glow(16, 130, 6, '#5ae3ff', .5, 1.6, 1) + glint(-16, 120, 10, 146, '#fff', .3, 2.6) }; };
  R.engineer_staticfield = function () { return { back: glow(0, -70, 60, '#7ad7ff', .07, 1.4), front: bolt(-44, 0, 8, 34, '#9af0ff', 0, 1.7) + bolt(42, 0, -8, 38, '#9af0ff', .5, 2) + bolt(-4, -4, 0, 44, '#dffaff', 1, 2.3) + rings(0, 2, 60, 10, '#9af0ff', 2, 2.2, 2) + emb(0, -4, 50, '#9af0ff', 7, 1.6, -80) + ev(glow(0, -60, 80, '#fff', .2, .6), 6, 1) }; };
  R.striker_shades = function () { return { front: glint(-24, -4, 24, -4, '#fff', 0, 3.2) }; };
  R.striker_topknot = function () { return { mot: ['bob'], front: tw(0, -72, .5, '#fff', .4, 2.4) }; };
  R.striker_impact = function () { return { back: glow(0, -30, 60, '#ffb347', .08, 1.6), front: rings(0, 2, 64, 11, '#ff8a3a', 3, 1.6, 3) + rings(0, 2, 40, 7, '#ffe36a', 2, 1.6, 2, .5) + emb(0, -4, 56, '#ffe36a', 8, 1.2, -50) + ev(glow(0, -20, 80, '#fff', .3, .5) + rings(0, 2, 80, 14, '#fff', 2, 1, 3.6), 6, 1) }; };

  /* ===== TIER 9 / 10 UNLOCKS: layered, multi-clock recipes ===== */
  var PUR = '#c9b6ff', CY = '#7ae8ff', CYN = '#9fd6ff', JADE = '#2fd0a0';
  function spk(n, x0, x1, y0, y1, c, base, dur) { var o = '', i; for (i = 0; i < n; i++) o += tw(x0 + (x1 - x0) * ((i * 37 % 100) / 100), y0 + (y1 - y0) * ((i * 61 % 100) / 100), .5 + (i % 3) * .15, c, base + i * .53, dur || 2.6); return o; }
  function shoot(p, dur, d, c) { return onpath(p, dur, '<path d="M0 0-16 -5" stroke="' + c + '" stroke-width="1.6" stroke-linecap="round" opacity=".7"/>' + dot(2.2, '#fff'), d); }
  /* --- warrior --- */
  R.warrior_sunhelm = function () { return { mot: ['breath'],
    back: glow(0, -52, 36, '#ffd86b', .26, 2.4) + spinr(0, -52, 16, rays(12, 14, 34, '#ffb347', .85)) + spinr(0, -52, 24, rays(8, 20, 40, '#fff3c4', .45), true),
    front: glint(-22, -12, 22, -12, '#fff', 0, 3.2) + tw(0, -52, .9, '#fff', .2, 2) + emb(0, -44, 18, '#ffb347', 5, 2.2, -38) + rings(0, -52, 16, 16, '#fff3b0', 2, 2.8, 1.6) + ev(rays(14, 28, 48, '#fff3b0', .9).replace('<path', '<path transform="translate(0 -52)"'), 7, 2) }; };
  R.warrior_ivorycape = function () { return { mot: ['undul'],
    back: glow(0, 160, 70, '#fff3c4', .16, 3.6),
    front: scan(-34, 38, 112, 222, '#fff6bf', 4.2, 3, 0) + glint(-22, 120, 30, 208, '#fff', 1, 3.8) + fall(0, 108, 34, '#ffd86b', 6, 4.6, 'star', 96) + spk(5, -40, 44, 130, 220, '#ffe9a0', .3, 3) + ev('<path d="M-14 122Q-30 176 -24 226M14 122Q32 176 28 226" stroke="#fff" stroke-width="4" fill="none" opacity=".9"/>', 8, 3) }; };
  R.warrior_goldplate = function () { return { mot: ['beat'],
    back: glow(0, 128, 22, '#ffb347', .38, 1.8),
    front: spinr(0, 128, 9, rays(10, 12, 20, '#fff3c4', .95)) + spinr(0, 128, 14, rays(6, 9, 16, '#ff9a3d', .8), true) + rings(0, 128, 12, 12, '#fff3c4', 3, 2.4, 1.8) + glint(-20, 112, 20, 148, '#fff', 0, 3.4) + glint(20, 112, -20, 148, '#fffbe0', 1.7, 3.4) + tw(-18, 134, .55, '#fff', .6, 2.2) + tw(18, 120, .55, '#fff', 1.4, 2.2) + emb(0, 112, 20, '#ffd86b', 4, 2.6, -22) + ev('<circle cx="0" cy="128" r="24" fill="#fff3b0" opacity=".6"/>', 6, 1) }; };
  R.warrior_halosun = function () { return { mot: ['pulse'],
    back: glow(0, -10, 72, '#ffd86b', .13, 3.2) + rings(0, 0, 70, 13, '#ffb347', 3, 3.4, 2.6) + rings(0, 0, 44, 8, '#fff3c4', 2, 2.6, 1.8, .4),
    front: orbit(0, -4, 66, 11, 9, 6, function (i) { return glow(0, 0, 5, '#ffd86b', .5, 1.6, i * .3) + dot(2, i % 2 ? '#fff' : '#ffcf5a'); }) + emb(0, 2, 62, '#ffd86b', 9, 3, -64) + fall(0, -92, 56, '#fff3c4', 5, 4.6, 'star', 80) + spk(4, -64, 64, -50, -4, '#fff', 0, 2.4) + ev(rings(0, 0, 90, 16, '#fff3b0', 2, 1.4, 3), 7, 1) + ev(rays(16, 30, 96, '#ffe08a', .5).replace('<path', '<path transform="translate(0 -20) scale(1 .5)"'), 9, 3) }; };
  R.warrior_suncleaver = function () { return { mot: ['tilt@0,20@3.6'],
    back: glow(0, -62, 38, '#ffb347', .24, 1.6) + glow(0, -100, 20, '#fff3b0', .3, 1.1),
    front: fl(8, -64, .95, FIRE1, FIRE2, 0) + fl(-8, -52, .8, FIRE1, FIRE2, .22) + fl(0, -84, 1.1, '#ff9a3d', '#fff0a0', .1) + fl(10, -96, .7, FIRE1, FIRE2, .3) + emb(0, -108, 16, '#ffb347', 7, 1.6, -44) + glint(0, -6, 0, -106, '#fff', 0, 2.8) + rings(0, -62, 22, 44, '#ffe08a', 2, 2.2, 1.6) + onpath('M0 -10V-110', 2.6, dot(2, '#fff')) + ev(rays(12, 14, 40, '#fff3b0', .9).replace('<path', '<path transform="translate(0 -112)"'), 6.5, 2) + bolt(10, -92, 40, 22, '#ffe36a', .4, 3.2, 2) }; };
  R.warrior_laurelcrown = function () { return { mot: ['breath'],
    back: glow(0, -30, 40, '#ffd86b', .15, 3),
    front: glint(-30, -16, 30, -16, '#fff', 0, 3) + orbit(0, -26, 42, 13, 7, 4, function (i) { return glow(0, 0, 4, '#ffd86b', .5, 1.4, i * .4) + '<ellipse rx="4.2" ry="1.8" fill="#ffd86b"/>'; }) + tw(-30, -24, .6, '#fff', .2, 2.4) + tw(30, -24, .6, '#fff', 1, 2.4) + tw(0, -50, .7, '#ff9aa8', .6, 2) + fall(0, -42, 36, '#ffd86b', 6, 3.8, 'leaf', 66) + emb(0, -44, 22, '#fff3b0', 4, 2.4, -26) + ev(glow(0, -30, 46, '#fff3b0', .5, 1), 8, 2) }; };
  /* --- archer --- */
  R.archer_constellation = function () { return { mot: ['breath'],
    back: glow(0, -24, 34, CYN, .14, 3),
    front: tw(-24, -14, .7, '#ffe08a', 0, 2.4) + tw(-12, -30, .6, '#fff', .5, 2.4) + tw(0, -22, .65, '#fff', 1, 2.4) + tw(12, -34, .75, '#ffe08a', 1.5, 2.4) + tw(24, -14, .6, '#fff', 2, 2.4) + shoot('M-60 -70L60 -10', 4.2, 0, '#e9f4ff') + shoot('M60 -80L-50 -30', 6, 2.4, '#9fd6ff') + emb(0, -40, 26, '#cfe6ff', 4, 3, -30) + glint(-26, -10, 26, -10, '#fff', 1, 4) + ev('<path d="M-24 -14 -12 -30 0 -22 12 -34 24 -14" stroke="#fff" stroke-width="2.4" fill="none"/>', 6, 2) }; };
  R.archer_nightcloak = function () { return { mot: ['undul'],
    back: glow(0, 170, 70, '#4a6ae0', .1, 4),
    front: tw(-34, 170, .8, '#fff', 0, 2.2) + tw(38, 150, .7, '#fff', .7, 2.6) + tw(-14, 206, .7, '#ffe08a', 1.3, 2.2) + tw(26, 196, .8, '#fff', 1.9, 2.8) + tw(-40, 130, .6, '#9fd6ff', .4, 2.4) + shoot('M-52 118L40 214', 5, 0, '#fff') + shoot('M50 126L-30 200', 7, 3, '#9fd6ff') + scan(-44, 50, 112, 222, '#7ab0ff', 5.4, 3, 0) + fall(0, 110, 40, '#cfe6ff', 6, 5, 'star', 100) + ev('<path d="M-36 214Q-6 196 30 212" stroke="#fff" stroke-width="4" fill="none" opacity=".8"/>', 9, 3) }; };
  R.archer_starmantle = function () { return { mot: ['beat'],
    back: glow(0, 124, 22, '#ffe08a', .3, 2),
    front: spinr(0, 124, 12, rays(8, 8, 15, '#fff', .8)) + tw(-16, 116, .5, '#fff', 0, 2) + tw(16, 116, .5, '#fff', .8, 2) + glint(-26, 108, 26, 124, '#fff', .4, 3) + rings(0, 124, 10, 10, '#9fd6ff', 2, 2.6, 1.6) + emb(0, 108, 22, '#cfe6ff', 4, 2.6, -24) + ev(rays(10, 12, 30, '#fff', .8).replace('<path', '<path transform="translate(0 124)"'), 7.5, 2) }; };
  R.archer_moonlitgale = function () { return { mot: ['drift'],
    back: glow(0, -14, 70, '#cfe6ff', .12, 3.4) + rings(0, 0, 66, 12, '#9fd6ff', 3, 3.2, 2.4),
    front: orbit(0, -2, 62, 11, 8, 5, function (i) { return glow(0, 0, 5, '#cfe6ff', .5, 1.8, i * .4) + dot(1.9, '#fff'); }) + orbit(0, -26, 40, 8, 5.5, 3, function () { return star(4, '#ffe08a'); }) + fall(0, -90, 56, '#cfe6ff', 6, 4.2, 'star', 90) + emb(0, 0, 54, '#e9f4ff', 7, 3.2, -52) + ev(rings(0, 0, 84, 15, '#fff', 2, 1.2, 2.6), 8, 1) + spk(4, -62, 62, -50, -6, '#fff', .2, 2.2) }; };
  R.archer_lunarbow = function () { return { mot: ['beat'],
    back: glow(-10, -28, 44, '#cfe6ff', .15, 2.8) + rings(-10, -28, 20, 50, '#9fd6ff', 2, 2.8, 1.6),
    front: onpath('M6 -78Q-40 -40 6 22', 3, dot(2.4, '#fff')) + onpath('M6 22Q-40 -40 6 -78', 3.6, dot(1.8, '#ffe08a'), -1) + tw(6, -80, .8, '#fff', 0, 2.2) + tw(6, 24, .8, '#fff', 1, 2.2) + glint(-4, -70, -22, -28, '#fff', .5, 3.4) + emb(-20, -28, 12, '#cfe6ff', 5, 2.6, -30) + ev('<path d="M6 -78V22" stroke="#fff" stroke-width="3" opacity=".9"/><path d="M6 -78Q-40 -40 6 22" stroke="#fff" stroke-width="3" fill="none" opacity=".8"/>', 5, 2) + fall(-10, -90, 22, '#cfe6ff', 3, 3.6, 'star', 60) }; };
  R.archer_stagantlers = function () { return { mot: ['nod@0,-30@7'],
    back: glow(0, -62, 46, CYN, .16, 3),
    front: glint(-14, -34, -38, -76, '#fff', 0, 3) + glint(14, -34, 38, -76, '#fff', 1.4, 3) + tw(-38, -78, .8, '#fff', .2, 2) + tw(38, -78, .8, '#fff', 1, 2) + tw(-16, -82, .6, CYN, .6, 2.4) + tw(16, -82, .6, CYN, 1.4, 2.4) + orbit(0, -58, 48, 16, 7, 4, function (i) { return glow(0, 0, 4, '#bfffe8', .5, 1.5, i * .4) + dot(1.6, '#e8fff6'); }) + fall(0, -60, 40, CYN, 5, 3.6, 'star', 60) + emb(0, -36, 26, '#e9f4ff', 5, 2.4, -32) + ev('<path d="M-14 -34 -24 -62 -38 -76M14 -34 24 -62 38 -76" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/>', 7, 1) }; };
  /* --- wizard --- */
  R.wizard_starcrown = function () { return { mot: ['breath'],
    back: glow(0, -56, 38, '#b98bff', .2, 2.6),
    front: orbit(0, -58, 36, 9, 6, 4, function (i) { return star(3.6, i % 2 ? '#fff' : '#ffe08a'); }) + tw(0, -52, .8, '#fff', 0, 2) + tw(-24, -66, .55, '#ffe08a', .8, 2.4) + tw(24, -66, .55, '#ffe08a', 1.6, 2.4) + tw(0, -80, .6, '#fff', 1.2, 2) + glint(-30, -34, 30, -34, '#fff', .5, 3.2) + emb(0, -70, 20, '#c9b6ff', 5, 2.6, -34) + rings(0, -56, 22, 10, '#c9b6ff', 2, 2.6, 1.6) + ev(rays(10, 10, 32, '#fff', .8).replace('<path', '<path transform="translate(0 -56)"'), 7, 1) }; };
  R.wizard_orbitbook = function () { return { mot: ['hover'],
    back: glow(40, 148, 30, '#c9b6ff', .16, 2.8),
    front: orbit(0, 150, 58, 12, 7, 4, function (i) { return glow(0, 0, 4, '#ffe08a', .5, 1.4, i * .3) + '<path d="M-3 -3H3M-3 0H3M-3 3H1" stroke="#ffe08a" stroke-width="1.2"/>'; }) + onpath('M30 140Q40 120 36 100', 3.4, '<path d="M-3 0H3" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>') + onpath('M46 140Q56 118 52 96', 4.2, star(3, '#ffe08a'), -1.2) + tw(40, 148, .8, '#ffe08a', 0, 2.2) + glint(28, 134, 54, 160, '#fff', .8, 3.6) + fall(40, 120, 18, '#c9b6ff', 4, 3.4, 'plus', 60) + ev('<rect x="26" y="130" width="28" height="36" rx="3" fill="#fff" opacity=".5" transform="rotate(14 40 148)"/>', 6.4, 2) }; };
  R.wizard_runesash = function () { return { mot: ['beat'],
    back: glow(0, 134, 36, '#9a6aff', .12, 3),
    front: onpath('M-26 108L26 160', 3.2, glow(0, 0, 5, '#ffe08a', .6, 1) + dot(2.2, '#fff')) + onpath('M26 160L-26 108', 4.4, dot(1.8, '#c9b6ff'), -1.6) + tw(-10, 124, .6, '#fff', 0, 2.2) + tw(4, 138, .6, '#fff', .7, 2.2) + tw(18, 152, .6, '#fff', 1.4, 2.2) + scan(-30, 30, 108, 162, '#ffe08a', 3.6, 2.4, 0) + emb(0, 130, 30, '#c9b6ff', 5, 2.8, -30) + ev('<path d="M-26 108 26 160" stroke="#fff" stroke-width="12" opacity=".7"/>', 6.8, 3) }; };
  R.wizard_galaxyveil = function () { return { mot: ['drift'],
    back: glow(0, -20, 74, '#7a4ad8', .14, 3.4) + spinr(0, -4, 22, '<ellipse rx="62" ry="10" fill="none" stroke="#ff7ad0" stroke-width="3" stroke-dasharray="20 14" opacity=".6"/><ellipse rx="44" ry="7" fill="none" stroke="#5ac8ff" stroke-width="2.4" stroke-dasharray="12 12" opacity=".6"/>'),
    front: orbit(0, -4, 64, 12, 10, 3, function (i) { return dot(5 - i, ['#ff9a5a', '#5ac8ff', '#d9a0ff'][i]); }) + orbit(0, -26, 36, 8, 5, 3, function () { return star(3.4, '#fff'); }) + fall(0, -96, 58, '#e8d8ff', 6, 4.8, 'star', 96) + rings(0, 0, 70, 13, '#c9b6ff', 3, 3.6, 2) + spk(6, -66, 66, -56, -4, '#fff', 0, 2.4) + ev(glow(0, -20, 90, '#ff7ad0', .22, 1), 9, 2) + ev(rings(0, 0, 94, 17, '#fff', 2, 1.3, 2.4), 7, 1) }; };
  R.wizard_cosmosstaff = function () { return { mot: ['beat'],
    back: glow(0, -80, 30, '#7a4ad8', .26, 2.2) + spinr(0, -80, 7, '<ellipse rx="26" ry="6" fill="none" stroke="#c9b6ff" stroke-width="1.8" stroke-dasharray="10 6"/>'),
    front: orbit(0, -80, 22, 6, 2.6, 3, function (i) { return dot(2.2, ['#ff9a5a', '#5ac8ff', '#fff'][i]); }) + spinr(0, -80, 5, '<path d="M-12 0Q0 -12 12 0" stroke="#ff7ad0" stroke-width="2.4" fill="none"/><path d="M12 0Q0 12 -12 0" stroke="#5ac8ff" stroke-width="2.4" fill="none"/>', true) + tw(0, -96, .7, '#fff', 0, 2) + tw(-20, -86, .5, '#ffe08a', .7, 2.4) + tw(20, -74, .5, '#ffe08a', 1.4, 2.4) + fall(0, -100, 24, '#e8d8ff', 4, 3.4, 'star', 60) + emb(0, -66, 12, '#c9b6ff', 5, 2.4, -34) + glint(-10, -92, 10, -68, '#fff', .6, 3) + ev(rays(14, 20, 50, '#ffe08a', .8).replace('<path', '<path transform="translate(0 -80)"'), 6.6, 2) }; };
  R.wizard_twinhalo = function () { return { mot: ['halo'],
    back: glow(0, -52, 40, '#fff3c4', .16, 2.8),
    front: rings(0, -46, 28, 7, '#fff3c4', 2, 2.6, 2) + rings(0, -58, 20, 5, PUR, 2, 2.2, 1.6, .3) + orbit(0, -46, 30, 7, 5, 3, function () { return dot(1.8, '#fff'); }) + orbit(0, -58, 22, 5, 3.6, 2, function () { return dot(1.6, PUR); }, 0) + tw(0, -72, .8, '#ffe08a', 0, 2) + tw(-26, -50, .5, '#fff', .8, 2.4) + tw(26, -54, .5, '#fff', 1.6, 2.4) + emb(0, -50, 22, '#fff3b0', 5, 2.4, -26) + ev(glow(0, -52, 44, '#fff', .45, 1), 7.5, 2) }; };
  /* --- engineer --- */
  R.engineer_hudvisor = function () { return { mot: ['breath'],
    back: glow(0, 2, 32, CY, .12, 2.4),
    front: scan(-26, 26, -2, 12, '#fff', 2.4, 2, 0) + glow(-28, -54, 7, '#ff5a6a', .7, 1.2) + glow(28, -54, 7, CY, .7, 1.2, .6) + glint(-26, 0, 26, 0, '#fff', .4, 3.2) + tw(-16, 2, .45, '#fff', 0, 1.8) + tw(14, 4, .45, '#fff', 1, 1.8) + emb(0, -6, 20, CY, 4, 2.2, -24) + ev('<path d="M-20 0H-4M2 -2H18M6 4H20" stroke="#fff" stroke-width="3"/>', 3.4, 3) + rings(0, 2, 30, 8, CY, 2, 3, 1.6) }; };
  R.engineer_dronepair = function () {
    var drone = function (c) { return '<circle r="8" fill="#9aa7b2" stroke="#ffd86b" stroke-width="2"/><circle r="3" fill="' + c + '"/><g class="cz-spin" style="animation-duration:.22s"><path d="M-16 -9H16" stroke="#cfd8de" stroke-width="3" stroke-linecap="round"/></g><path d="M0 8V16" stroke="#9aa7b2" stroke-width="2"/>'; };
    return { replace: true, mot: ['breath'],
      back: glow(0, 100, 76, CY, .07, 3),
      front: orbit(0, 100, 64, 26, 9, 1, function () { return glow(0, 0, 8, CY, .4, 1) + drone(CY); }) + orbit(0, 100, 64, 26, 9, 1, function () { return glow(0, 0, 8, '#ff5a6a', .4, 1.3) + drone('#ff5a6a'); }, 0).replace('begin="0.00s"', 'begin="-4.5s"') + emb(0, 108, 66, '#cfd8de', 6, 2.4, -22) + tw(-60, 90, .5, '#fff', .3, 2.4) + tw(60, 82, .5, '#fff', 1.2, 2.4) + ev('<path d="M-60 100L60 100" stroke="' + CY + '" stroke-width="2" opacity=".8"/>', 6, 2) }; };
  R.engineer_arccore = function () { return { mot: ['beat'],
    back: glow(0, 128, 26, CY, .34, 1.4),
    front: spinr(0, 128, 6, rays(10, 16, 23, '#ffd86b', .95)) + spinr(0, 128, 10, '<circle r="11" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="5 4"/>', true) + rings(0, 128, 14, 14, CY, 3, 1.8, 2) + bolt(0, 128, 40, 22, '#bff6ff', 0, 1.8, 1.8) + bolt(0, 128, -50, 20, '#bff6ff', .6, 2.3, 1.8) + bolt(0, 128, 170, 18, '#bff6ff', 1.2, 2.9, 1.6) + tw(0, 128, .7, '#fff', 0, 1.4) + emb(0, 116, 12, CY, 4, 1.8, -26) + ev('<circle cx="0" cy="128" r="30" fill="#bff6ff" opacity=".6"/>', 5, 1) }; };
  R.engineer_gearhalo = function () { return { mot: ['pulse'],
    back: glow(0, -10, 72, CY, .1, 3) + spinr(0, -6, 18, '<ellipse rx="66" ry="11" fill="none" stroke="#ffd86b" stroke-width="3" stroke-dasharray="14 9" opacity=".85"/>') + spinr(0, -6, 11, '<ellipse rx="44" ry="7" fill="none" stroke="' + CY + '" stroke-width="2.4" stroke-dasharray="8 6"/>', true),
    front: orbit(0, -6, 66, 11, 8, 4, function (i) { return '<circle r="6" fill="#ffd86b" stroke="#8a5a0a" stroke-width="1.4"/><g class="cz-spin" style="animation-duration:' + (2 + i) + 's"><path d="M-9 0H9M0 -9V9" stroke="#8a5a0a" stroke-width="2.2"/></g>'; }) + emb(0, 0, 60, '#ffb347', 8, 2, -40) + bolt(-60, -4, -20, 26, '#bff6ff', .3, 2.4, 2) + bolt(60, -4, 20, 26, '#bff6ff', 1.2, 2.9, 2) + tw(0, -22, .6, '#fff', .5, 2.2) + rings(0, 0, 80, 14, '#ffd86b', 2, 1.8, 2) + ev(glow(0, -10, 84, '#fff3b0', .4, 1), 8, 2) }; };
  R.engineer_plasmaspanner = function () { return { mot: ['tilt@0,20@3.2'],
    back: glow(0, -88, 22, CY, .36, 1.2) + glow(0, -88, 34, '#7a6aff', .14, 2),
    front: bolt(0, -88, -70, 28, '#bff6ff', 0, 1.6, 2.2) + bolt(0, -88, 70, 28, '#bff6ff', .5, 2, 2.2) + bolt(0, -92, 0, 26, '#fff', 1, 2.5, 2.4) + bolt(0, -88, -120, 20, CY, 1.4, 3, 1.8) + emb(0, -92, 12, CY, 6, 1.6, -34) + rings(0, -88, 14, 14, CY, 3, 1.8, 2) + glint(0, 18, 0, -62, '#fff', .2, 2.6) + tw(0, -96, .7, '#fff', .3, 1.6) + ev(rays(12, 12, 44, '#bff6ff', .9).replace('<path', '<path transform="translate(0 -88)"'), 5.4, 3) }; };
  R.engineer_mechcrest = function () { return { mot: ['breath'],
    back: glow(0, -64, 40, CY, .12, 2.6),
    front: glow(-30, -66, 7, '#ff5a6a', .8, 1.1) + glow(-14, -80, 7, CY, .8, 1.3, .3) + glow(0, -86, 8, '#ffd86b', .9, 1.5, .6) + glow(14, -80, 7, CY, .8, 1.3, .9) + glow(30, -66, 7, '#ff5a6a', .8, 1.1, .2) + rings(0, -60, 36, 14, CY, 3, 2.6, 1.8) + scan(-30, 30, -80, -30, '#fff', 3.2, 1.8, 0) + tw(0, -92, .6, '#fff', .3, 1.8) + emb(0, -70, 28, '#cfd8de', 5, 2.4, -26) + ev('<path d="M-26 -22-30 -64M-14 -30-14 -78M0 -34 0 -84M14 -30 14 -78M26 -22 30 -64" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"/>', 4.8, 2) }; };
  /* --- striker --- */
  R.striker_flamebrow = function () { return { mot: ['tilt'],
    back: glow(-48, -8, 36, '#ff7a2c', .2, 1.6),
    front: fl(-42, -8, .7, FIRE1, FIRE2, 0, -80) + fl(-54, -12, .75, FIRE1, FIRE2, .15, -86) + fl(-64, -18, .7, FIRE1, FIRE2, .3, -92) + fl(-36, -4, .5, '#ff9a3d', '#fff0a0', .4, -70) + emb(-56, -14, 14, '#ffb347', 6, 1.6, -30) + glint(-26, -4, 26, -4, '#fff', .3, 3) + tw(0, -8, .5, '#ffd86b', 0, 2) + ev(glow(-50, -10, 40, '#fff0a0', .5, 1), 6, 2) }; };
  R.striker_chiplumes = function () { return { mot: ['undul'],
    back: glow(0, 150, 66, '#ff7a2c', .18, 1.6),
    front: fl(-46, 190, 1.1, FIRE1, FIRE2, 0) + fl(-24, 204, 1.2, FIRE1, FIRE2, .2) + fl(0, 206, 1.3, '#ff9a3d', '#fff0a0', .1) + fl(24, 204, 1.2, FIRE1, FIRE2, .3) + fl(46, 190, 1.1, FIRE1, FIRE2, .15) + fl(-52, 140, .8, FIRE1, FIRE2, .4) + fl(52, 140, .8, FIRE1, FIRE2, .25) + emb(0, 110, 54, '#ffb347', 9, 2.2, -46) + smoke(0, 96, '#7a4a3a', 3, 3.4, .3) + ev(glow(0, 150, 80, '#ffe08a', .4, 1), 6, 1) + spk(4, -50, 50, 100, 200, '#ffd86b', 0, 2) }; };
  R.striker_emberobi = function () { return { mot: ['sway@0,146@3.4'],
    back: glow(0, 150, 36, '#ff7a2c', .2, 1.8),
    front: fl(36, 168, .6, FIRE1, FIRE2, 0) + fl(44, 176, .5, FIRE1, FIRE2, .2) + fl(-10, 148, .45, '#ff9a3d', '#fff0a0', .1) + emb(36, 160, 18, '#ffb347', 6, 1.8, -34) + glint(-28, 146, 28, 152, '#fff', 0, 3) + tw(0, 148, .65, '#fff', .6, 2.2) + rings(0, 148, 14, 8, '#ffd86b', 2, 2.4, 1.8) + ev('<rect x="-28" y="142" width="56" height="13" rx="3" fill="#fff" opacity=".6"/>', 6.8, 1) }; };
  R.striker_fireaura = function () { return { mot: ['pulse'],
    back: glow(0, -20, 70, '#ff7a2c', .16, 1.8) + rings(0, 0, 68, 12, '#ff4a1a', 3, 2.2, 3) + smoke(0, -20, '#4a2a22', 5, 3.4, .35),
    front: [-60, -40, -20, 0, 20, 40, 60].map(function (x, i) { return fl(x, 2, .8 + (i % 3) * .15, FIRE1, FIRE2, i * .13); }).join('') + emb(0, 2, 62, '#ffb347', 10, 1.8, -64) + rings(0, 0, 44, 7, '#ffd86b', 2, 1.6, 2, .4) + orbit(0, -2, 62, 11, 5, 3, function () { return fl(0, 4, .45, FIRE1, FIRE2, 0); }) + ev(rings(0, 0, 90, 16, '#ffe08a', 3, 1.1, 3), 6.5, 1) + ev(glow(0, -30, 90, '#fff0a0', .35, 1), 6.5, 1) + spk(4, -60, 60, -60, -10, '#ffd86b', 0, 1.8) }; };
  R.striker_dragonfist = function () { return { mot: ['breath'],
    back: glow(0, 0, 26, JADE, .32, 1.6),
    front: rings(0, 0, 16, 16, '#b6ffe8', 3, 1.8, 2) + orbit(0, 0, 22, 22, 3.2, 3, function (i) { return dot(2 - i * .3, '#b6ffe8'); }) + bolt(0, 0, -50, 22, '#b6ffe8', 0, 2, 2) + bolt(0, 0, 60, 20, '#fff', .8, 2.6, 2) + emb(0, -12, 12, JADE, 6, 1.6, -30) + glint(-10, -8, 10, 8, '#fff', .3, 2.6) + tw(10, -14, .6, '#fff', .6, 1.8) + ev(glow(0, 0, 34, '#b6ffe8', .6, 1), 5.6, 2) + fl(0, -10, .6, JADE, '#e8fff6', 0) }; };
  R.striker_dragonmask = function () { return { mot: ['nod@0,-30@6'],
    back: glow(0, -46, 34, JADE, .2, 2.4),
    front: glow(-8, -44, 6, '#fff', .8, 1.4) + glow(8, -44, 6, '#fff', .8, 1.4, .3) + smoke(-4, -36, '#b6ffe8', 3, 2.6, .5) + smoke(4, -36, '#b6ffe8', 3, 2.6, .5) + tw(-14, -70, .6, '#ffd86b', 0, 2) + tw(14, -70, .6, '#ffd86b', .9, 2) + glint(-20, -30, 20, -48, '#fff', .5, 3) + emb(0, -52, 22, '#b6ffe8', 5, 2.2, -30) + rings(0, -44, 26, 10, '#b6ffe8', 2, 2.8, 1.6) + ev(glow(0, -46, 40, '#fff', .45, 1), 7, 2) }; };

  Cos.R = R;
})(window);
