/* Critical-hit cutscenes for duels: ~4 s, one unique scene per class for a critical STRIKE and another for a critical HEAL.
 *   HubCut.play({ stage, side, A:{cls,tier,cos,name}, B:{...}, kind:'attack'|'heal', amount })
 * The scene is an overlay (pointer-events:none) so answering is never blocked. It draws its own big copies of the two fighters,
 * so the real ones are hidden while it runs. Positions live in a fixed 1000 x 500 "world" that is letterboxed inside the stage.
 * Timeline = per-element animation-delay; one clock per scene (TOTAL seconds). Skipped for reduced motion or when switched off. */
(function (w) {
  'use strict';
  var TOTAL = 4.2, busy = false;
  function on() { try { return localStorage.getItem('hub.cuts') !== '0' && !(w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e) { return true; } }
  function R(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }   // deterministic "random"

  /* ---------- svg building blocks (actor stands at x=210, target at x=790, ground y=470) ---------- */
  function dl(d, dur) { return 'animation-delay:' + d + 's;' + (dur ? 'animation-duration:' + dur + 's;' : ''); }
  function ring(x, y, rx, ry, c, d, dur, sw) { return '<ellipse class="dc-burst" cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '" fill="none" stroke="' + c + '" stroke-width="' + (sw || 6) + '" style="' + dl(d, dur || .7) + '"/>'; }
  function flash(c, d, dur, op) { return '<rect class="dc-flash" x="-50" y="-50" width="1100" height="600" fill="' + c + '" style="' + dl(d, dur || .35) + '--op:' + (op || .8) + '"/>'; }
  function slash(x1, y1, x2, y2, c, sw, d, bow) {
    var mx = (x1 + x2) / 2 + (bow || 0), my = (y1 + y2) / 2 - (bow || 0), p = 'M' + x1 + ' ' + y1 + 'Q' + mx + ' ' + my + ' ' + x2 + ' ' + y2;
    return '<path class="dc-slash" pathLength="1" d="' + p + '" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round" style="' + dl(d) + '"/><path class="dc-slash" pathLength="1" d="' + p + '" fill="none" stroke="#fff" stroke-width="' + sw * .4 + '" stroke-linecap="round" style="' + dl(d) + '"/>';
  }
  function spray(n, x, y, spread, c, d, size, up, dur) {
    var o = ''; for (var i = 0; i < n; i++) {
      var a = R(i + d * 7) * 6.283, s = spread * (.4 + R(i + 3) * .8), dx = Math.cos(a) * s, dy = (up ? -Math.abs(Math.sin(a)) * s * 1.2 : Math.sin(a) * s);
      o += '<circle class="dc-spray" cx="' + x + '" cy="' + y + '" r="' + (size * (.5 + R(i + 9))).toFixed(1) + '" fill="' + c + '" style="' + dl((d + R(i) * .12).toFixed(2), dur || .9) + '--dx:' + dx.toFixed(0) + 'px;--dy:' + dy.toFixed(0) + 'px"/>';
    } return o;
  }
  function gather(n, x, y, spread, c, d, dur, size) {
    var o = ''; for (var i = 0; i < n; i++) { var a = R(i + 31) * 6.283, s = spread * (.6 + R(i + 5) * .6); o += '<circle class="dc-gather" cx="' + x + '" cy="' + y + '" r="' + (size || 5) + '" fill="' + c + '" style="' + dl((d + R(i) * (dur * .6)).toFixed(2), dur * .5) + '--dx:' + (Math.cos(a) * s).toFixed(0) + 'px;--dy:' + (Math.sin(a) * s).toFixed(0) + 'px"/>'; } return o;
  }
  function glow(x, y, r, c, d, dur, op) { return '<circle class="dc-glow" cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c + '" style="' + dl(d, dur) + '--op:' + (op || .55) + '"/>'; }
  function streaks(x1, x2, y0, n, c, d) { var o = ''; for (var i = 0; i < n; i++) o += '<rect class="dc-streak" x="' + (x1 + R(i) * 40) + '" y="' + (y0 + (i - n / 2) * 16 + R(i + 4) * 6) + '" width="' + (x2 - x1 - R(i + 2) * 120) + '" height="4" rx="2" fill="' + c + '" style="' + dl((d + i * .015).toFixed(3)) + '"/>'; return o; }
  function rect(x, y, wd, h, c, d, cls, extra) { return '<rect class="' + cls + '" x="' + x + '" y="' + y + '" width="' + wd + '" height="' + h + '" fill="' + c + '" style="' + dl(d) + (extra || '') + '"/>'; }
  function leaf(x, y, c, d, dur, i) { return '<g transform="translate(' + x + ' ' + y + ')"><ellipse class="dc-spiral" rx="11" ry="5" fill="' + c + '" style="' + dl(d, dur) + '--r:' + (30 + R(i) * 70).toFixed(0) + 'px;--s:' + (i % 2 ? 1 : -1) + '" transform="rotate(' + (i * 37 % 180) + ')"/></g>'; }
  function plus(x, y, c, d, i) { return '<g transform="translate(' + x + ' ' + y + ')"><path class="dc-rise" d="M-4 -12h8v8h8v8h-8v8h-8v-8h-8v-8h8z" fill="' + c + '" style="' + dl(d, 1.6) + '--ry:' + (-90 - R(i) * 70).toFixed(0) + 'px"/></g>'; }
  function star(r, c) { return '<path d="M0 ' + -r + ' ' + r * .28 + ' ' + -r * .28 + ' ' + r + ' 0 ' + r * .28 + ' ' + r * .28 + ' 0 ' + r + ' ' + -r * .28 + ' ' + r * .28 + ' ' + -r + ' 0 ' + -r * .28 + ' ' + -r * .28 + 'Z" fill="' + c + '"/>'; }
  function burst(x, y, r, c, d, rot) { var p = ''; for (var i = 0; i < 10; i++) { var a = i / 10 * 6.283, r2 = i % 2 ? r * .45 : r; p += (i ? 'L' : 'M') + (Math.cos(a) * r2).toFixed(1) + ' ' + (Math.sin(a) * r2).toFixed(1); } return '<g transform="translate(' + x + ' ' + y + ') rotate(' + (rot || 0) + ')"><path class="dc-pop" d="' + p + 'Z" fill="' + c + '" stroke="#fff" stroke-width="3" style="' + dl(d, .28) + '"/></g>'; }
  function arrow(x, y, ang, c, len) { return '<g transform="translate(' + x + ' ' + y + ') rotate(' + ang + ')"><rect x="' + -len + '" y="-2" width="' + len + '" height="4" rx="2" fill="' + c + '"/><path d="M0 -8L18 0L0 8Z" fill="#fff"/><path d="M' + -len + ' 0l-10 -8v16z" fill="' + c + '"/></g>'; }

  /* ---------- scenes: [svg, actorPoses, targetPoses, title, subtitle, numberTime] ---------- */
  var ATK = {
    warrior: function () { return {
      title: 'CRITICAL STRIKE', move: 'Cleaving Slash', hit: 1.85,
      svg: glow(210, 330, 130, '#ff6a2a', .3, 1.2) + gather(14, 210, 330, 190, '#ffb347', .3, 1.1, 6) + ring(210, 470, 150, 24, '#ff8a3d', .5, 1, 5) + ring(210, 470, 110, 18, '#ffd54a', .9, .8, 4) +
        streaks(250, 760, 330, 9, '#fff', 1.5) + flash('#fff', 1.8, .22, .9) + slash(690, 190, 900, 440, '#ff8a3d', 26, 1.85, 30) + slash(900, 190, 690, 440, '#ffd54a', 22, 2, -30) + ring(790, 450, 190, 38, '#ffb347', 1.9, .8, 8) + ring(790, 450, 120, 24, '#fff', 1.95, .6, 5) +
        '<polyline class="dc-slash" pathLength="1" points="790,470 740,486 690,478 640,492" fill="none" stroke="#2a1a10" stroke-width="5" style="' + dl(1.9) + '"/><polyline class="dc-slash" pathLength="1" points="790,470 840,488 890,480 944,494" fill="none" stroke="#2a1a10" stroke-width="5" style="' + dl(1.9) + '"/>' + spray(14, 790, 450, 170, '#8a6a4a', 1.9, 9, true, 1.1) + spray(16, 790, 340, 150, '#ffd54a', 1.9, 6, false, .8),
      A: [[0, 'idle'], [1.15, 'win'], [1.8, 'attack'], [3.0, 'idle']], B: [[0, 'idle'], [1.88, 'hit'], [3.3, 'idle']], ac: 'dca-w', bc: 'dcb-knock' }; },
    archer: function () { return {
      title: 'CRITICAL STRIKE', move: 'Skyfall Volley', hit: 2.1,
      svg: glow(250, 310, 80, '#7bd07a', .3, 1.1, .45) + gather(10, 255, 305, 130, '#c8ff8a', .3, 1, 5) + '<g style="' + dl(.35) + '" class="dc-in">' + arrow(300, 305, 0, '#c8ff8a', 120) + '</g>' +
        '<g class="dc-up" style="' + dl(1.3) + '">' + arrow(300, 305, -62, '#fff', 70) + '</g>' + flash('#fff', 1.7, .2, .5) +
        (function () { var o = ''; for (var i = 0; i < 14; i++) { var x = 650 + R(i) * 240, d = (1.75 + i * .06).toFixed(2); o += '<g transform="translate(' + x.toFixed(0) + ' 0)"><g class="dc-drop" style="' + dl(d) + '--ty:' + (400 + R(i + 6) * 60).toFixed(0) + 'px">' + arrow(0, 0, 90, i % 3 ? '#c8ff8a' : '#ffd54a', 70) + '</g></g>' + '<g class="dc-pop" style="' + dl((+d + .3).toFixed(2), .3) + '"><circle cx="' + x.toFixed(0) + '" cy="' + (440 + R(i) * 40).toFixed(0) + '" r="14" fill="#fff" fill-opacity=".8"/></g>'; } return o; })() +
        ring(790, 450, 200, 40, '#c8ff8a', 2.6, .9, 6) + flash('#c8ff8a', 2.6, .3, .6) + spray(14, 790, 430, 170, '#c8ff8a', 2.6, 6, true, 1),
      A: [[0, 'idle'], [1.2, 'attack'], [1.6, 'idle']], B: [[0, 'idle'], [2.1, 'hit'], [3.4, 'idle']], ac: 'dca-a', bc: 'dcb-jitter' }; },
    wizard: function () { return {
      title: 'CRITICAL STRIKE', move: 'Meteor Fall', hit: 2.05,
      svg: rect(-50, -50, 1100, 600, '#1a0a3a', .2, 'dc-dim', '--op:.5;') + '<g transform="translate(210 470)"><g class="dc-popin" style="' + dl(.3) + '"><g class="dc-spin" style="animation-duration:4s"><ellipse rx="150" ry="30" fill="none" stroke="#b080ff" stroke-width="4"/><ellipse rx="110" ry="22" fill="none" stroke="#ffd54a" stroke-width="3" stroke-dasharray="10 8"/><path d="M-110 0L0 -22L110 0L0 22Z" fill="none" stroke="#d8b0ff" stroke-width="2.5"/></g></g></g>' +
        glow(250, 300, 70, '#b080ff', .5, 1, .5) + gather(14, 250, 300, 170, '#d8b0ff', .4, 1, 5) +
        '<g class="dc-meteor" style="' + dl(1.3) + '"><g transform="rotate(-24)"><path d="M0 0L-330 0L0 -26Z M0 0L-330 0L0 26Z" fill="#ff7a2f" fill-opacity=".55"/><circle r="40" fill="#ffd54a"/><circle r="28" fill="#fff"/><circle cx="-22" cy="-6" r="22" fill="#ff7a2f" fill-opacity=".8"/></g></g>' +
        flash('#fff', 2.0, .35, 1) + '<circle class="dc-boom" cx="790" cy="400" r="120" fill="#ff9a3d" style="' + dl(2.02, .9) + '"/><circle class="dc-boom" cx="790" cy="400" r="80" fill="#ffd54a" style="' + dl(2.05, .7) + '"/>' + ring(790, 450, 260, 50, '#ffb347', 2.05, .9, 8) + ring(790, 450, 170, 34, '#fff', 2.15, .8, 5) + ring(790, 450, 330, 64, '#ff7a2f', 2.25, 1, 5) +
        spray(22, 790, 400, 230, '#ffb347', 2.05, 8, true, 1.3) + spray(10, 790, 380, 120, '#4a3a5a', 2.1, 18, true, 1.6),
      A: [[0, 'idle'], [1.15, 'attack'], [1.9, 'idle']], B: [[0, 'idle'], [2.05, 'hit'], [3.5, 'idle']], ac: 'dca-wz', bc: 'dcb-knock' }; },
    engineer: function () { return {
      title: 'CRITICAL STRIKE', move: 'Overclocked Railgun', hit: 1.95,
      svg: rect(-50, -50, 1100, 600, '#06182a', .2, 'dc-dim', '--op:.45;') + '<g transform="translate(790 320)"><g class="dc-in" style="' + dl(.35) + '"><g class="dc-spin" style="animation-duration:3s"><circle r="78" fill="none" stroke="#5ae3ff" stroke-width="4" stroke-dasharray="26 14"/></g><circle r="50" fill="none" stroke="#9af0ff" stroke-width="3"/><path d="M-110 0H-30M30 0H110M0 -110V-30M0 30V110" stroke="#9af0ff" stroke-width="3"/></g></g>' +
        ring(262, 308, 110, 110, '#5ae3ff', .5, .8, 4) + ring(262, 308, 80, 80, '#9af0ff', .8, .7, 4) + ring(262, 308, 50, 50, '#fff', 1.1, .6, 4) + glow(262, 308, 34, '#5ae3ff', 1.0, .8, .8) +
        '<g class="dc-beam" style="' + dl(1.55) + '"><rect x="262" y="286" width="560" height="44" rx="22" fill="#5ae3ff" fill-opacity=".55"/><rect x="262" y="298" width="560" height="20" rx="10" fill="#fff"/></g>' + flash('#9af0ff', 1.55, .25, .5) + glow(270, 308, 60, '#fff', 1.55, .4, .9) +
        flash('#fff', 1.95, .25, .9) + ring(790, 380, 140, 140, '#9af0ff', 1.95, .8, 7) + ring(790, 380, 220, 220, '#5ae3ff', 2.05, .9, 4) +
        (function () { var o = ''; for (var i = 0; i < 10; i++) { var a = i / 10 * 6.283; o += '<path class="dc-spray" d="M790 380m0 -16l14 8v16l-14 8l-14 -8v-16z" fill="#9af0ff" style="' + dl(1.95, 1) + '--dx:' + (Math.cos(a) * 200).toFixed(0) + 'px;--dy:' + (Math.sin(a) * 160).toFixed(0) + 'px"/>'; } return o; })() +
        bolt(790, 380, 0) + bolt(790, 380, 120) + bolt(790, 380, 240) + '<g class="dc-glitch" style="' + dl(2) + '">' + rect(700, 300, 180, 8, '#9af0ff', 0, 'dc-flick') + rect(720, 360, 150, 6, '#fff', 0, 'dc-flick') + rect(690, 420, 190, 8, '#5ae3ff', 0, 'dc-flick') + '</g>',
      A: [[0, 'idle'], [1.5, 'attack'], [2.2, 'idle']], B: [[0, 'idle'], [1.95, 'hit'], [3.4, 'idle']], ac: 'dca-e', bc: 'dcb-jitter' }; },
    striker: function () { return {
      title: 'CRITICAL STRIKE', move: 'Hundred-Fist Barrage', hit: 1.5,
      svg: '<g class="dc-in" style="' + dl(.9) + '">' + (function () { var o = ''; for (var i = 0; i < 28; i++) { var a = i / 28 * 6.283; o += '<path d="M790 330L' + (790 + Math.cos(a) * 900).toFixed(0) + ' ' + (330 + Math.sin(a) * 900).toFixed(0) + '" stroke="#fff" stroke-opacity="' + (.12 + R(i) * .2).toFixed(2) + '" stroke-width="' + (2 + R(i + 3) * 6).toFixed(1) + '"/>'; } return o; })() + '</g>' +
        glow(210, 320, 120, '#ffb347', .3, 1, .4) + gather(12, 210, 320, 170, '#ffd54a', .3, .8, 5) + streaks(250, 740, 330, 8, '#fff', 1.15) +
        (function () { var o = ''; for (var i = 0; i < 14; i++) { var d = (1.45 + i * .085).toFixed(2), x = 740 + R(i) * 100, y = 240 + R(i + 8) * 170; o += '<g class="dc-fist" style="' + dl(d) + '"><circle cx="' + (x - 130).toFixed(0) + '" cy="' + y.toFixed(0) + '" r="24" fill="#d4371e"/><circle cx="' + (x - 130).toFixed(0) + '" cy="' + y.toFixed(0) + '" r="14" fill="#ffd54a" fill-opacity=".8"/><rect x="' + (x - 260).toFixed(0) + '" y="' + (y - 7).toFixed(0) + '" width="130" height="14" rx="7" fill="#fff" fill-opacity=".5"/></g>' + burst(x, y, 34 + R(i + 2) * 26, i % 2 ? '#ffd54a' : '#ff8a3d', (+d + .12).toFixed(2), i * 31) + ring(x, y, 40, 40, '#fff', (+d + .12).toFixed(2), .4, 3); } return o; })() +
        flash('#fff', 2.75, .3, 1) + '<g class="dc-boom" style="' + dl(2.78, 1) + '"><circle cx="790" cy="340" r="130" fill="#ffd54a" fill-opacity=".7"/></g>' + ring(790, 450, 280, 56, '#fff', 2.78, .9, 9) + ring(790, 450, 200, 40, '#ffd54a', 2.9, .9, 6) + spray(22, 790, 340, 260, '#ffd54a', 2.78, 8, false, 1.2),
      A: [[0, 'idle'], [1.1, 'attack'], [1.3, 'win'], [1.5, 'attack'], [1.7, 'idle'], [1.8, 'attack'], [2.0, 'idle'], [2.1, 'attack'], [2.3, 'idle'], [2.4, 'attack'], [2.6, 'idle'], [2.7, 'attack'], [3.1, 'idle']], B: [[0, 'idle'], [1.5, 'hit'], [3.5, 'idle']], ac: 'dca-s', bc: 'dcb-flurry' }; }
  };
  function bolt(x, y, rot) { return '<g transform="translate(' + x + ' ' + y + ') rotate(' + rot + ')"><polyline class="dc-bolt" points="0,0 22,-34 -12,-62 20,-100 -8,-130 0,-170" fill="none" stroke="#dffaff" stroke-width="5" stroke-linejoin="round" style="' + dl(2 + rot / 1000) + '"/></g>'; }

  var HEAL = {
    warrior: function () { return {
      title: 'CRITICAL HEAL', move: 'Rallying Cry', hit: 1.6,
      svg: (function () { var o = ''; for (var i = 0; i < 5; i++) o += '<rect class="dc-pillar" x="' + (140 + i * 35) + '" y="0" width="22" height="470" fill="url(#dcg1)" style="' + dl(.4 + i * .12) + '"/>'; return o; })() +
        '<defs><linearGradient id="dcg1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffd54a" stop-opacity=".9"/><stop offset="1" stop-color="#ff6a4a" stop-opacity="0"/></linearGradient></defs>' +
        ring(210, 470, 150, 28, '#ffd54a', .5, 1, 6) + ring(210, 470, 150, 28, '#ff8a3d', 1.0, 1, 5) + ring(210, 470, 150, 28, '#fff', 1.5, 1, 4) + glow(210, 330, 150, '#ffb347', 1.4, 1.2, .35) +
        '<circle class="dc-shield" cx="210" cy="320" r="170" fill="#ffd54a" fill-opacity=".12" stroke="#ffd54a" stroke-width="6" style="' + dl(1.7) + '"/>' + flash('#fff3b0', 1.6, .3, .45) + plus(150, 400, '#7bffa0', 1.5, 1) + plus(270, 380, '#7bffa0', 1.65, 2) + plus(210, 420, '#7bffa0', 1.8, 3) + plus(120, 340, '#fff', 1.95, 4) + plus(300, 330, '#fff', 2.1, 5) + spray(14, 210, 400, 140, '#ffd54a', 1.6, 5, true, 1.4),
      A: [[0, 'idle'], [.9, 'win'], [3.4, 'idle']], B: null, ac: 'dca-hw' }; },
    archer: function () { return {
      title: 'CRITICAL HEAL', move: 'Forest’s Blessing', hit: 1.9,
      svg: '<polygon class="dc-in" points="150,0 270,0 330,470 90,470" fill="#e8ffb0" fill-opacity=".22" style="' + dl(.4) + '"/>' + (function () { var o = ''; for (var i = 0; i < 16; i++) o += leaf(210, 440 - R(i) * 40, i % 3 ? '#7bd07a' : '#c8ff8a', (.5 + i * .09).toFixed(2), 2.4, i); return o; })() +
        (function () { var o = ''; for (var i = 0; i < 8; i++) { var a = i / 8 * 6.283; o += '<ellipse class="dc-petal" cx="' + (210 + Math.cos(a) * 70).toFixed(0) + '" cy="' + (466 + Math.sin(a) * 14).toFixed(0) + '" rx="12" ry="22" fill="' + (i % 2 ? '#ff9ac8' : '#fff') + '" transform="rotate(' + (a * 57.3 + 90).toFixed(0) + ' ' + (210 + Math.cos(a) * 70).toFixed(0) + ' ' + (466 + Math.sin(a) * 14).toFixed(0) + ')" style="' + dl(1.4 + i * .1) + '"/>'; } return o; })() +
        ring(210, 470, 130, 24, '#7bd07a', 1.4, 1, 5) + glow(210, 320, 130, '#c8ff8a', 1.5, 1.1, .35) + flash('#e8ffb0', 1.9, .3, .4) + plus(150, 420, '#fff', 1.7, 1) + plus(270, 400, '#7bffa0', 1.85, 2) + plus(210, 440, '#fff', 2.0, 3) + spray(16, 210, 380, 150, '#fff3a0', 1.9, 4, true, 1.6),
      A: [[0, 'idle'], [1.0, 'win'], [3.4, 'idle']], B: null, ac: 'dca-ha' }; },
    wizard: function () { return {
      title: 'CRITICAL HEAL', move: 'Radiant Mending', hit: 1.9,
      svg: rect(-50, -50, 1100, 600, '#14082e', .2, 'dc-dim', '--op:.45;') + '<g transform="translate(210 470)"><g class="dc-popin" style="' + dl(.3) + '"><g class="dc-spin" style="animation-duration:5s"><ellipse rx="150" ry="30" fill="none" stroke="#ffe9a0" stroke-width="4"/><ellipse rx="110" ry="22" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="10 8"/><path d="M-110 0L0 -22L110 0L0 22Z" fill="none" stroke="#ffe9a0" stroke-width="2.5"/></g></g></g>' +
        '<defs><linearGradient id="dcg2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#ffe9a0" stop-opacity=".1"/></linearGradient></defs><rect class="dc-pillar" x="150" y="-20" width="120" height="490" fill="url(#dcg2)" style="' + dl(1.0, 2.2) + '"/>' +
        '<g transform="translate(210 300)"><path class="dc-wing" d="M0 0C-60 -90 -190 -90 -250 -20C-170 -30 -110 20 -40 40Z" fill="#fff" fill-opacity=".85" style="' + dl(1.8) + '--sx:-1"/><path class="dc-wing" d="M0 0C60 -90 190 -90 250 -20C170 -30 110 20 40 40Z" fill="#fff" fill-opacity=".85" style="' + dl(1.8) + '--sx:1"/></g>' +
        (function () { var o = ''; for (var i = 0; i < 10; i++) o += '<g transform="translate(' + (130 + R(i) * 160).toFixed(0) + ' 0)"><g class="dc-drop" style="' + dl((1 + i * .15).toFixed(2), 1.6) + '--ty:' + (330 + R(i + 3) * 130).toFixed(0) + 'px">' + star(8, i % 2 ? '#ffe9a0' : '#fff') + '</g></g>'; return o; })() +
        flash('#fff', 1.9, .35, .6) + ring(210, 340, 200, 200, '#ffe9a0', 1.9, 1, 6) + plus(150, 400, '#7bffa0', 2.0, 1) + plus(270, 380, '#7bffa0', 2.15, 2) + plus(210, 360, '#fff', 2.3, 3),
      A: [[0, 'idle'], [.9, 'win'], [3.5, 'idle']], B: null, ac: 'dca-hwz' }; },
    engineer: function () { return {
      title: 'CRITICAL HEAL', move: 'Nanite Swarm', hit: 2.0,
      svg: rect(-50, -50, 1100, 600, '#06182a', .2, 'dc-dim', '--op:.4;') + (function () { var o = ''; for (var i = 0; i < 34; i++) { var r = 70 + R(i) * 90, d = (.3 + R(i + 2) * .9).toFixed(2); o += '<g transform="translate(210 330)"><g class="dc-orbit" style="' + dl(d) + '--r:' + r.toFixed(0) + 'px;animation-duration:' + (1.2 + R(i + 6) * .8).toFixed(2) + 's,.5s"><path d="M' + r.toFixed(0) + ' -6l5 3v6l-5 3l-5 -3v-6z" fill="' + (i % 2 ? '#5ae3ff' : '#7bffa0') + '"/></g></g>'; } return o; })() +
        '<g transform="translate(210 0)"><rect class="dc-scanbar" x="-90" y="150" width="180" height="8" rx="4" fill="#9af0ff" style="' + dl(1.2) + '"/></g>' +
        '<circle class="dc-draw" cx="210" cy="330" r="150" fill="none" stroke="#7bffa0" stroke-width="7" stroke-linecap="round" pathLength="1" style="' + dl(1.0, 1.1) + '" transform="rotate(-90 210 330)"/>' + ring(210, 330, 170, 170, '#9af0ff', 2.0, .9, 6) + flash('#9af0ff', 2.0, .3, .45) + plus(150, 400, '#7bffa0', 2.0, 1) + plus(270, 380, '#7bffa0', 2.1, 2) + plus(210, 420, '#fff', 2.25, 3) + spray(12, 210, 330, 150, '#7bffa0', 2.0, 4, true, 1.2),
      A: [[0, 'idle'], [1.2, 'win'], [3.4, 'idle']], B: null, ac: 'dca-he' }; },
    striker: function () { return {
      title: 'CRITICAL HEAL', move: 'Still Water, Rising Qi', hit: 2.1,
      svg: rect(-50, -50, 1100, 600, '#0a1a3a', .2, 'dc-dim', '--op:.5;') + (function () { var o = ''; for (var i = 0; i < 5; i++) o += '<ellipse class="dc-contract" cx="210" cy="330" rx="260" ry="260" fill="none" stroke="' + (i % 2 ? '#ffd54a' : '#9af0ff') + '" stroke-width="5" style="' + dl((.3 + i * .42).toFixed(2), 1.7) + '"/>'; return o; })() +
        (function () { var o = ''; for (var i = 0; i < 14; i++) { var a = R(i + 20) * 6.283, s = 190 + R(i) * 80; o += '<circle class="dc-gather" cx="210" cy="330" r="7" fill="' + (i % 2 ? '#ffd54a' : '#fff3a0') + '" style="' + dl((.6 + i * .12).toFixed(2), 1.3) + '--dx:' + (Math.cos(a) * s).toFixed(0) + 'px;--dy:' + (Math.sin(a) * s - 60).toFixed(0) + 'px"/>'; } return o; })() +
        (function () { var o = ''; for (var i = 0; i < 8; i++) o += '<ellipse class="dc-petal" cx="210" cy="466" rx="16" ry="46" fill="' + (i % 2 ? '#ffe9a0' : '#fff') + '" transform="rotate(' + (-70 + i * 20) + ' 210 478)" style="' + dl(1.9 + i * .06) + '"/>'; return o; })() +
        glow(210, 330, 160, '#ffd54a', 1.9, 1.3, .5) + flash('#fff3a0', 2.0, .35, .6) + ring(210, 330, 230, 230, '#ffd54a', 2.1, 1, 7) + ring(210, 330, 140, 140, '#fff', 2.2, .9, 4) + plus(150, 420, '#7bffa0', 2.2, 1) + plus(270, 400, '#7bffa0', 2.3, 2) + plus(210, 440, '#fff', 2.4, 3),
      A: [[0, 'idle'], [.5, 'lose'], [1.9, 'win'], [3.6, 'idle']], B: null, ac: 'dca-hs' }; }
  };

  /* ---------- CSS ---------- */
  var CSS = [
    '.dc{position:absolute;inset:0;z-index:30;pointer-events:none;container-type:size;overflow:hidden;animation:dc-fadeall ' + TOTAL + 's linear both}',
    '.dc-vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,rgba(0,0,0,0) 38%,rgba(0,0,0,.62) 100%);opacity:0;animation:dc-vig ' + TOTAL + 's ease-in-out both}',
    '.dc-bar{position:absolute;left:0;right:0;height:11%;background:#000}.dc-bt{top:0;transform:translateY(-100%);animation:dc-bt ' + TOTAL + 's ease-in-out both}.dc-bb{bottom:0;transform:translateY(100%);animation:dc-bb ' + TOTAL + 's ease-in-out both}',
    '.dc-world{position:absolute;left:50%;top:50%;width:min(100cqw,200cqh);aspect-ratio:2/1;transform:translate(-50%,-50%)}',
    '.dc-world.dc-shk{animation:dc-shake .5s linear var(--hit,1.9s) 2}',
    '.dc-svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}.dc-svg.flip{transform:scaleX(-1)}',
    '.dc-c{position:absolute;width:30%;bottom:6%}.dc-c svg{width:100%;height:auto;display:block;overflow:visible}',
    '.dc-a{left:6%}.dc-b{right:6%}.dc.guest .dc-a{left:auto;right:6%}.dc.guest .dc-b{right:auto;left:6%}.dc.heal .dc-a{filter:drop-shadow(0 0 12px rgba(255,240,160,.8))}',
    '.dc-title{position:absolute;left:0;right:0;top:15%;text-align:center;font:900 clamp(1.1rem,6cqh,2.6rem)/1.05 system-ui,sans-serif;letter-spacing:.06em;color:#fff;text-shadow:0 3px 0 #0008,0 0 22px var(--tc,#ffc933);opacity:0;animation:dc-title ' + TOTAL + 's ease-out both}',
    '.dc-title small{display:block;font:700 .42em system-ui;letter-spacing:.2em;color:var(--tc,#ffc933);text-transform:uppercase;margin-top:.3em}',
    '.dc-num{position:absolute;top:30%;font:900 clamp(1.8rem,13cqh,5rem) system-ui;color:#fff;text-shadow:0 4px 0 #0009,0 0 26px var(--nc,#ff5a4a);opacity:0;animation:dc-num 1.9s cubic-bezier(.2,1.6,.4,1) var(--nt,2s) both}',
    '.dl-cutting .dl-f svg{visibility:hidden}',
    /* shared keyframes: every effect has its own delay */
    '.dc-svg *{transform-box:fill-box;transform-origin:center}',
    '.dc-svg .dc-burst,.dc-svg .dc-flash,.dc-svg .dc-slash,.dc-svg .dc-spray,.dc-svg .dc-gather,.dc-svg .dc-glow,.dc-svg .dc-streak,.dc-svg .dc-pop,.dc-svg .dc-boom,.dc-svg .dc-in,.dc-svg .dc-dim,.dc-svg .dc-up,.dc-svg .dc-drop,.dc-svg .dc-meteor,.dc-svg .dc-beam,.dc-svg .dc-bolt,.dc-svg .dc-fist,.dc-svg .dc-flick,.dc-svg .dc-spiral,.dc-svg .dc-rise,.dc-svg .dc-pillar,.dc-svg .dc-shield,.dc-svg .dc-petal,.dc-svg .dc-wing,.dc-svg .dc-orbit,.dc-svg .dc-scanbar,.dc-svg .dc-draw,.dc-svg .dc-contract,.dc-svg .dc-popin,.dc-svg .dc-glitch{opacity:0;animation-fill-mode:both;animation-timing-function:ease-out}',
    '.dc-burst{animation:dc-burst .7s}.dc-flash{animation:dc-flash .35s;transform-box:view-box;transform-origin:0 0}.dc-slash{stroke-dasharray:1;animation:dc-slash .45s}',
    '.dc-spray{animation:dc-spray .9s}.dc-gather{animation:dc-gather .55s}.dc-glow{animation:dc-glowa 1.2s}.dc-streak{animation:dc-streak .3s}.dc-pop{animation:dc-pop .3s}.dc-boom{animation:dc-boom .9s}',
    '.dc-in{animation:dc-in .4s}.dc-dim{animation:dc-dim 3.4s linear;transform-box:view-box;transform-origin:0 0}.dc-up{animation:dc-upa .45s ease-in}.dc-drop{animation:dc-drop .38s ease-in}.dc-meteor{animation:dc-meteor .72s ease-in}',
    '.dc-beam{animation:dc-beam .55s;transform-origin:0 50%}.dc-bolt{animation:dc-bolt .6s steps(1)}.dc-fist{animation:dc-fist .2s ease-out}.dc-flick{animation:dc-flick .9s steps(1)}',
    '.dc-spiral{animation:dc-spiral 2.4s linear}.dc-rise{animation:dc-rise 1.6s}.dc-pillar{animation:dc-pillar 2.2s ease-out}.dc-shield{animation:dc-shield 1.6s}.dc-petal{animation:dc-petal 1.1s cubic-bezier(.2,1.5,.4,1)}',
    '.dc-wing{animation:dc-wing 1.7s cubic-bezier(.2,1.2,.4,1)}.dc-orbit{animation:dc-orbit 1.6s linear,dc-orbf 2.6s ease-in}.dc-scanbar{animation:dc-scanbar 1.1s ease-in-out}.dc-draw{stroke-dasharray:1;animation:dc-draw 1.1s ease-out}',
    '.dc-contract{animation:dc-contract 1.7s ease-in}.dc-popin{animation:dc-popin .6s cubic-bezier(.2,1.4,.4,1)}.dc-spin{animation:dc-spinr 4s linear infinite}.dc-glitch{animation:dc-glitchg 1.2s}',
    '@keyframes dc-fadeall{0%,92%{opacity:1}100%{opacity:0}}@keyframes dc-vig{0%{opacity:0}10%,86%{opacity:1}100%{opacity:0}}',
    '@keyframes dc-bt{0%{transform:translateY(-100%)}9%,88%{transform:none}100%{transform:translateY(-100%)}}@keyframes dc-bb{0%{transform:translateY(100%)}9%,88%{transform:none}100%{transform:translateY(100%)}}',
    '@keyframes dc-title{0%{opacity:0;transform:scale(2.4)}8%{opacity:1;transform:scale(1)}12%{transform:scale(1.05)}16%,70%{opacity:1;transform:scale(1)}85%,100%{opacity:0;transform:translateY(-14px)}}',
    '@keyframes dc-num{0%{opacity:0;transform:scale(.2)}18%{opacity:1;transform:scale(1.35)}30%{transform:scale(1)}80%{opacity:1;transform:translateY(-8px)}100%{opacity:0;transform:translateY(-30px)}}',
    '@keyframes dc-shake{0%,100%{transform:translate(-50%,-50%)}20%{transform:translate(calc(-50% - 9px),calc(-50% + 4px))}40%{transform:translate(calc(-50% + 8px),calc(-50% - 5px))}60%{transform:translate(calc(-50% - 6px),calc(-50% - 3px))}80%{transform:translate(calc(-50% + 5px),calc(-50% + 4px))}}',
    '@keyframes dc-burst{0%{opacity:1;transform:scale(.1)}100%{opacity:0;transform:scale(1.35)}}@keyframes dc-flash{0%{opacity:0}18%{opacity:var(--op,.8)}100%{opacity:0}}',
    '@keyframes dc-slash{0%{opacity:1;stroke-dashoffset:1}45%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}',
    '@keyframes dc-spray{0%{opacity:1;transform:translate(0,0)}100%{opacity:0;transform:translate(var(--dx),calc(var(--dy) + 30px))}}@keyframes dc-gather{0%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(1.2)}25%{opacity:1}100%{opacity:0;transform:translate(0,0) scale(.3)}}',
    '@keyframes dc-glowa{0%{opacity:0;transform:scale(.2)}45%{opacity:var(--op,.55);transform:scale(1.05)}100%{opacity:0;transform:scale(1.4)}}@keyframes dc-streak{0%{opacity:0;transform:translateX(-80px)}40%{opacity:.85}100%{opacity:0;transform:translateX(120px)}}',
    '@keyframes dc-pop{0%{opacity:0;transform:scale(.1)}50%{opacity:1;transform:scale(1.25)}100%{opacity:0;transform:scale(1)}}@keyframes dc-boom{0%{opacity:.95;transform:scale(.1)}60%{opacity:.8;transform:scale(1.7)}100%{opacity:0;transform:scale(2.4)}}',
    '@keyframes dc-in{from{opacity:0}to{opacity:1}}@keyframes dc-dim{0%{opacity:0}12%,80%{opacity:var(--op,.5)}100%{opacity:0}}',
    '@keyframes dc-upa{0%{opacity:1;transform:translate(0,0)}100%{opacity:0;transform:translate(260px,-420px)}}@keyframes dc-drop{0%{opacity:1;transform:translateY(-120px)}85%{opacity:1}100%{opacity:0;transform:translateY(var(--ty,420px))}}',
    '@keyframes dc-meteor{0%{opacity:1;transform:translate(60px,-480px)}92%{opacity:1}100%{opacity:0;transform:translate(760px,330px)}}@keyframes dc-beam{0%{opacity:1;transform:scaleY(.05) scaleX(.2)}25%{transform:scaleY(1.1) scaleX(1)}100%{opacity:0;transform:scaleY(.05) scaleX(1)}}',
    '@keyframes dc-bolt{0%,100%{opacity:0}10%,30%,55%{opacity:1}20%,40%{opacity:.2}}@keyframes dc-fist{0%{opacity:1;transform:translateX(-30px)}60%{opacity:1;transform:translateX(130px)}100%{opacity:0;transform:translateX(150px)}}@keyframes dc-flick{0%,100%{opacity:0}20%,60%{opacity:.9}40%,80%{opacity:0}}',
    '@keyframes dc-spiral{0%{opacity:0;transform:rotate(0) translate(0,0)}15%{opacity:1}100%{opacity:0;transform:translate(calc(var(--s) * var(--r)),-420px) rotate(520deg)}}@keyframes dc-rise{0%{opacity:0;transform:translateY(0) scale(.4)}20%{opacity:1;transform:scale(1)}100%{opacity:0;transform:translateY(var(--ry,-120px))}}',
    '@keyframes dc-pillar{0%{opacity:0;transform:scaleY(0)}25%{opacity:.95;transform:scaleY(1)}70%{opacity:.8}100%{opacity:0}}@keyframes dc-shield{0%{opacity:0;transform:scale(.2)}20%{opacity:1;transform:scale(1.05)}80%{opacity:.8;transform:scale(1)}100%{opacity:0;transform:scale(1.15)}}',
    '@keyframes dc-petal{0%{opacity:0;transform:scale(0)}60%{opacity:1}100%{opacity:.9;transform:scale(1)}}@keyframes dc-wing{0%{opacity:0;transform:scaleX(.1) scaleY(.4)}35%{opacity:.95;transform:scaleX(1.05) scaleY(1.05)}100%{opacity:0;transform:scaleX(1.2) scaleY(1)}}',
    '@keyframes dc-orbit{0%{opacity:1;transform:rotate(0)}100%{opacity:1;transform:rotate(360deg)}}@keyframes dc-orbf{0%,60%{opacity:1}100%{opacity:0}}@keyframes dc-scanbar{0%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(300px)}}@keyframes dc-draw{0%{opacity:1;stroke-dashoffset:1}100%{opacity:.4;stroke-dashoffset:0}}',
    '@keyframes dc-contract{0%{opacity:0;transform:scale(1.2)}30%{opacity:.9}100%{opacity:0;transform:scale(.1)}}@keyframes dc-popin{0%{opacity:0;transform:scale(.1)}100%{opacity:1;transform:scale(1)}}@keyframes dc-spinr{to{transform:rotate(360deg)}}@keyframes dc-glitchg{from{opacity:1}to{opacity:1}}',
    /* clone choreography: actor (.dc-a) and target (.dc-b); --dir = +1 when the actor is on the left */
    '.dc-c{--dir:1}.dc.guest .dc-c{--dir:-1}',
    '.dca-w{animation:dca-w ' + TOTAL + 's both}@keyframes dca-w{0%,33%{transform:none}35%{transform:translateX(calc(var(--dir) * -4%)) scale(.97,.94)}39%{transform:translateX(calc(var(--dir) * 8%))}45%{transform:translateX(calc(var(--dir) * 125%))}72%{transform:translateX(calc(var(--dir) * 125%))}88%,100%{transform:none}}',
    '.dca-a{animation:dca-a ' + TOTAL + 's both}@keyframes dca-a{0%,28%{transform:none}32%{transform:translateX(calc(var(--dir) * -4%))}38%,100%{transform:none}}',
    '.dca-wz{animation:dca-wz ' + TOTAL + 's both}@keyframes dca-wz{0%,10%{transform:none}25%{transform:translateY(-9%)}46%{transform:translateY(-9%)}60%,100%{transform:none}}',
    '.dca-e{animation:dca-e ' + TOTAL + 's both}@keyframes dca-e{0%,36%{transform:none}38%{transform:translateX(calc(var(--dir) * -7%))}52%,100%{transform:none}}',
    '.dca-s{animation:dca-s ' + TOTAL + 's both}@keyframes dca-s{0%,24%{transform:none}28%{transform:translateX(calc(var(--dir) * 115%))}66%{transform:translateX(calc(var(--dir) * 115%)) translateY(-1%)}78%,100%{transform:none}}',
    '.dca-hw,.dca-ha,.dca-hwz,.dca-he,.dca-hs{animation:dca-h ' + TOTAL + 's ease-in-out both}@keyframes dca-h{0%,15%{transform:none}35%,70%{transform:translateY(-3%) scale(1.03)}90%,100%{transform:none}}',
    '.dca-hwz{animation-name:dca-hwz}@keyframes dca-hwz{0%,15%{transform:none}35%,70%{transform:translateY(-12%)}90%,100%{transform:none}}',
    '.dcb-knock{animation:dcb-knock ' + TOTAL + 's both}@keyframes dcb-knock{0%,43%{transform:none}46%{transform:translateX(calc(var(--dir) * 14%)) rotate(calc(var(--dir) * 7deg));filter:brightness(2.5)}56%{transform:translateX(calc(var(--dir) * 11%)) rotate(calc(var(--dir) * 5deg));filter:none}80%,100%{transform:none}}',
    '.dcb-jitter{animation:dcb-jitter ' + TOTAL + 's both}@keyframes dcb-jitter{0%,46%{transform:none}48%{transform:translateX(calc(var(--dir) * 5%));filter:brightness(2.2)}52%{transform:translateX(calc(var(--dir) * -2%));filter:none}56%{transform:translateX(calc(var(--dir) * 4%))}62%{transform:translateX(calc(var(--dir) * -1%))}70%,100%{transform:none}}',
    '.dcb-flurry{animation:dcb-flurry ' + TOTAL + 's both}@keyframes dcb-flurry{0%,34%{transform:none}35%{transform:translateX(calc(var(--dir) * 3%)) rotate(2deg)}37%{transform:translateX(calc(var(--dir) * -3%)) rotate(-2deg)}39%{transform:translateX(calc(var(--dir) * 4%))}41%{transform:translateX(calc(var(--dir) * -4%))}43%{transform:translateX(calc(var(--dir) * 3%))}45%{transform:translateX(calc(var(--dir) * -2%))}47%{transform:translateX(calc(var(--dir) * 4%))}49%{transform:translateX(calc(var(--dir) * -3%))}51%{transform:translateX(calc(var(--dir) * 3%))}53%{transform:translateX(calc(var(--dir) * -4%))}55%{transform:translateX(calc(var(--dir) * 3%))}57%{transform:translateX(calc(var(--dir) * -2%))}59%{transform:translateX(calc(var(--dir) * 2%))}65%{transform:translateX(calc(var(--dir) * 2%))}66%{transform:translateX(calc(var(--dir) * 34%)) rotate(calc(var(--dir) * 24deg)) translateY(-10%);filter:brightness(2.4)}84%{transform:translateX(calc(var(--dir) * 18%)) rotate(calc(var(--dir) * 10deg))}96%,100%{transform:none}}'
  ].join('');
  try { var sty = document.createElement('style'); sty.id = 'hub-cut-css'; sty.textContent = CSS; document.head.appendChild(sty); } catch (e) {}

  /* ---------- equipped critical styles (cosmetics 'catk' / 'cheal'): tint the class scene and add an extra effect layer ---------- */
  function sbolt(x, d) { var p = 'M' + x + ' 0L' + (x + 26) + ' 90L' + (x - 12) + ' 150L' + (x + 18) + ' 240L' + x + ' 330'; return '<path class="dc-bolt" d="' + p + '" fill="none" stroke="#fff7a0" stroke-width="6" stroke-linejoin="round" style="' + dl(d) + '"/><path class="dc-bolt" d="' + p + '" fill="none" stroke="#fff" stroke-width="2" style="' + dl(d) + '"/>'; }
  function falling(x, y, c, d, i) { return '<g transform="translate(' + x + ' ' + y + ')"><g class="dc-drop" style="' + dl(d, 1.1) + '--ty:' + (300 + R(i) * 60).toFixed(0) + 'px"><g transform="scale(1)">' + star(10 + R(i + 2) * 8, c) + '</g></g></g>'; }
  var STY = {
    inferno: { f: 'hue-rotate(-18deg) saturate(1.35)', n: 'Inferno', x: function (X, Y, h) { return spray(30, X, Y, 230, '#ff7a2a', h, 7, true, 1.1) + spray(14, X, Y, 150, '#ffd23f', h + .1, 4, true) + ring(X, Y, 140, 44, '#ff9a3a', h, .8, 8) + flash('#ff4a1a', h, .4, .3); } },
    frost: { f: 'hue-rotate(150deg) saturate(1.1)', n: 'Frost', x: function (X, Y, h) { return spray(28, X, Y, 220, '#cfefff', h, 6, false, 1) + ring(X, Y, 150, 46, '#7ad7ff', h, .8, 7) + burst(X, Y - 40, 96, '#e8f8ff', h, 0) + flash('#bfe9ff', h, .35, .35); } },
    storm: { f: 'brightness(1.12) saturate(1.25)', n: 'Storm', x: function (X, Y, h) { return sbolt(X - 90, h - .15) + sbolt(X, h) + sbolt(X + 90, h + .12) + flash('#ffffff', h, .3, .6) + ring(X, Y, 130, 40, '#fff176', h, .7, 6); } },
    void: { f: 'hue-rotate(250deg) saturate(1.2) brightness(.92)', n: 'Void', x: function (X, Y, h) { return gather(22, X, Y - 30, 190, '#b98aff', Math.max(0, h - .55), .55, 6) + glow(X, Y - 30, 130, '#2a0a4a', h, .9, .7) + ring(X, Y - 30, 150, 150, '#9a5aff', h, .9, 7) + spray(18, X, Y - 30, 200, '#6a2ad0', h + .05, 6, false, 1); } },
    sakura: { f: 'hue-rotate(300deg) saturate(.95)', n: 'Sakura', x: function (X, Y, h) { var o = '', i; for (i = 0; i < 16; i++) o += leaf(X + (R(i) - .5) * 190, Y + 10, '#ffb0cf', (h + R(i + 4) * .35).toFixed(2), 1.5, i); return o + spray(12, X, Y, 150, '#ffe0ec', h, 4, true, 1) + ring(X, Y, 120, 38, '#ff8fb8', h, .8, 5); } },
    sunbeam: { f: 'sepia(.25) saturate(1.3)', n: 'Sunbeam', x: function (X, Y, h) { var o = '', i; for (i = 0; i < 3; i++) o += rect(X - 70 + i * 50, 0, 40, Y + 40, '#ffe27acc', h - .2 + i * .08, 'dc-pillar'); for (i = 0; i < 7; i++) o += plus(X - 80 + i * 26, Y - 10, '#fff3b0', h + i * .07, i); return o + glow(X, Y - 40, 120, '#ffd95a', h - .1, 1.2, .5); } },
    bloom: { f: 'hue-rotate(300deg) saturate(1.1)', n: 'Bloom', x: function (X, Y, h) { var o = '', i; for (i = 0; i < 14; i++) o += leaf(X + (R(i + 9) - .5) * 170, Y + 14, i % 2 ? '#ffc4dc' : '#fff', (h - .2 + R(i) * .5).toFixed(2), 1.6, i + 20); for (i = 0; i < 5; i++) o += plus(X - 60 + i * 30, Y, '#8af0a8', h + i * .08, i); return o + ring(X, Y, 110, 34, '#ff9ec7', h, .9, 5); } },
    aurora: { f: 'hue-rotate(130deg) saturate(1.2)', n: 'Aurora', x: function (X, Y, h) { return streaks(X - 190, X + 190, Y - 150, 9, '#5affc8', h - .3) + glow(X, Y - 40, 140, '#5affc8', h - .2, 1.3, .4) + ring(X, Y, 130, 40, '#8affea', h, .8, 5) + spray(14, X, Y, 130, '#b8fff0', h + .1, 4, true, 1.2); } },
    starfall: { f: 'saturate(1.2) hue-rotate(15deg)', n: 'Starfall', x: function (X, Y, h) { var o = '', i; for (i = 0; i < 12; i++) o += falling(X - 150 + R(i) * 300, -30 - R(i + 3) * 80, i % 3 ? '#ffe27a' : '#fff', h - .4 + i * .06, i); return o + glow(X, Y - 40, 110, '#fff3b0', h, 1, .45) + ring(X, Y, 120, 36, '#ffe27a', h + .1, .8, 5); } },
    moonlit: { f: 'grayscale(.35) brightness(1.1) hue-rotate(190deg)', n: 'Moonlit', x: function (X, Y, h) { return glow(X, Y - 60, 150, '#dfe8ff', h - .3, 1.6, .5) + gather(20, X, Y - 40, 170, '#e8efff', h - .6, .6, 5) + plus(X - 40, Y, '#fff', h, 1) + plus(X + 40, Y, '#cfe0ff', h + .1, 2) + ring(X, Y, 120, 36, '#fff', h + .1, .9, 5); } }
  };
  function styleOf(o, kind) { var re = kind === 'heal' ? /_cheal_([a-z]+)$/ : /_catk_([a-z]+)$/, k = null; ((o.A && o.A.cos) || []).forEach(function (id) { var m = re.exec(id); if (m && STY[m[1]]) k = m[1]; }); return k; }

  /* ---------- play ---------- */
  var COL = { attack: '#ffc933', heal: '#5ae37b' };
  function play(o) {
    if (busy || !on() || document.hidden || !o.stage || !w.HubChars) return false;
    var I = w.HubIcons, cls = I.key(o.A.cls), kind = o.kind === 'heal' ? 'heal' : 'attack', table = kind === 'heal' ? HEAL : ATK, mk = table[cls] || table.warrior, sc = mk();
    var guest = o.side === 'guest', bcls = o.B ? I.key(o.B.cls) : null, el = document.createElement('div');
    busy = true;
    var sk = styleOf(o, kind), sd = sk && STY[sk], X = kind === 'heal' ? 210 : 790, Y = kind === 'heal' ? 340 : 330;
    if (sd) sc.svg += '<g>' + sd.x(X, Y, sc.hit) + '</g>';
    el.className = 'dc ' + kind + (guest ? ' guest' : '');
    el.style.setProperty('--tc', COL[kind]);
    var num = o.amount != null ? (kind === 'heal' ? '+' : '−') + o.amount : '';
    el.innerHTML = '<div class="dc-vig"></div><div class="dc-world' + (kind === 'attack' ? ' dc-shk' : '') + '" style="--hit:' + sc.hit + 's"><svg class="dc-svg' + (guest ? ' flip' : '') + '" viewBox="0 0 1000 500" preserveAspectRatio="none">' + sc.svg + '</svg>' +
      '<div class="dc-c dc-a ' + (sc.ac || '') + '" id="dcA"></div>' + (kind === 'attack' ? '<div class="dc-c dc-b ' + (sc.bc || '') + '" id="dcB"></div>' : '') +
      (num ? '<div class="dc-num" style="' + (kind === 'heal' ? (guest ? 'right' : 'left') + ':14%' : (guest ? 'left' : 'right') + ':14%') + ';--nt:' + sc.hit + 's;--nc:' + (kind === 'heal' ? '#5ae37b' : '#ff5a4a') + '">' + num + '</div>' : '') + '</div>' +
      '<div class="dc-bar dc-bt"></div><div class="dc-bar dc-bb"></div><div class="dc-title">' + (kind === 'heal' ? 'CRITICAL HEAL' : 'CRITICAL STRIKE') + '<small>' + (o.A.name ? o.A.name + ' · ' : '') + sc.move + (sd ? ' · ' + sd.n : '') + '</small></div>';
    o.stage.appendChild(el); o.stage.classList.add('dl-cutting');
    var timers = [];
    function pose(id, P, who, flip) { var box = el.querySelector(id); if (!box || !P) return; P.forEach(function (s) { timers.push(setTimeout(function () { box.innerHTML = w.HubChars.svg(who.cls, who.tier || 0, s[1], { size: 220, flip: flip, id: 'cut' + id.slice(1), cos: who.cos, anim: true }); }, s[0] * 1000)); }); }
    var ap = sc.A || [[0, 'idle']], bp = sc.B || [[0, 'idle']];
    pose('#dcA', ap, o.A, guest); if (o.B) pose('#dcB', bp, o.B, !guest);
    function done() { timers.forEach(clearTimeout); el.remove(); o.stage.classList.remove('dl-cutting'); busy = false; if (o.onEnd) o.onEnd(); }
    timers.push(setTimeout(done, TOTAL * 1000 + 100));
    return true;
  }
  w.HubCut = { play: play, STY: STY, on: on, TOTAL: TOTAL, scenes: { ATK: ATK, HEAL: HEAL }, busy: function () { return busy; } };
})(window);
