/* Class characters: HubChars.svg(cls, tier, pose, opts) -> SVG string (viewBox 0 0 200 260, front-facing, weapon on the right).
   poses: idle | attack | hit | win | lose.  opts: { size, flip, skin, id }.
   Tier (0..7) adds gear: trims turn gold, capes, bigger weapons, auras. Cosmetics later can swap skin/outfit palettes via opts. */
(function (w) {
  'use strict';
  var I = w.HubIcons, SKIN = '#f2c9a0', INK = 'rgba(0,0,0,.28)';
  var GOLD = ['#9c8a6a', '#b8bec6', '#c9d1d9', '#e3b341', '#f1c65a', '#ffd86b', '#ffe9a0', '#fff3c4', '#fff3c4', '#fff3c4'];
  var BELT = ['#f2f2f2', '#f1d54a', '#e08a2b', '#3d9a4a', '#3b6fb5', '#7a4a2a', '#222', '#d4a017', '#d4a017', '#d4a017'];

  function n(v) { return Math.round(v * 10) / 10; }
  function limb(x1, y1, x2, y2, wd, col, bend) {
    var mx = (x1 + x2) / 2, my = (y1 + y2) / 2, dx = x2 - x1, dy = y2 - y1, l = Math.sqrt(dx * dx + dy * dy) || 1, b = bend || 0;
    return '<path d="M' + n(x1) + ' ' + n(y1) + 'Q' + n(mx - dy / l * b) + ' ' + n(my + dx / l * b) + ' ' + n(x2) + ' ' + n(y2) + '" fill="none" stroke="' + col + '" stroke-width="' + wd + '" stroke-linecap="round"/>';
  }
  function rot(x, y, a, inner) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ') rotate(' + a + ')">' + inner + '</g>'; }
  function shade(c, k) { // darken (k<0) or lighten (k>0) a #rrggbb colour
    var v = parseInt(c.slice(1), 16), r = v >> 16, g = (v >> 8) & 255, b = v & 255, f = function (x) { return Math.max(0, Math.min(255, Math.round(k > 0 ? x + (255 - x) * k : x * (1 + k)))); };
    return '#' + ((1 << 24) + (f(r) << 16) + (f(g) << 8) + f(b)).toString(16).slice(1);
  }

  /* hand positions and body lean for each pose */
  var POSE = {
    idle:   { lean: 0,   F: [128, 146], B: [76, 150], head: 0,  legs: 'stand', eyes: 'open' },
    attack: { lean: 16,  F: [156, 116], B: [118, 132], head: 4,  legs: 'lunge', eyes: 'fierce' },
    hit:    { lean: -14, F: [110, 156], B: [84, 158], head: -10, legs: 'back',  eyes: 'hurt' },
    win:    { lean: 0,   F: [134, 62],  B: [74, 150], head: 0,  legs: 'stand', eyes: 'happy' },
    lose:   { lean: 8,   F: [112, 188], B: [90, 190], head: 14, legs: 'kneel', eyes: 'dizzy' }
  };

  function face(cx, cy, eyes, mood) {
    var e = '', m = '<path d="M' + (cx - 5) + ' ' + (cy + 12) + 'Q' + cx + ' ' + (cy + 16) + ' ' + (cx + 5) + ' ' + (cy + 12) + '" stroke="#5a3a28" stroke-width="2" fill="none" stroke-linecap="round"/>';
    if (eyes === 'open') e = '<circle cx="' + (cx - 9) + '" cy="' + (cy + 2) + '" r="3.2" fill="#2a2a2a"/><circle cx="' + (cx + 9) + '" cy="' + (cy + 2) + '" r="3.2" fill="#2a2a2a"/>';
    else if (eyes === 'fierce') { e = '<circle cx="' + (cx - 9) + '" cy="' + (cy + 3) + '" r="3" fill="#2a2a2a"/><circle cx="' + (cx + 9) + '" cy="' + (cy + 3) + '" r="3" fill="#2a2a2a"/><path d="M' + (cx - 16) + ' ' + (cy - 5) + 'L' + (cx - 4) + ' ' + (cy - 1) + 'M' + (cx + 16) + ' ' + (cy - 5) + 'L' + (cx + 4) + ' ' + (cy - 1) + '" stroke="#2a2a2a" stroke-width="2.6" stroke-linecap="round"/>'; m = '<path d="M' + (cx - 6) + ' ' + (cy + 14) + 'Q' + cx + ' ' + (cy + 9) + ' ' + (cx + 6) + ' ' + (cy + 14) + 'Z" fill="#7a2a2a"/>'; }
    else if (eyes === 'hurt') { e = '<path d="M' + (cx - 13) + ' ' + (cy - 1) + 'L' + (cx - 5) + ' ' + (cy + 3) + 'L' + (cx - 13) + ' ' + (cy + 7) + 'M' + (cx + 13) + ' ' + (cy - 1) + 'L' + (cx + 5) + ' ' + (cy + 3) + 'L' + (cx + 13) + ' ' + (cy + 7) + '" stroke="#2a2a2a" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'; m = '<ellipse cx="' + cx + '" cy="' + (cy + 14) + '" rx="4" ry="5" fill="#7a2a2a"/>'; }
    else if (eyes === 'happy') { e = '<path d="M' + (cx - 14) + ' ' + (cy + 4) + 'Q' + (cx - 9) + ' ' + (cy - 3) + ' ' + (cx - 4) + ' ' + (cy + 4) + 'M' + (cx + 4) + ' ' + (cy + 4) + 'Q' + (cx + 9) + ' ' + (cy - 3) + ' ' + (cx + 14) + ' ' + (cy + 4) + '" stroke="#2a2a2a" stroke-width="2.6" fill="none" stroke-linecap="round"/>'; m = '<path d="M' + (cx - 7) + ' ' + (cy + 10) + 'Q' + cx + ' ' + (cy + 20) + ' ' + (cx + 7) + ' ' + (cy + 10) + 'Z" fill="#7a2a2a"/>'; }
    else if (eyes === 'dizzy') { e = '<path d="M' + (cx - 13) + ' ' + (cy - 1) + 'L' + (cx - 5) + ' ' + (cy + 7) + 'M' + (cx - 5) + ' ' + (cy - 1) + 'L' + (cx - 13) + ' ' + (cy + 7) + 'M' + (cx + 5) + ' ' + (cy - 1) + 'L' + (cx + 13) + ' ' + (cy + 7) + 'M' + (cx + 13) + ' ' + (cy - 1) + 'L' + (cx + 5) + ' ' + (cy + 7) + '" stroke="#2a2a2a" stroke-width="2.4" stroke-linecap="round"/>'; m = '<path d="M' + (cx - 5) + ' ' + (cy + 15) + 'Q' + cx + ' ' + (cy + 11) + ' ' + (cx + 5) + ' ' + (cy + 15) + '" stroke="#5a3a28" stroke-width="2" fill="none" stroke-linecap="round"/>'; }
    return e + m + '<circle cx="' + (cx - 16) + '" cy="' + (cy + 9) + '" r="4" fill="#e88a8a" opacity=".35"/><circle cx="' + (cx + 16) + '" cy="' + (cy + 9) + '" r="4" fill="#e88a8a" opacity=".35"/>';
  }

  /* ---------- class kits: each returns { back, torso, head, weapon, offhand, fx } given context ---------- */
  var KITS = {
    warrior: function (c) {
      var t = c.t, g = GOLD[t], M = c.m, D = c.d, k = {};
      k.back = t >= 4 ? '<path d="M' + (c.sx - 16) + ' 108Q' + (c.sx - 34) + ' 170 ' + (c.sx - 22) + ' ' + (206 + t * 2) + 'L' + (c.sx + 30) + ' ' + (206 + t * 2) + 'Q' + (c.sx + 38) + ' 170 ' + (c.sx + 24) + ' 108Z" fill="' + shade(M, -.25) + '"/>' : '';
      k.torso = '<rect x="' + (c.sx - 22) + '" y="102" width="44" height="58" rx="12" fill="' + M + '"/>' + (t >= 2 ? '<path d="M' + (c.sx - 18) + ' 106H' + (c.sx + 18) + 'L' + (c.sx + 15) + ' 144H' + (c.sx - 15) + 'Z" fill="' + g + '" opacity=".95"/><path d="M' + c.sx + ' 106V144" stroke="' + shade(g, -.3) + '" stroke-width="2"/>' : '<path d="M' + (c.sx - 22) + ' 140H' + (c.sx + 22) + '" stroke="' + D + '" stroke-width="3"/>') +
        '<rect x="' + (c.sx - 22) + '" y="146" width="44" height="9" fill="' + D + '"/><rect x="' + (c.sx - 5) + '" y="146" width="10" height="9" fill="' + g + '"/>' +
        (t >= 3 ? '<circle cx="' + (c.sx - 25) + '" cy="110" r="11" fill="' + g + '"/><circle cx="' + (c.sx + 25) + '" cy="110" r="11" fill="' + g + '"/>' : t >= 1 ? '<circle cx="' + (c.sx - 24) + '" cy="110" r="7" fill="' + shade(M, -.2) + '"/><circle cx="' + (c.sx + 24) + '" cy="110" r="7" fill="' + shade(M, -.2) + '"/>' : '');
      var hx = c.hx, hy = c.hy;
      if (t === 0) k.head = '<path d="M' + (hx - 26) + ' ' + (hy - 4) + 'A26 24 0 0 1 ' + (hx + 26) + ' ' + (hy - 4) + 'Z" fill="#9a8a6a"/><rect x="' + (hx - 27) + '" y="' + (hy - 6) + '" width="54" height="6" rx="3" fill="#7d6f55"/>';
      else {
        k.head = '<path d="M' + (hx - 27) + ' ' + (hy + 6) + 'V' + (hy - 6) + 'A27 26 0 0 1 ' + (hx + 27) + ' ' + (hy - 6) + 'V' + (hy + 6) + 'H' + (hx + 20) + 'V' + (hy - 4) + 'H' + (hx - 20) + 'V' + (hy + 6) + 'Z" fill="' + (t >= 3 ? g : '#b8bec6') + '"/><rect x="' + (hx - 3) + '" y="' + (hy - 6) + '" width="6" height="22" fill="' + (t >= 3 ? g : '#b8bec6') + '"/>';
        if (t >= 2) k.head += '<path d="M' + hx + ' ' + (hy - 30) + 'Q' + (hx - 6 - t * 2) + ' ' + (hy - 40 - t * 2) + ' ' + (hx - 14 - t * 2) + ' ' + (hy - 28) + 'Q' + (hx - 4) + ' ' + (hy - 28) + ' ' + hx + ' ' + (hy - 30) + 'Z" fill="' + (t >= 4 ? '#c23a30' : M) + '"/>';
        if (t >= 6) k.head += '<path d="M' + (hx - 26) + ' ' + (hy - 8) + 'Q' + (hx - 46) + ' ' + (hy - 24) + ' ' + (hx - 40) + ' ' + (hy - 2) + 'Q' + (hx - 34) + ' ' + (hy - 10) + ' ' + (hx - 26) + ' ' + (hy - 8) + 'Z" fill="#fff"/><path d="M' + (hx + 26) + ' ' + (hy - 8) + 'Q' + (hx + 46) + ' ' + (hy - 24) + ' ' + (hx + 40) + ' ' + (hy - 2) + 'Q' + (hx + 34) + ' ' + (hy - 10) + ' ' + (hx + 26) + ' ' + (hy - 8) + 'Z" fill="#fff"/>';
      }
      var L = 30 + t * 3.5;
      k.weapon = function (hxp, hyp, a) { return rot(hxp, hyp, a, '<rect x="-3.5" y="-' + n(L) + '" width="7" height="' + n(L) + '" rx="2" fill="' + (t >= 5 ? '#e8f4ff' : '#cfd6dd') + '"/><path d="M-3.5 -' + n(L) + 'L0 -' + n(L + 9) + 'L3.5 -' + n(L) + 'Z" fill="' + (t >= 5 ? '#e8f4ff' : '#cfd6dd') + '"/><rect x="-11" y="-3" width="22" height="6" rx="3" fill="' + g + '"/><rect x="-3" y="3" width="6" height="12" rx="2" fill="#6b4423"/>'); };
      var R = 14 + Math.floor(t / 2) * 1.5;
      k.offhand = function (hxp, hyp) { return '<circle cx="' + hxp + '" cy="' + hyp + '" r="' + R + '" fill="' + M + '" stroke="' + g + '" stroke-width="3"/><circle cx="' + hxp + '" cy="' + hyp + '" r="4.5" fill="' + g + '"/>'; };
      k.wAng = { idle: 18, attack: 88, hit: -10, win: 20, lose: 100 };
      k.fx = function (p) { return p === 'attack' ? '<path d="M150 76Q196 96 192 150" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".85"/><path d="M158 84Q190 100 186 140" fill="none" stroke="' + M + '" stroke-width="3" stroke-linecap="round" opacity=".7"/>' : ''; };
      return k;
    },
    archer: function (c) {
      var t = c.t, g = GOLD[t], M = c.m, D = c.d, k = {}, hx = c.hx, hy = c.hy;
      k.back = '<g transform="rotate(14 ' + (c.sx - 14) + ' 120)"><rect x="' + (c.sx - 26) + '" y="86" width="14" height="46" rx="4" fill="#6b4423"/><path d="M' + (c.sx - 23) + ' 86V74M' + (c.sx - 19) + ' 86V70M' + (c.sx - 15) + ' 86V74" stroke="#d8d2c0" stroke-width="2"/><path d="M' + (c.sx - 23) + ' 74l-2-5 4 0zM' + (c.sx - 19) + ' 70l-2-5 4 0zM' + (c.sx - 15) + ' 74l-2-5 4 0z" fill="' + g + '"/></g>' +
        (t >= 4 ? '<path d="M' + (c.sx - 18) + ' 108Q' + (c.sx - 32) + ' 160 ' + (c.sx - 20) + ' 200L' + (c.sx + 26) + ' 200Q' + (c.sx + 34) + ' 160 ' + (c.sx + 20) + ' 108Z" fill="' + shade(D, -.1) + '"/>' : '');
      k.torso = '<rect x="' + (c.sx - 21) + '" y="102" width="42" height="58" rx="12" fill="' + M + '"/><path d="M' + (c.sx - 21) + ' 128L' + (c.sx + 21) + ' 112" stroke="#6b4423" stroke-width="5"/><rect x="' + (c.sx - 21) + '" y="148" width="42" height="8" fill="#6b4423"/><rect x="' + (c.sx - 4) + '" y="148" width="8" height="8" fill="' + g + '"/>' + (t >= 2 ? '<path d="M' + (c.sx - 21) + ' 104H' + (c.sx + 21) + 'L' + (c.sx + 17) + ' 116H' + (c.sx - 17) + 'Z" fill="' + shade(M, .25) + '"/>' : '');
      k.head = '<path d="M' + (hx - 28) + ' ' + (hy + 18) + 'Q' + (hx - 32) + ' ' + (hy - 30) + ' ' + hx + ' ' + (hy - 30) + 'Q' + (hx + 32) + ' ' + (hy - 30) + ' ' + (hx + 28) + ' ' + (hy + 18) + 'L' + (hx + 20) + ' ' + (hy + 4) + 'Q' + hx + ' ' + (hy - 14) + ' ' + (hx - 20) + ' ' + (hy + 4) + 'Z" fill="' + D + '"/>' + (t >= 3 ? '<path d="M' + (hx + 18) + ' ' + (hy - 22) + 'Q' + (hx + 44) + ' ' + (hy - 40) + ' ' + (hx + 40) + ' ' + (hy - 10) + 'Q' + (hx + 30) + ' ' + (hy - 24) + ' ' + (hx + 18) + ' ' + (hy - 22) + 'Z" fill="#e8e0c0"/>' : '');
      var S = 28 + t * 2;
      k.weapon = function (hxp, hyp, a, p) {
        var ang = p === 'attack' ? 0 : a, bow = rot(hxp, hyp, ang, '<path d="M0 -' + n(S) + 'Q' + n(S * .7) + ' 0 0 ' + n(S) + '" fill="none" stroke="#7a4a22" stroke-width="5" stroke-linecap="round"/><path d="M0 -' + n(S) + 'V' + n(S) + '" stroke="#e8e0c0" stroke-width="1.6"/>' + (t >= 5 ? '<path d="M0 -' + n(S) + 'Q' + n(S * .7) + ' 0 0 ' + n(S) + '" fill="none" stroke="' + g + '" stroke-width="2" opacity=".9"/>' : ''));
        if (p === 'attack') bow += '<path d="M' + c.bx + ' ' + c.by + 'L' + (hxp + 22) + ' ' + hyp + '" stroke="#d8d2c0" stroke-width="3" stroke-linecap="round"/><path d="M' + (hxp + 22) + ' ' + hyp + 'l-8-5v10z" fill="' + g + '"/>';
        return bow;
      };
      k.offhand = function () { return ''; };
      k.wAng = { idle: 8, attack: 0, hit: -6, win: 10, lose: 20 };
      k.fx = function (p) { return p === 'attack' ? '<path d="M176 ' + c.by + 'H200" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/><path d="M168 ' + (c.by - 8) + 'H196" stroke="' + M + '" stroke-width="2.4" stroke-linecap="round" opacity=".7"/>' : ''; };
      return k;
    },
    wizard: function (c) {
      var t = c.t, g = GOLD[t], M = c.m, D = c.d, k = {}, hx = c.hx, hy = c.hy;
      k.back = t >= 4 ? '<path d="M' + (c.sx - 20) + ' 106Q' + (c.sx - 40) + ' 170 ' + (c.sx - 30) + ' 214L' + (c.sx + 38) + ' 214Q' + (c.sx + 44) + ' 170 ' + (c.sx + 22) + ' 106Z" fill="' + shade(D, -.2) + '"/>' : '';
      k.torso = '<path d="M' + (c.sx - 21) + ' 102H' + (c.sx + 21) + 'L' + (c.sx + 34) + ' 222H' + (c.sx - 34) + 'Z" fill="' + M + '"/><path d="M' + (c.sx - 34) + ' 214H' + (c.sx + 34) + 'L' + (c.sx + 35) + ' 222H' + (c.sx - 35) + 'Z" fill="' + g + '"/><rect x="' + (c.sx - 21) + '" y="140" width="42" height="7" fill="' + g + '"/>' + (t >= 1 ? '<path d="M' + (c.sx - 21) + ' 104Q' + c.sx + ' 120 ' + (c.sx + 21) + ' 104" fill="none" stroke="' + g + '" stroke-width="4"/>' : '') + (t >= 3 ? '<circle cx="' + c.sx + '" cy="122" r="5" fill="' + g + '"/>' : '');
      k.head = (t >= 5 ? '<path d="M' + (hx - 14) + ' ' + (hy + 14) + 'Q' + hx + ' ' + (hy + 52) + ' ' + (hx + 14) + ' ' + (hy + 14) + 'Q' + hx + ' ' + (hy + 24) + ' ' + (hx - 14) + ' ' + (hy + 14) + 'Z" fill="#eee"/>' : '') +
        '<ellipse cx="' + hx + '" cy="' + (hy - 8) + '" rx="40" ry="8" fill="' + D + '"/><path d="M' + (hx - 25) + ' ' + (hy - 8) + 'Q' + (hx - 18) + ' ' + (hy - 50) + ' ' + (hx + 10) + ' ' + (hy - 62 - t * 2) + 'Q' + (hx + 2) + ' ' + (hy - 40) + ' ' + (hx + 25) + ' ' + (hy - 8) + 'Z" fill="' + M + '"/><rect x="' + (hx - 25) + '" y="' + (hy - 14) + '" width="50" height="6" fill="' + g + '"/>' +
        (t >= 2 ? '<path d="M' + (hx - 4) + ' ' + (hy - 30) + 'l2 5 5 .5-4 3 1 5-4-3-4 3 1-5-4-3 5-.5z" fill="' + g + '"/>' : '');
      var O = 7 + t * 0.9;
      k.weapon = function (hxp, hyp, a, p) { return rot(hxp, hyp, a, '<rect x="-2.8" y="-62" width="5.6" height="86" rx="2.5" fill="#7a4a22"/><circle cx="0" cy="-66" r="' + n(O + 5) + '" fill="' + M + '" opacity=".25"/><circle cx="0" cy="-66" r="' + n(O) + '" fill="' + (t >= 4 ? '#e9dcff' : '#cdbdf5') + '" stroke="' + g + '" stroke-width="2.4"/>' + (t >= 6 ? '<path d="M-' + n(O + 8) + ' -66h' + n(2 * O + 16) + 'M0 -' + n(O + 74) + 'v' + n(2 * O + 16) + '" stroke="' + g + '" stroke-width="1.6" opacity=".7"/>' : '')); };
      k.offhand = function () { return ''; };
      k.wAng = { idle: 8, attack: 62, hit: -6, win: 14, lose: 74 };
      k.fx = function (p) { return p === 'attack' ? '<circle cx="186" cy="132" r="14" fill="' + M + '" opacity=".55"/><circle cx="186" cy="132" r="7" fill="#fff" opacity=".9"/><path d="M164 130H172M178 112 182 118M178 150 182 144" stroke="#fff" stroke-width="3" stroke-linecap="round"/>' : t >= 4 && p !== 'lose' ? '<circle cx="42" cy="' + (96 - t) + '" r="4" fill="' + g + '" opacity=".8"/><circle cx="160" cy="' + (60 + t) + '" r="3" fill="' + g + '" opacity=".7"/>' : ''; };
      return k;
    },
    engineer: function (c) {
      var t = c.t, g = GOLD[t], M = c.m, D = c.d, k = {}, hx = c.hx, hy = c.hy, MET = '#9aa7b2';
      k.back = '<rect x="' + (c.sx - 28) + '" y="100" width="24" height="40" rx="6" fill="#55616b"/><circle cx="' + (c.sx - 20) + '" cy="112" r="7" fill="' + g + '"/><circle cx="' + (c.sx - 20) + '" cy="112" r="3" fill="#55616b"/>' + (t >= 5 ? '<circle cx="' + (c.sx - 34) + '" cy="82" r="9" fill="none" stroke="' + g + '" stroke-width="2.4" opacity=".9"/><circle cx="' + (c.sx - 34) + '" cy="82" r="3" fill="' + M + '"/><path d="M' + (c.sx - 44) + ' 82H' + (c.sx - 24) + '" stroke="' + g + '" stroke-width="2" opacity=".6"/>' : '');
      k.torso = '<rect x="' + (c.sx - 22) + '" y="102" width="44" height="58" rx="12" fill="' + M + '"/><rect x="' + (c.sx - 14) + '" y="118" width="28" height="30" rx="5" fill="' + shade(M, -.2) + '"/><circle cx="' + (c.sx - 14) + '" cy="106" r="3.2" fill="' + g + '"/><circle cx="' + (c.sx + 14) + '" cy="106" r="3.2" fill="' + g + '"/>' + (t >= 2 ? '<circle cx="' + c.sx + '" cy="133" r="7" fill="' + g + '"/><circle cx="' + c.sx + '" cy="133" r="3" fill="' + D + '"/>' : '<rect x="' + (c.sx - 8) + '" y="128" width="16" height="10" rx="2" fill="' + g + '"/>') + '<rect x="' + (c.sx - 22) + '" y="148" width="44" height="8" fill="#55616b"/>';
      k.head = '<path d="M' + (hx - 27) + ' ' + (hy - 2) + 'A27 26 0 0 1 ' + (hx + 27) + ' ' + (hy - 2) + 'Z" fill="' + (t >= 4 ? g : '#f1c65a') + '"/><rect x="' + (hx - 29) + '" y="' + (hy - 6) + '" width="58" height="7" rx="3.5" fill="' + shade(t >= 4 ? g : '#f1c65a', -.2) + '"/><rect x="' + (hx - 4) + '" y="' + (hy - 28) + '" width="8" height="12" rx="3" fill="' + shade(t >= 4 ? g : '#f1c65a', -.2) + '"/>' +
        '<g transform="translate(0 ' + (c.eyes === 'hurt' ? 2 : 0) + ')"><rect x="' + (hx - 24) + '" y="' + (hy - 6) + '" width="48" height="14" rx="7" fill="#3a4650" opacity=".92"/><circle cx="' + (hx - 11) + '" cy="' + (hy + 1) + '" r="7.5" fill="#9fe6ff" stroke="' + g + '" stroke-width="2"/><circle cx="' + (hx + 11) + '" cy="' + (hy + 1) + '" r="7.5" fill="#9fe6ff" stroke="' + g + '" stroke-width="2"/></g>';
      k.hideEyes = true;
      var L = 36 + t * 2;
      k.weapon = function (hxp, hyp, a) { return rot(hxp, hyp, a, '<rect x="-3.4" y="-' + n(L) + '" width="6.8" height="' + n(L + 6) + '" rx="3" fill="' + MET + '"/><path d="M-9 -' + n(L) + 'a9 9 0 1 1 18 0l-4 0a5 5 0 1 0-10 0z" fill="' + MET + '"/><rect x="-3.4" y="-6" width="6.8" height="14" rx="3" fill="' + M + '"/>' + (t >= 6 ? '<circle cx="0" cy="-' + n(L + 2) + '" r="3" fill="#9fe6ff"/>' : '')); };
      k.offhand = function (hxp, hyp, p) { return t >= 3 ? '<rect x="' + (hxp - 9) + '" y="' + (hyp - 9) + '" width="18" height="18" rx="5" fill="' + MET + '" stroke="' + g + '" stroke-width="2.4"/><circle cx="' + hxp + '" cy="' + hyp + '" r="3.4" fill="' + M + '"/>' : ''; };
      k.metalBack = t >= 3;
      k.wAng = { idle: 16, attack: 80, hit: -8, win: 18, lose: 94 };
      k.fx = function (p) { var d = t >= 5 ? '<g transform="translate(160 40)"><circle r="10" fill="#cfd8de" stroke="' + g + '" stroke-width="2.4"/><path d="M-18 -6H18M-14 -12 14 0M0 -14V-2" stroke="#9aa7b2" stroke-width="2.4"/><circle r="3.4" fill="#9fe6ff"/></g>' : ''; return d + (p === 'attack' ? '<path d="M174 100 190 108 176 112 192 122" fill="none" stroke="#9fe6ff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="168" cy="112" r="6" fill="#fff" opacity=".7"/>' : ''); };
      return k;
    },
    striker: function (c) {
      var t = c.t, g = GOLD[t], M = c.m, D = c.d, k = {}, hx = c.hx, hy = c.hy, belt = BELT[t], FIST = t >= 1 ? '#e0432e' : '#f4efe4';
      k.back = '';
      k.torso = '<rect x="' + (c.sx - 22) + '" y="102" width="44" height="58" rx="12" fill="#f4efe4"/><path d="M' + (c.sx - 6) + ' 102L' + (c.sx + 4) + ' 132L' + (c.sx + 12) + ' 102Z" fill="' + shade(M, .1) + '" opacity=".8"/><path d="M' + (c.sx - 22) + ' 112Q' + (c.sx - 10) + ' 132 ' + (c.sx + 4) + ' 150" stroke="#d8d0be" stroke-width="2" fill="none"/><rect x="' + (c.sx - 23) + '" y="140" width="46" height="9" rx="2" fill="' + belt + '" stroke="' + INK + '"/><path d="M' + (c.sx + 4) + ' 148 ' + (c.sx + 12) + ' 164M' + (c.sx + 8) + ' 148 ' + (c.sx + 20) + ' 160" stroke="' + belt + '" stroke-width="4" stroke-linecap="round"/>' + (t >= 3 ? '<rect x="' + (c.sx - 22) + '" y="150" width="44" height="8" fill="#3a3a44"/>' : '');
      k.head = '<path d="M' + (hx - 27) + ' ' + (hy - 10) + 'A27 24 0 0 1 ' + (hx + 27) + ' ' + (hy - 10) + 'L' + (hx + 24) + ' ' + (hy - 20) + 'Q' + hx + ' ' + (hy - 34) + ' ' + (hx - 24) + ' ' + (hy - 20) + 'Z" fill="#3a2a22"/><rect x="' + (hx - 27) + '" y="' + (hy - 13) + '" width="54" height="8" rx="2" fill="' + (t >= 5 ? g : M) + '"/><path d="M' + (hx - 26) + ' ' + (hy - 9) + 'Q' + (hx - 46) + ' ' + (hy - 4) + ' ' + (hx - 52) + ' ' + (hy + 16) + 'L' + (hx - 44) + ' ' + (hy + 6) + 'L' + (hx - 40) + ' ' + (hy + 20) + 'Q' + (hx - 36) + ' ' + (hy - 2) + ' ' + (hx - 24) + ' ' + (hy - 5) + 'Z" fill="' + (t >= 5 ? g : M) + '"/>';
      k.fist = function (x, y, big) { var r = big ? 9.5 : 8.5; return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + FIST + '" stroke="' + INK + '"/>' + (t >= 6 ? '<path d="M' + (x - 8) + ' ' + (y - 6) + 'Q' + (x - 12) + ' ' + (y - 20) + ' ' + x + ' ' + (y - 24) + 'Q' + (x + 4) + ' ' + (y - 14) + ' ' + (x + 10) + ' ' + (y - 16) + 'Q' + (x + 12) + ' ' + (y - 6) + ' ' + (x + 8) + ' ' + (y - 4) + 'Z" fill="#ffb347" opacity=".9"/>' : ''); };
      k.weapon = function (hxp, hyp) { return k.fist(hxp, hyp, true); };
      k.offhand = function (hxp, hyp) { return k.fist(hxp, hyp, false); };
      k.noWeaponRot = true;
      k.wAng = { idle: 0, attack: 0, hit: 0, win: 0, lose: 0 };
      k.fx = function (p) { return p === 'attack' ? '<path d="M172 96Q190 116 172 138" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".85"/><path d="M182 88Q206 116 182 146" fill="none" stroke="' + M + '" stroke-width="3" stroke-linecap="round" opacity=".7"/>' : ''; };
      return k;
    }
  };

  /* ---------- per-tier detail layers: distinct silhouettes so each rank looks different ---------- */
  function wing(sx, y, s, col, side, n2, op) {
    var o = '';
    for (var i = 0; i < n2; i++) { var a = i / (n2 - 1), x2 = sx + side * (30 + a * 46 * s), y2 = y - 34 * s + a * 70 * s; o += '<path d="M' + (sx + side * 12) + ' ' + y + 'Q' + (sx + side * (24 + a * 20)) + ' ' + n(y - 26 * s + a * 20) + ' ' + n(x2) + ' ' + n(y2) + 'Q' + (sx + side * (24 + a * 10)) + ' ' + n(y + 6 + a * 12) + ' ' + (sx + side * 12) + ' ' + (y + 10) + 'Z" fill="' + shade(col, -a * .25) + '" opacity="' + (op || .92) + '"/>'; }
    return o;
  }

  /* ---------- tiers 9 and 10 (index 8, 9): dedicated outfits per class, drawn on top of the tier-8 body ---------- */
  function star(x, y, r, f, o) { return '<path d="M' + n(x) + ' ' + n(y - r) + 'L' + n(x + r * .3) + ' ' + n(y - r * .3) + 'L' + n(x + r) + ' ' + n(y) + 'L' + n(x + r * .3) + ' ' + n(y + r * .3) + 'L' + n(x) + ' ' + n(y + r) + 'L' + n(x - r * .3) + ' ' + n(y + r * .3) + 'L' + n(x - r) + ' ' + n(y) + 'L' + n(x - r * .3) + ' ' + n(y - r * .3) + 'Z" fill="' + f + '"' + (o ? ' opacity="' + o + '"' : '') + '/>'; }
  function rays(cx, cy, r1, r2, k, col, sw, op) { var o = ''; for (var i = 0; i < k; i++) { var a = i / k * 6.2832; o += 'M' + n(cx + Math.cos(a) * r1) + ' ' + n(cy + Math.sin(a) * r1) + 'L' + n(cx + Math.cos(a) * r2) + ' ' + n(cy + Math.sin(a) * r2); } return '<path d="' + o + '" stroke="' + col + '" stroke-width="' + sw + '" stroke-linecap="round" opacity="' + op + '"/>'; }
  var EXT = {
    warrior: function (T, c) {
      var sx = c.sx, hx = c.hx, hy = c.hy, r = { back: '', front: '', head: '' }, G = '#ffd86b', G2 = '#b8860b';
      r.back += '<path d="M' + (sx - 20) + ' 106Q' + (sx - 56) + ' 170 ' + (sx - 44) + ' 232L' + (sx + 50) + ' 232Q' + (sx + 60) + ' 170 ' + (sx + 20) + ' 106Z" fill="#fff6e0" stroke="' + G2 + '" stroke-width="2"/><path d="M' + (sx - 12) + ' 120Q' + (sx - 30) + ' 176 ' + (sx - 24) + ' 226M' + (sx + 14) + ' 120Q' + (sx + 32) + ' 176 ' + (sx + 28) + ' 226" stroke="' + G + '" stroke-width="2.4" fill="none"/>';
      if (T >= 9) r.back += '<g transform="translate(' + hx + ' ' + (hy - 6) + ')"><circle r="46" fill="#fff3b0" opacity=".35"/>' + rays(0, 0, 46, 66, 16, G, 4, .85) + '</g>' + wing(sx, 112, 1.3, G, -1, 5) + wing(sx, 112, 1.3, G, 1, 5);
      r.front += '<ellipse cx="' + (sx - 31) + '" cy="108" rx="17" ry="12" fill="' + G + '" stroke="' + G2 + '" stroke-width="2"/><ellipse cx="' + (sx + 31) + '" cy="108" rx="17" ry="12" fill="' + G + '" stroke="' + G2 + '" stroke-width="2"/><path d="M' + (sx - 42) + ' 102l-4-16 10 10zM' + (sx + 42) + ' 102l4-16-10 10z" fill="#fff3c4" stroke="' + G2 + '"/><circle cx="' + sx + '" cy="128" r="11" fill="#ff7a2c" stroke="#fff3c4" stroke-width="2.4"/>' + rays(sx, 128, 13, 19, 12, '#fff3c4', 2, 1);
      r.head += '<path d="M' + (hx - 14) + ' ' + (hy - 28) + 'Q' + (hx - 24) + ' ' + (hy - 58) + ' ' + (hx - 8) + ' ' + (hy - 74) + 'Q' + (hx - 6) + ' ' + (hy - 54) + ' ' + hx + ' ' + (hy - 48) + 'Q' + (hx + 6) + ' ' + (hy - 76) + ' ' + (hx + 16) + ' ' + (hy - 86) + 'Q' + (hx + 20) + ' ' + (hy - 56) + ' ' + (hx + 14) + ' ' + (hy - 28) + 'Z" fill="#ff7a2c" stroke="#c4410c" stroke-width="1.6"/><path d="M' + hx + ' ' + (hy - 34) + 'Q' + (hx - 4) + ' ' + (hy - 52) + ' ' + (hx + 4) + ' ' + (hy - 66) + 'Q' + (hx + 8) + ' ' + (hy - 50) + ' ' + hx + ' ' + (hy - 34) + 'Z" fill="#ffd86b"/>';
      if (T >= 9) r.head += '<path d="M' + (hx - 28) + ' ' + (hy - 8) + 'Q' + (hx - 34) + ' ' + (hy - 30) + ' ' + (hx - 12) + ' ' + (hy - 36) + 'M' + (hx + 28) + ' ' + (hy - 8) + 'Q' + (hx + 34) + ' ' + (hy - 30) + ' ' + (hx + 12) + ' ' + (hy - 36) + '" stroke="#7ac26a" stroke-width="3.4" fill="none" stroke-linecap="round"/>' + [-26, -22, 22, 26].map(function (q) { return '<ellipse cx="' + (hx + q) + '" cy="' + (hy - 24 - Math.abs(q) * .3) + '" rx="3.6" ry="2" fill="#7ac26a"/>'; }).join('');
      return r;
    },
    archer: function (T, c) {
      var sx = c.sx, hx = c.hx, hy = c.hy, r = { back: '', front: '', head: '' }, ST = '#e9f4ff';
      r.back += '<path d="M' + (sx - 22) + ' 106Q' + (sx - 62) + ' 168 ' + (sx - 48) + ' 228L' + (sx + 54) + ' 228Q' + (sx + 66) + ' 168 ' + (sx + 22) + ' 106Z" fill="#1c2a5a" stroke="#6f86d6" stroke-width="2"/>' + star(sx - 36, 170, 3.4, ST) + star(sx + 38, 150, 2.6, ST) + star(sx - 14, 206, 2.4, ST) + star(sx + 26, 196, 3, ST) + star(sx - 40, 130, 2, ST);
      if (T >= 9) r.back += '<path d="M' + (hx + 40) + ' ' + (hy - 70) + 'A62 62 0 1 0 ' + (hx + 52) + ' ' + (hy + 70) + ' 48 48 0 1 1 ' + (hx + 40) + ' ' + (hy - 70) + 'Z" fill="#cfe6ff" opacity=".55"/><path d="M' + (sx - 70) + ' 230Q' + (sx - 30) + ' 180 ' + sx + ' 196T' + (sx + 80) + ' 160" stroke="#9fd6ff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/>';
      r.front += '<path d="M' + (sx - 28) + ' 106Q' + sx + ' 126 ' + (sx + 28) + ' 106L' + (sx + 24) + ' 120Q' + sx + ' 140 ' + (sx - 24) + ' 120Z" fill="#c9d8f0" stroke="#6f86d6" stroke-width="2"/>' + star(sx, 124, 7, '#ffe08a') + '<path d="M' + (sx - 14) + ' 152H' + (sx + 14) + '" stroke="#6f86d6" stroke-width="3"/>';
      r.head += '<path d="M' + (hx - 26) + ' ' + (hy - 20) + 'Q' + hx + ' ' + (hy - 40) + ' ' + (hx + 26) + ' ' + (hy - 20) + '" stroke="#e9f4ff" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M' + (hx + 6) + ' ' + (hy - 50) + 'A12 12 0 1 0 ' + (hx + 14) + ' ' + (hy - 30) + ' 9 9 0 1 1 ' + (hx + 6) + ' ' + (hy - 50) + 'Z" fill="#ffe08a" stroke="#b8860b"/>' + star(hx - 12, hy - 36, 5, '#9fd6ff');
      if (T >= 9) r.head += '<g fill="none" stroke="#9fd6ff" stroke-width="3" stroke-linecap="round" opacity=".9"><path d="M' + (hx - 14) + ' ' + (hy - 34) + 'L' + (hx - 24) + ' ' + (hy - 62) + 'L' + (hx - 38) + ' ' + (hy - 74) + 'M' + (hx - 24) + ' ' + (hy - 62) + 'L' + (hx - 16) + ' ' + (hy - 80) + 'M' + (hx - 30) + ' ' + (hy - 68) + 'L' + (hx - 44) + ' ' + (hy - 62) + '"/><path d="M' + (hx + 14) + ' ' + (hy - 34) + 'L' + (hx + 24) + ' ' + (hy - 62) + 'L' + (hx + 38) + ' ' + (hy - 74) + 'M' + (hx + 24) + ' ' + (hy - 62) + 'L' + (hx + 16) + ' ' + (hy - 80) + '"/></g>';
      return r;
    },
    wizard: function (T, c) {
      var sx = c.sx, hx = c.hx, hy = c.hy, r = { back: '', front: '', head: '' }, V = '#c9b6ff';
      r.back += '<g transform="translate(' + (sx + 40) + ' 150) rotate(14)"><rect x="-13" y="-17" width="26" height="34" rx="3" fill="#5a2a8a" stroke="#ffe08a" stroke-width="2"/>' + star(0, 0, 7, '#ffe08a') + '</g>';
      r.front += '<ellipse cx="' + sx + '" cy="150" rx="54" ry="13" fill="none" stroke="' + V + '" stroke-width="2.6" opacity=".9"/><ellipse cx="' + sx + '" cy="150" rx="40" ry="9" fill="none" stroke="#ffe08a" stroke-width="2" stroke-dasharray="4 5"/>' + [0, 1, 2, 3, 4, 5].map(function (i) { var a = i / 6 * 6.2832; return star(sx + Math.cos(a) * 54, 150 + Math.sin(a) * 13, 3.6, i % 2 ? '#ffe08a' : '#fff'); }).join('');
      r.head += '<path d="M' + (hx - 34) + ' ' + (hy - 36) + 'L' + (hx - 26) + ' ' + (hy - 66) + 'L' + (hx - 12) + ' ' + (hy - 46) + 'L' + hx + ' ' + (hy - 78) + 'L' + (hx + 12) + ' ' + (hy - 46) + 'L' + (hx + 26) + ' ' + (hy - 66) + 'L' + (hx + 34) + ' ' + (hy - 36) + 'Z" fill="#7a4ad8" stroke="#ffe08a" stroke-width="2.4" stroke-linejoin="round"/>' + star(hx, hy - 56, 7, '#fff') + '<circle cx="' + (hx - 26) + '" cy="' + (hy - 68) + '" r="3" fill="#ffe08a"/><circle cx="' + (hx + 26) + '" cy="' + (hy - 68) + '" r="3" fill="#ffe08a"/><circle cx="' + hx + '" cy="' + (hy - 80) + '" r="3.6" fill="#ffe08a"/>';
      if (T >= 9) { r.back += '<g transform="translate(' + sx + ' 140)"><circle r="76" fill="none" stroke="' + V + '" stroke-width="2" opacity=".6"/><circle r="92" fill="none" stroke="#ffe08a" stroke-width="1.6" stroke-dasharray="3 7" opacity=".7"/><circle cx="76" cy="0" r="9" fill="#ff9a5a"/><circle cx="-62" cy="-54" r="7" fill="#5ac8ff"/><circle cx="-84" cy="20" r="5" fill="#d9a0ff"/></g>';
        r.front += '<path d="M' + (sx - 24) + ' 110Q' + (sx - 40) + ' 170 ' + (sx - 36) + ' 222L' + (sx + 36) + ' 222Q' + (sx + 40) + ' 170 ' + (sx + 24) + ' 110Z" fill="#3a1a7a" opacity=".55"/>' + [[-18, 134], [14, 156], [-8, 186], [22, 202], [-26, 208], [6, 120]].map(function (q) { return star(sx + q[0], q[1], 2.6, '#fff', .9); }).join('') + '<path d="M' + (sx - 30) + ' 214Q' + sx + ' 196 ' + (sx + 30) + ' 214" stroke="#ff7ad0" stroke-width="5" fill="none" opacity=".4"/>'; }
      return r;
    },
    engineer: function (T, c) {
      var sx = c.sx, hx = c.hx, hy = c.hy, r = { back: '', front: '', head: '' }, CY = '#7ae8ff', GD = '#ffd86b';
      r.back += '<g transform="translate(' + (sx - 66) + ' 96)"><rect x="-20" y="-16" width="40" height="30" rx="4" fill="' + CY + '" opacity=".22" stroke="' + CY + '" stroke-width="1.6"/><path d="M-14 -8H14M-14 0H8M-14 8H12M-6 -14V12" stroke="' + CY + '" stroke-width="1.2" opacity=".9"/></g><g transform="translate(' + (sx + 60) + ' 84)"><circle r="9" fill="#9aa7b2" stroke="' + GD + '" stroke-width="2"/><circle r="3.4" fill="' + CY + '"/><path d="M-14 -2H-22M14 -2H22M-6 -9 -10 -16M6 -9 10 -16" stroke="#9aa7b2" stroke-width="2.4" stroke-linecap="round"/></g>';
      r.front += '<g transform="translate(' + sx + ' 128)"><circle r="14" fill="#10303c" stroke="' + GD + '" stroke-width="3"/><circle r="8" fill="' + CY + '"/><circle r="3.4" fill="#fff"/>' + rays(0, 0, 16, 21, 10, GD, 3, 1) + '</g>';
      r.head += '<path d="M' + (hx - 30) + ' ' + (hy - 6) + 'Q' + hx + ' ' + (hy - 26) + ' ' + (hx + 30) + ' ' + (hy - 6) + '" stroke="' + GD + '" stroke-width="4" fill="none"/><rect x="' + (hx - 26) + '" y="' + (hy - 4) + '" width="52" height="11" rx="5" fill="' + CY + '" opacity=".5" stroke="' + GD + '" stroke-width="2"/><path d="M' + (hx - 22) + ' ' + (hy - 24) + 'L' + (hx - 28) + ' ' + (hy - 52) + 'M' + (hx + 22) + ' ' + (hy - 24) + 'L' + (hx + 28) + ' ' + (hy - 52) + '" stroke="#9aa7b2" stroke-width="2.4"/><circle cx="' + (hx - 28) + '" cy="' + (hy - 54) + '" r="3.4" fill="#ff5a6a"/><circle cx="' + (hx + 28) + '" cy="' + (hy - 54) + '" r="3.4" fill="' + CY + '"/>';
      if (T >= 9) { r.back += '<g stroke="#55616b" stroke-width="7" stroke-linecap="round" fill="none"><path d="M' + (sx - 14) + ' 118Q' + (sx - 62) + ' 100 ' + (sx - 76) + ' 144"/><path d="M' + (sx + 14) + ' 118Q' + (sx + 62) + ' 100 ' + (sx + 76) + ' 144"/><path d="M' + (sx - 12) + ' 138Q' + (sx - 52) + ' 168 ' + (sx - 66) + ' 196"/><path d="M' + (sx + 12) + ' 138Q' + (sx + 52) + ' 168 ' + (sx + 66) + ' 196"/></g><g fill="' + GD + '"><circle cx="' + (sx - 76) + '" cy="146" r="6"/><circle cx="' + (sx + 76) + '" cy="146" r="6"/><circle cx="' + (sx - 66) + '" cy="198" r="6"/><circle cx="' + (sx + 66) + '" cy="198" r="6"/></g><g transform="translate(' + sx + ' 130)"><circle r="62" fill="none" stroke="' + GD + '" stroke-width="3" stroke-dasharray="9 6" opacity=".8"/></g><path d="M' + (sx - 14) + ' 168 ' + (sx - 20) + ' 214 ' + (sx - 8) + ' 190ZM' + (sx + 14) + ' 168 ' + (sx + 20) + ' 214 ' + (sx + 8) + ' 190Z" fill="#ff9a3d" opacity=".85"/>'; }
      return r;
    },
    striker: function (T, c) {
      var sx = c.sx, hx = c.hx, hy = c.hy, r = { back: '', front: '', head: '' }, GD = '#ffd86b';
      r.back += '<path d="M' + (sx - 10) + ' 214Q' + (sx - 70) + ' 190 ' + (sx - 62) + ' 130Q' + (sx - 50) + ' 168 ' + (sx - 30) + ' 150Q' + (sx - 44) + ' 110 ' + (sx - 22) + ' 96Q' + (sx - 18) + ' 140 ' + sx + ' 120Q' + sx + ' 90 ' + (sx + 20) + ' 80Q' + (sx + 20) + ' 130 ' + (sx + 40) + ' 116Q' + (sx + 34) + ' 150 ' + (sx + 62) + ' 130Q' + (sx + 70) + ' 190 ' + (sx + 10) + ' 214Z" fill="#ff7a2c" opacity=".55"/><path d="M' + (sx - 6) + ' 206Q' + (sx - 40) + ' 180 ' + (sx - 30) + ' 150Q' + sx + ' 170 ' + (sx + 30) + ' 150Q' + (sx + 40) + ' 180 ' + (sx + 6) + ' 206Z" fill="' + GD + '" opacity=".6"/>';
      r.front += '<rect x="' + (sx - 28) + '" y="142" width="56" height="13" rx="3" fill="#7a1a10" stroke="' + GD + '" stroke-width="2"/><rect x="' + (sx - 13) + '" y="138" width="26" height="21" rx="5" fill="' + GD + '" stroke="#b8860b" stroke-width="2"/>' + star(sx, 148.5, 6, '#c4410c') + '<path d="M' + (sx + 26) + ' 148Q' + (sx + 48) + ' 150 ' + (sx + 52) + ' 176Q' + (sx + 42) + ' 162 ' + (sx + 24) + ' 156Z" fill="#c4410c"/>';
      r.head += '<path d="M' + (hx - 28) + ' ' + (hy - 14) + 'L' + (hx - 40) + ' ' + (hy - 8) + 'L' + (hx - 70) + ' ' + (hy - 20) + 'L' + (hx - 48) + ' ' + (hy - 2) + 'L' + (hx - 66) + ' ' + (hy + 12) + 'L' + (hx - 34) + ' ' + (hy + 2) + 'Z" fill="#e0432e" stroke="#7a1a10" stroke-width="1.4"/><path d="M' + (hx - 24) + ' ' + (hy - 28) + 'Q' + (hx - 30) + ' ' + (hy - 52) + ' ' + (hx - 12) + ' ' + (hy - 62) + 'Q' + (hx - 14) + ' ' + (hy - 44) + ' ' + (hx - 6) + ' ' + (hy - 34) + 'Q' + (hx + 2) + ' ' + (hy - 64) + ' ' + (hx + 16) + ' ' + (hy - 72) + 'Q' + (hx + 16) + ' ' + (hy - 48) + ' ' + (hx + 24) + ' ' + (hy - 30) + 'Z" fill="#ff7a2c" opacity=".92"/>';
      if (T >= 9) { r.back += '<path d="M' + (sx - 60) + ' 232C' + (sx - 100) + ' 190 ' + (sx - 20) + ' 190 ' + (sx - 50) + ' 150S' + (sx + 70) + ' 150 ' + (sx + 40) + ' 100S' + (sx - 10) + ' 70 ' + (sx + 20) + ' 46" stroke="#2fd0a0" stroke-width="16" fill="none" stroke-linecap="round" opacity=".85"/><path d="M' + (sx - 60) + ' 232C' + (sx - 100) + ' 190 ' + (sx - 20) + ' 190 ' + (sx - 50) + ' 150S' + (sx + 70) + ' 150 ' + (sx + 40) + ' 100S' + (sx - 10) + ' 70 ' + (sx + 20) + ' 46" stroke="#b6ffe8" stroke-width="3" stroke-dasharray="2 9" fill="none" stroke-linecap="round"/><g transform="translate(' + (sx + 22) + ' 40)"><path d="M-16 6Q-6 -18 14 -10 22 -4 20 6 14 0 6 2 -2 6 -16 6Z" fill="#2fd0a0" stroke="#0f7a5a" stroke-width="1.6"/><circle cx="8" cy="-4" r="2.8" fill="#fff"/><path d="M-4 -12 -8 -26M6 -14 8 -28" stroke="#b6ffe8" stroke-width="2.4" stroke-linecap="round"/></g>';
        r.front += '<g stroke="#fff3a0" stroke-width="2.6" fill="none" stroke-linecap="round"><path d="M' + (sx - 52) + ' 120l8 -14 -4 12 10 -6"/><path d="M' + (sx + 52) + ' 168l-8 -14 4 12 -10 -6"/></g>'; }
      return r;
    }
  };
  var DET = {
    warrior: function (c) {
      var t = c.t, hx = c.hx, hy = c.hy, sx = c.sx, g = GOLD[t], r = { back: '', front: '', head: '' };
      if (t >= 7) r.back += wing(sx, 112, 1.15, '#ffe9a0', -1, 5) + wing(sx, 112, 1.15, '#ffe9a0', 1, 5);
      else if (t >= 5) r.back += wing(sx, 114, .8, '#e8f4ff', -1, 4) + wing(sx, 114, .8, '#e8f4ff', 1, 4);
      if (t >= 1) r.front += '<path d="M' + (sx - 16) + ' 150L' + (sx - 20) + ' ' + (178 + t * 2) + 'L' + (sx - 6) + ' ' + (172 + t * 2) + 'L' + sx + ' ' + (180 + t * 2) + 'L' + (sx + 6) + ' ' + (172 + t * 2) + 'L' + (sx + 20) + ' ' + (178 + t * 2) + 'L' + (sx + 16) + ' 150Z" fill="' + (t >= 3 ? shade(c.m, -.1) : c.d) + '"/>';
      if (t >= 2) r.front += '<path d="M' + (sx - 22) + ' 104Q' + sx + ' 98 ' + (sx + 22) + ' 104L' + (sx + 18) + ' 114H' + (sx - 18) + 'Z" fill="#aab2ba"/><path d="M' + (sx - 14) + ' 108v4M' + (sx - 7) + ' 108v4M' + sx + ' 108v4M' + (sx + 7) + ' 108v4M' + (sx + 14) + ' 108v4" stroke="#7c848c" stroke-width="1.6"/>';
      if (t >= 3) r.front += '<path d="M' + (sx - 30) + ' 104l-6-14 12 8zM' + (sx + 30) + ' 104l6-14-12 8z" fill="' + g + '"/>';
      if (t >= 6) r.front += '<path d="M' + (sx - 36) + ' 106l-4-22 14 14zM' + (sx + 36) + ' 106l4-22-14 14z" fill="' + shade(g, -.1) + '"/><circle cx="' + sx + '" cy="128" r="9" fill="#e8f4ff" stroke="' + g + '" stroke-width="2.4"/><path d="M' + sx + ' 121v14M' + (sx - 7) + ' 128h14" stroke="' + g + '" stroke-width="2.4"/>';
      if (t === 1) r.head += '<path d="M' + (hx - 26) + ' ' + (hy - 4) + 'H' + (hx + 26) + '" stroke="#c23a30" stroke-width="5"/><path d="M' + (hx + 24) + ' ' + (hy - 4) + 'l14 6-4-10zM' + (hx + 24) + ' ' + (hy - 4) + 'l12 12-2-14z" fill="#c23a30"/>';
      if (t >= 4) r.head += '<path d="M' + (hx - 24) + ' ' + (hy - 14) + 'Q' + (hx - 50) + ' ' + (hy - 20) + ' ' + (hx - 44) + ' ' + (hy - 50) + 'Q' + (hx - 36) + ' ' + (hy - 30) + ' ' + (hx - 20) + ' ' + (hy - 26) + 'Z" fill="#f1ead3" stroke="' + INK + '"/><path d="M' + (hx + 24) + ' ' + (hy - 14) + 'Q' + (hx + 50) + ' ' + (hy - 20) + ' ' + (hx + 44) + ' ' + (hy - 50) + 'Q' + (hx + 36) + ' ' + (hy - 30) + ' ' + (hx + 20) + ' ' + (hy - 26) + 'Z" fill="#f1ead3" stroke="' + INK + '"/>';
      if (t >= 5) r.head += '<ellipse cx="' + hx + '" cy="' + (hy - 48) + '" rx="26" ry="6" fill="none" stroke="#fff3c4" stroke-width="4"/><ellipse cx="' + hx + '" cy="' + (hy - 48) + '" rx="26" ry="6" fill="none" stroke="#ffd86b" stroke-width="1.6"/>';
      if (t >= 7) r.head += '<path d="M' + (hx - 20) + ' ' + (hy - 28) + 'l5-14 6 9 5-12 5 12 6-9 5 14z" fill="#ffd86b" stroke="#b8860b"/>';
      return r;
    },
    archer: function (c) {
      var t = c.t, hx = c.hx, hy = c.hy, sx = c.sx, g = GOLD[t], r = { back: '', front: '', head: '' };
      if (t >= 7) r.back += wing(sx, 118, 1, '#bfe8d0', -1, 4, .45) + wing(sx, 118, 1, '#bfe8d0', 1, 4, .45);
      if (t >= 4) r.back += '<path d="M' + (sx - 18) + ' 112Q' + (sx - 60) + ' 108 ' + (sx - 84) + ' 132Q' + (sx - 56) + ' 124 ' + (sx - 80) + ' 150Q' + (sx - 48) + ' 138 ' + (sx - 66) + ' 168Q' + (sx - 30) + ' 140 ' + (sx - 16) + ' 140Z" fill="' + (t >= 7 ? '#cfeee0' : '#e8e0c0') + '" opacity=".75"/>';
      if (t >= 2) r.front += '<path d="M' + (sx - 24) + ' 104Q' + sx + ' 94 ' + (sx + 24) + ' 104L' + (sx + 20) + ' 120Q' + sx + ' 112 ' + (sx - 20) + ' 120Z" fill="' + (t >= 5 ? '#f1ead3' : '#8a6a3c') + '"/>' + (t >= 5 ? '' : '<path d="M' + (sx - 18) + ' 106l2 8M' + (sx - 10) + ' 104l1 9M' + (sx - 2) + ' 103v10M' + (sx + 6) + ' 104l-1 9M' + (sx + 14) + ' 106l-2 8" stroke="#5a4020" stroke-width="1.5"/>');
      if (t >= 3) r.front += '<path d="M' + (sx - 21) + ' 134H' + (sx + 21) + 'M' + (sx - 21) + ' 140H' + (sx + 21) + '" stroke="#5a4020" stroke-width="1.6"/><rect x="' + (sx + 10) + '" y="150" width="9" height="16" rx="3" fill="#6b4423"/><path d="M' + (sx + 12) + ' 150v-8M' + (sx + 16) + ' 150v-10" stroke="#d8d2c0" stroke-width="2"/>';
      if (t >= 1) r.head += '<path d="M' + (hx + 16) + ' ' + (hy - 24) + 'Q' + (hx + 46) + ' ' + (hy - 50 - t * 2) + ' ' + (hx + 40) + ' ' + (hy - 14) + 'Q' + (hx + 32) + ' ' + (hy - 30) + ' ' + (hx + 16) + ' ' + (hy - 24) + 'Z" fill="' + (t >= 4 ? '#7be0a8' : '#d8d2c0') + '"/>';
      if (t >= 5) r.head += '<path d="M' + (hx - 18) + ' ' + (hy - 24) + 'L' + (hx - 30) + ' ' + (hy - 52) + 'M' + (hx - 26) + ' ' + (hy - 40) + 'L' + (hx - 40) + ' ' + (hy - 44) + 'M' + (hx + 18) + ' ' + (hy - 24) + 'L' + (hx + 30) + ' ' + (hy - 52) + 'M' + (hx + 26) + ' ' + (hy - 40) + 'L' + (hx + 40) + ' ' + (hy - 44) + '" stroke="#e8e0c0" stroke-width="4" stroke-linecap="round"/>';
      if (t >= 6) r.head += '<circle cx="' + (hx + 11) + '" cy="' + (hy + 2) + '" r="10" fill="#9fe6ff" opacity=".35" stroke="' + g + '" stroke-width="2.4"/><path d="M' + (hx + 21) + ' ' + (hy + 2) + 'L' + (hx + 30) + ' ' + (hy - 6) + '" stroke="' + g + '" stroke-width="2.4"/>';
      if (t >= 7) r.head += '<path d="M' + (hx - 28) + ' ' + (hy - 30) + 'Q' + hx + ' ' + (hy - 52) + ' ' + (hx + 28) + ' ' + (hy - 30) + '" fill="none" stroke="#bfe8d0" stroke-width="3" opacity=".9"/><circle cx="' + hx + '" cy="' + (hy - 44) + '" r="3.4" fill="#fff"/>';
      return r;
    },
    wizard: function (c) {
      var t = c.t, hx = c.hx, hy = c.hy, sx = c.sx, g = GOLD[t], M = c.m, r = { back: '', front: '', head: '' };
      if (t >= 7) r.back += '<g fill="#fff" opacity=".9"><circle cx="' + (sx - 44) + '" cy="150" r="2"/><circle cx="' + (sx + 46) + '" cy="132" r="2.4"/><circle cx="' + (sx - 30) + '" cy="196" r="1.8"/><circle cx="' + (sx + 36) + '" cy="206" r="2"/></g>';
      if (t >= 4) r.back += '<ellipse cx="' + sx + '" cy="150" rx="58" ry="14" fill="none" stroke="' + g + '" stroke-width="2" stroke-dasharray="3 7" opacity=".8" transform="rotate(-12 ' + sx + ' 150)"/><g fill="' + g + '" opacity=".9"><circle cx="' + (sx - 56) + '" cy="162" r="3"/><circle cx="' + (sx + 54) + '" cy="136" r="3"/><circle cx="' + sx + '" cy="164" r="2.4"/></g>';
      if (t >= 2) r.front += '<path d="M' + (sx - 24) + ' 104Q' + sx + ' 134 ' + (sx + 24) + ' 104L' + (sx + 30) + ' 112Q' + sx + ' 148 ' + (sx - 30) + ' 112Z" fill="' + shade(M, .2) + '" stroke="' + g + '"/>';
      if (t >= 3) r.front += '<path d="M' + (sx - 30) + ' 190q8-8 16 0t16 0t16 0t16 0" fill="none" stroke="' + g + '" stroke-width="2.4"/><path d="M' + (sx - 18) + ' 160l3 6 6 1-5 4 1 6-5-3-5 3 1-6-5-4 6-1z" fill="' + g + '" opacity=".8"/>';
      if (t >= 6) r.front += '<g transform="translate(' + (sx + 44) + ' 98)"><rect x="-10" y="-8" width="20" height="16" rx="2" fill="#7a2a4a" stroke="' + g + '" stroke-width="1.8"/><path d="M0 -8V8" stroke="' + g + '" stroke-width="1.4"/><circle cx="0" cy="-14" r="3" fill="#fff" opacity=".8"/></g>';
      if (t >= 5) r.head += '<g fill="' + g + '"><path d="M' + (hx - 24) + ' ' + (hy - 12) + 'q-16-8-14-26 8 10 18 14z"/><path d="M' + (hx + 24) + ' ' + (hy - 12) + 'q16-8 14-26-8 10-18 14z"/></g>';
      if (t >= 7) r.head += '<g fill="#e9dcff" stroke="' + g + '"><path d="M' + (hx - 30) + ' ' + (hy - 64) + 'l5 8-5 8-5-8z"/><path d="M' + hx + ' ' + (hy - 80) + 'l6 10-6 10-6-10z"/><path d="M' + (hx + 30) + ' ' + (hy - 64) + 'l5 8-5 8-5-8z"/></g>';
      return r;
    },
    engineer: function (c) {
      var t = c.t, hx = c.hx, hy = c.hy, sx = c.sx, g = GOLD[t], r = { back: '', front: '', head: '' };
      if (t >= 4) r.back += '<rect x="' + (sx - 16) + '" y="118" width="12" height="34" rx="4" fill="#55616b"/><rect x="' + (sx + 4) + '" y="118" width="12" height="34" rx="4" fill="#55616b"/><path d="M' + (sx - 10) + ' 152l-4 ' + (18 + t * 3) + ' 8-6zM' + (sx + 10) + ' 152l-4 ' + (18 + t * 3) + ' 8-6z" fill="#ffb347" opacity=".9"/>';
      if (t >= 7) r.back += '<path d="M' + (sx - 16) + ' 112L' + (sx - 70) + ' 84 ' + (sx - 52) + ' 120 ' + (sx - 74) + ' 138 ' + (sx - 24) + ' 138ZM' + (sx + 16) + ' 112L' + (sx + 70) + ' 84 ' + (sx + 52) + ' 120 ' + (sx + 74) + ' 138 ' + (sx + 24) + ' 138Z" fill="#cfd8de" stroke="' + g + '" stroke-width="2"/>';
      if (t >= 1) r.front += '<path d="M' + (sx - 23) + ' 148H' + (sx + 23) + '" stroke="#55616b" stroke-width="3"/><rect x="' + (sx - 20) + '" y="150" width="8" height="14" rx="2" fill="#6b4423"/><path d="M' + (sx + 12) + ' 150l8 10-4 4-8-10z" fill="#9aa7b2"/>';
      if (t >= 2) r.front += '<path d="M' + (sx - 22) + ' 110l-10 20M' + (sx + 22) + ' 110l10 20" stroke="' + g + '" stroke-width="3"/><circle cx="' + (sx - 30) + '" cy="134" r="5" fill="#55616b" stroke="' + g + '" stroke-width="2"/>';
      if (t >= 6) r.front += '<rect x="' + (sx - 46) + '" y="96" width="22" height="16" rx="5" fill="#9aa7b2" stroke="' + g + '" stroke-width="2"/><rect x="' + (sx - 62) + '" y="100" width="18" height="7" rx="3" fill="#55616b"/><rect x="' + (sx + 24) + '" y="96" width="22" height="16" rx="5" fill="#9aa7b2" stroke="' + g + '" stroke-width="2"/>';
      if (t >= 3) r.head += '<path d="M' + (hx + 20) + ' ' + (hy - 24) + 'L' + (hx + 28) + ' ' + (hy - 52) + '" stroke="#9aa7b2" stroke-width="3"/><circle cx="' + (hx + 28) + '" cy="' + (hy - 54) + '" r="' + (t >= 5 ? 5 : 3.4) + '" fill="' + (t >= 5 ? '#ff6b6b' : '#9fe6ff') + '"/>';
      if (t >= 7) r.head += '<ellipse cx="' + hx + '" cy="' + (hy - 40) + '" rx="34" ry="8" fill="none" stroke="#9fe6ff" stroke-width="3" opacity=".9"/><ellipse cx="' + hx + '" cy="' + (hy - 40) + '" rx="34" ry="8" fill="none" stroke="#fff" stroke-width="1" opacity=".9"/>';
      return r;
    },
    striker: function (c) {
      var t = c.t, hx = c.hx, hy = c.hy, sx = c.sx, g = GOLD[t], M = c.m, r = { back: '', front: '', head: '' };
      if (t >= 7) r.back += '<path d="M' + (sx - 20) + ' 230Q' + (sx - 80) + ' 190 ' + (sx - 40) + ' 150Q' + (sx - 10) + ' 120 ' + (sx - 50) + ' 84Q' + (sx - 12) + ' 100 ' + (sx + 14) + ' 128Q' + (sx + 40) + ' 160 ' + (sx + 70) + ' 130Q' + (sx + 60) + ' 190 ' + (sx + 30) + ' 230Z" fill="#ffd86b" opacity=".4"/><circle cx="' + (sx - 50) + '" cy="82" r="8" fill="#ffd86b" opacity=".75"/>';
      else if (t >= 5) r.back += '<path d="M' + (sx - 30) + ' 210Q' + (sx - 60) + ' 150 ' + (sx - 30) + ' 100M' + (sx + 36) + ' 210Q' + (sx + 66) + ' 150 ' + (sx + 36) + ' 100" fill="none" stroke="' + M + '" stroke-width="5" stroke-linecap="round" opacity=".45"/>';
      if (t >= 2) r.front += '<path d="M' + (sx - 22) + ' 110H' + (sx + 22) + '" stroke="' + M + '" stroke-width="4"/>';
      if (t >= 3) r.front += '<path d="M' + (sx - 22) + ' 106L' + (sx + 20) + ' 150" stroke="' + BELT[t] + '" stroke-width="6" opacity=".95"/>';
      if (t >= 4) r.front += '<path d="M' + (sx + 14) + ' 148Q' + (sx + 34) + ' 170 ' + (sx + 26) + ' 190M' + (sx + 20) + ' 148Q' + (sx + 44) + ' 164 ' + (sx + 42) + ' 184" stroke="' + BELT[t] + '" stroke-width="4" fill="none" stroke-linecap="round"/>';
      if (t >= 6) r.front += '<path d="M' + (sx - 22) + ' 112Q' + (sx - 40) + ' 134 ' + (sx - 28) + ' 156" fill="none" stroke="#ffb347" stroke-width="3" opacity=".8"/><path d="M' + (sx + 22) + ' 112Q' + (sx + 40) + ' 134 ' + (sx + 28) + ' 156" fill="none" stroke="#ffb347" stroke-width="3" opacity=".8"/>';
      if (t >= 1) r.head += '<path d="M' + (hx - 30) + ' ' + (hy - 6) + 'l-18 ' + (6 + t) + 'M' + (hx - 30) + ' ' + (hy - 6) + 'l-14 ' + (16 + t) + '" stroke="' + (t >= 5 ? g : M) + '" stroke-width="5" stroke-linecap="round"/>';
      if (t >= 3) r.head += '<path d="M' + (hx - 6) + ' ' + (hy - 28) + 'l-4-12 8 6 4-14 4 14 8-6-4 12z" fill="#3a2a22"/>';
      if (t >= 5) r.head += '<circle cx="' + hx + '" cy="' + (hy - 16) + '" r="3.6" fill="' + g + '"/>';
      return r;
    }
  };

  function svg(cls, tier, pose, o) {
    o = o || {}; cls = KITS[cls] ? cls : 'warrior'; tier = Math.max(0, Math.min(9, tier | 0)); pose = POSE[pose] ? pose : 'idle';
    var C = I.CLASSES[cls], P = POSE[pose], t = Math.min(7, tier), T9 = tier, skin = o.skin || SKIN, sx = 100 + P.lean * .6, hx = 100 + P.lean, hy = 76 + (pose === 'lose' ? 26 : 0) + (pose === 'hit' ? -2 : 0);
    var ctx = { t: t, m: C.c, d: C.d, sx: sx, hx: hx, hy: hy, eyes: P.eyes, bx: P.B[0], by: P.B[1] }, K = KITS[cls](ctx), DT = DET[cls](ctx), XT = T9 >= 8 ? EXT[cls](T9, ctx) : null, id = 'hc' + (o.id || cls + T9 + pose), out = '';
    if (XT) { DT.back = XT.back + DT.back; DT.front += XT.front; DT.head += XT.head; }
    var gnd = 238, shY = pose === 'lose' ? 232 : 238;
    var anim = (o.anim === undefined ? (o.size || 200) >= 140 : !!o.anim), seed = Math.abs(((id + '').split('').reduce(function (h, c2) { return h * 31 + c2.charCodeAt(0) | 0; }, 7))) % 100;
    var CL = (o.cos && w.HubCos) ? w.HubCos.layers(cls, o.cos, { hx: hx, hy: hy, sx: sx, gx: 100 + P.lean * .5, fx: P.F[0], fy: P.F[1], wa: K.wAng[pose], atk: pose === 'attack', anim: anim }) : { aura: '', back: '', chest: '', head: '', weapon: '' };
    // aura
    if (t >= 5) out += '<defs><radialGradient id="' + id + 'a"><stop offset="0" stop-color="' + C.c + '" stop-opacity=".5"/><stop offset="1" stop-color="' + C.c + '" stop-opacity="0"/></radialGradient></defs><circle cx="100" cy="140" r="' + (t >= 7 ? 112 : 96) + '" fill="url(#' + id + 'a)"/>';
    if (T9 >= 8) out += '<g class="ca-spark"><circle cx="100" cy="140" r="104" fill="none" stroke="' + C.c + '" stroke-width="2" stroke-dasharray="2 8" opacity=".75"/>' + (T9 >= 9 ? '<circle cx="100" cy="140" r="118" fill="none" stroke="#ffe9a0" stroke-width="1.6" stroke-dasharray="10 6" opacity=".7"/><path d="M100 14 108 40 134 32 118 54 142 70 114 72 112 100 100 78 88 100 86 72 58 70 82 54 66 32 92 40Z" fill="' + C.c + '" opacity=".16"/>' : '') + '</g>';
    out += '<ellipse cx="' + (100 + P.lean * .5) + '" cy="' + shY + '" rx="46" ry="8" fill="#000" opacity=".22"/>';
    out += '<g class="ca-aura">' + CL.aura + '</g>';
    out += '<g class="ca-back" style="transform-origin:100px 130px">' + (K.back || '') + DT.back + CL.back + '</g>';
    // legs
    var legC = shade(C.d, -.15), boot = '#4a3a30', lx = 90 + P.lean * .3, rx = 110 + P.lean * .3;
    if (cls === 'wizard') { /* robe hides legs; show shoes */ out += '<ellipse cx="' + (sx - 12) + '" cy="226" rx="12" ry="6" fill="' + boot + '"/><ellipse cx="' + (sx + 14) + '" cy="226" rx="12" ry="6" fill="' + boot + '"/>'; }
    else if (P.legs === 'stand') out += limb(lx, 158, lx - 2, 226, 14, legC) + limb(rx, 158, rx + 2, 226, 14, legC) + '<ellipse cx="' + (lx - 4) + '" cy="231" rx="13" ry="6.5" fill="' + boot + '"/><ellipse cx="' + (rx + 4) + '" cy="231" rx="13" ry="6.5" fill="' + boot + '"/>';
    else if (P.legs === 'lunge') out += limb(lx, 158, 70, 228, 14, legC) + limb(rx, 158, 142, 214, 14, legC, 6) + '<ellipse cx="66" cy="232" rx="13" ry="6.5" fill="' + boot + '"/><ellipse cx="148" cy="218" rx="13" ry="6.5" fill="' + boot + '"/>';
    else if (P.legs === 'back') out += limb(lx, 158, 70, 226, 14, legC) + limb(rx, 158, 104, 226, 14, legC) + '<ellipse cx="64" cy="231" rx="13" ry="6.5" fill="' + boot + '"/><ellipse cx="102" cy="231" rx="13" ry="6.5" fill="' + boot + '"/>';
    else out += limb(lx, 166, 66, 226, 14, legC) + limb(rx, 166, 124, 212, 14, legC, 8) + '<ellipse cx="62" cy="231" rx="13" ry="6.5" fill="' + boot + '"/><ellipse cx="132" cy="226" rx="13" ry="6.5" fill="' + boot + '"/>';
    // back arm (behind torso) holds offhand
    var shB = [sx - 22, 112], shF = [sx + 22, 112], armC = (cls === 'engineer' && K.metalBack) ? '#9aa7b2' : (cls === 'striker' ? skin : shade(C.c, -.1));
    var B = P.B, F = P.F;
    out += '<g class="ca-up" style="transform-origin:100px 238px">';
    out += limb(shB[0], shB[1], B[0], B[1], 12, armC, 6);
    out += K.torso + DT.front;
    // head
    out += '<g class="ca-hd" style="transform-origin:' + hx + 'px ' + (hy + 22) + 'px">';
    out += '<rect x="' + (hx - 8) + '" y="' + (hy + 18) + '" width="16" height="14" fill="' + skin + '"/><circle cx="' + hx + '" cy="' + hy + '" r="26" fill="' + skin + '"/>';
    if (!K.hideEyes) out += '<g class="ca-face" style="transform-origin:' + hx + 'px ' + (hy - 2) + 'px">' + face(hx, hy, P.eyes) + '</g>'; else out += '<path d="M' + (hx - 5) + ' ' + (hy + 12) + 'Q' + hx + ' ' + (P.eyes === 'happy' ? hy + 18 : hy + 15) + ' ' + (hx + 5) + ' ' + (hy + 12) + '" stroke="#5a3a28" stroke-width="2" fill="none" stroke-linecap="round"/>';
    out += K.head + DT.head;
    out += CL.chest + CL.head;
    out += '</g>';
    if (pose === 'hit') out += '<path d="M' + (hx - 18) + ' ' + (hy - 30) + 'l4 9M' + (hx + 4) + ' ' + (hy - 34) + 'l1 9M' + (hx + 24) + ' ' + (hy - 28) + 'l-4 8" stroke="#fff" stroke-width="3" stroke-linecap="round"/>';
    if (pose === 'lose') out += '<g fill="#f1c65a"><path d="M' + (hx - 20) + ' ' + (hy - 34) + 'l2 4 4 .5-3 3 1 4-4-2-4 2 1-4-3-3 4-.5z"/><path d="M' + (hx + 16) + ' ' + (hy - 42) + 'l2 4 4 .5-3 3 1 4-4-2-4 2 1-4-3-3 4-.5z"/></g>';
    // offhand + front arm with weapon
    out += K.offhand ? K.offhand(B[0], B[1], pose) : '';
    out += '<g class="ca-fa" style="transform-origin:' + shF[0] + 'px ' + shF[1] + 'px">';
    out += limb(shF[0], shF[1], F[0], F[1], 12, armC, -6);
    /* an equipped weapon cosmetic replaces the class weapon (strikers keep their fists, which are their hands) */
    out += (CL.weapon && cls !== 'striker') ? '' : K.weapon(F[0], F[1], K.wAng[pose], pose);
    out += CL.weapon;
    if (cls !== 'striker') out += '<circle cx="' + F[0] + '" cy="' + F[1] + '" r="6" fill="' + (cls === 'engineer' && K.metalBack ? '#9aa7b2' : skin) + '"/>';
    out += '</g>';
    out += K.fx(pose);
    out += '</g>';
    if (pose === 'win') out += '<g fill="#fff"><path d="M30 60l3 6 6 1-5 4 2 7-6-4-6 4 2-7-5-4 6-1z" opacity=".9"/><path d="M168 36l2 4 4 .5-3 3 1 4-4-2-4 2 1-4-3-3 4-.5z"/><path d="M176 96l2 4 4 .5-3 3 1 4-4-2-4 2 1-4-3-3 4-.5z"/></g>';
    if (t >= 7) out += '<g class="ca-spark" fill="' + GOLD[7] + '"><circle cx="34" cy="120" r="2.6"/><circle cx="172" cy="180" r="2.6"/><circle cx="26" cy="190" r="2"/><circle cx="176" cy="130" r="2"/></g>';
    var size = o.size || 200, flip = o.flip ? ' transform="translate(200 0) scale(-1 1)"' : '';
    return '<svg class="hchar' + (anim ? ' ca' : '') + '" data-pose="' + pose + '" data-cls="' + cls + '" data-t="' + T9 + '" style="--cs:-' + (seed / 10).toFixed(1) + 's" width="' + Math.round(size * 1.2) + '" height="' + Math.round(size * 1.4) + '" viewBox="-20 -20 240 280" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="' + C.n + ' character"><g' + flip + '>' + out + '</g></svg>';
  }

  /* ---------- animation: CSS keyframes on grouped layers (see .ca-* groups in svg()) ---------- */
  var CSS = [
    '.hchar.ca{overflow:visible}','.hchar.ca *{transform-box:view-box}',
    '.hchar.ca .ca-up{animation:ca-breathe 3.4s ease-in-out var(--cs,0s) infinite}',
    '.hchar.ca .ca-hd{animation:ca-look 7.3s ease-in-out var(--cs,0s) infinite}',
    '.hchar.ca .ca-fa{animation:ca-arm 4.7s ease-in-out var(--cs,0s) infinite}',
    '.hchar.ca .ca-back{animation:ca-sway 5.3s ease-in-out var(--cs,0s) infinite}',
    '.hchar.ca .ca-face{animation:ca-blink 4.1s linear var(--cs,0s) infinite}',
    '.hchar.ca .ca-aura{animation:ca-aura 2.8s ease-in-out infinite;transform-origin:100px 150px}',
    '.hchar.ca .ca-spark{animation:ca-spark 2.2s ease-in-out infinite}',
    '.hchar.ca[data-pose=idle]{animation:ca-shift 9.1s ease-in-out var(--cs,0s) infinite;transform-origin:100px 238px}',
    /* attack: wind-up, strike, impact hold, recover */
    '.hchar.ca[data-pose=attack] .ca-up{animation:ca-lunge 1.5s cubic-bezier(.3,.1,.2,1) both}',
    '.hchar.ca[data-pose=attack] .ca-hd{animation:ca-headatk 1.5s ease-out both}',
    '.hchar.ca[data-pose=attack] .ca-back{animation:ca-flare 1.5s ease-out both}',
    '.hchar.ca[data-pose=attack] .ca-fa{animation:ca-swing 1.5s cubic-bezier(.25,.1,.2,1) both}',
    '.hchar.ca[data-pose=attack][data-cls=archer] .ca-fa,.hchar.ca[data-pose=attack][data-cls=engineer] .ca-fa{animation-name:ca-shoot}',
    '.hchar.ca[data-pose=attack][data-cls=wizard] .ca-fa{animation-name:ca-cast}',
    '.hchar.ca[data-pose=attack][data-cls=striker] .ca-fa{animation-name:ca-punch}',
    /* hit: recoil, stagger, recover; eyes squeeze shut */
    '.hchar.ca[data-pose=hit] .ca-up{animation:ca-recoil 1.3s ease-out both}',
    '.hchar.ca[data-pose=hit] .ca-hd{animation:ca-headhit 1.3s ease-out both}',
    '.hchar.ca[data-pose=hit] .ca-fa{animation:ca-armhit 1.3s ease-out both}',
    '.hchar.ca[data-pose=hit] .ca-face{animation:none;transform:scaleY(.2)}',
    /* win: two hops with the weapon pumped overhead */
    '.hchar.ca[data-pose=win] .ca-up{animation:ca-hop 1.6s ease-in-out infinite}',
    '.hchar.ca[data-pose=win] .ca-fa{animation:ca-pump 1.6s ease-in-out infinite}',
    '.hchar.ca[data-pose=win] .ca-hd{animation:ca-cheer 1.6s ease-in-out infinite}',
    /* lose: slump and slow wobble */
    '.hchar.ca[data-pose=lose] .ca-up{animation:ca-slump 3.6s ease-in-out infinite}',
    '.hchar.ca[data-pose=lose] .ca-hd{animation:ca-droop 3.6s ease-in-out infinite}',
    '.hchar.ca[data-pose=lose] .ca-fa{animation:none}',
    '@keyframes ca-breathe{0%,100%{transform:translateY(0) scaleY(1)}50%{transform:translateY(-2.5px) scaleY(1.014)}}',
    '@keyframes ca-look{0%,18%,100%{transform:rotate(0)}30%,46%{transform:rotate(-3deg) translateX(-1px)}60%,76%{transform:rotate(2.5deg) translateX(1px)}}',
    '@keyframes ca-arm{0%,100%{transform:rotate(0)}35%{transform:rotate(3.5deg)}70%{transform:rotate(-2.5deg)}}',
    '@keyframes ca-sway{0%,100%{transform:rotate(0)}50%{transform:rotate(1.8deg)}}',
    '@keyframes ca-blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.12)}}',
    '@keyframes ca-aura{0%,100%{opacity:.55;transform:scale(1)}50%{opacity:1;transform:scale(1.06)}}',
    '@keyframes ca-spark{0%,100%{opacity:.25}50%{opacity:1}}',
    '@keyframes ca-shift{0%,100%{transform:translateX(0)}22%{transform:translateX(2.5px)}50%{transform:translateX(0)}74%{transform:translateX(-2.5px)}}',
    '@keyframes ca-lunge{0%{transform:translateX(0) rotate(0)}12%{transform:translateX(-8px) translateY(2px) rotate(-2deg)}28%{transform:translateX(-18px) rotate(-5deg)}40%{transform:translateX(30px) rotate(6deg)}46%{transform:translateX(33px) rotate(7deg)}60%{transform:translateX(24px) rotate(4deg)}75%{transform:translateX(10px) rotate(1.5deg)}88%{transform:translateX(-2px) rotate(0)}100%{transform:translateX(0) rotate(0)}}',
    '@keyframes ca-headatk{0%{transform:rotate(0)}12%{transform:rotate(3deg)}28%{transform:rotate(-7deg)}42%{transform:rotate(8deg) translateX(3px)}60%{transform:rotate(3deg)}80%{transform:rotate(-1deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-flare{0%{transform:rotate(0)}28%{transform:rotate(-5deg)}42%{transform:rotate(9deg)}56%{transform:rotate(4deg)}72%{transform:rotate(-2deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-swing{0%{transform:rotate(0)}12%{transform:rotate(-14deg)}30%{transform:rotate(-70deg)}42%{transform:rotate(40deg)}48%{transform:rotate(44deg)}62%{transform:rotate(28deg)}80%{transform:rotate(8deg)}92%{transform:rotate(-2deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-shoot{0%{transform:rotate(0) translateX(0)}12%{transform:rotate(-3deg) translateX(-6px)}30%{transform:rotate(-16deg) translateX(-20px)}42%{transform:rotate(7deg) translateX(16px)}58%{transform:rotate(3deg) translateX(9px)}78%{transform:rotate(1deg) translateX(3px)}100%{transform:rotate(0) translateX(0)}}',
    '@keyframes ca-cast{0%{transform:rotate(0)}12%{transform:rotate(-10deg)}32%{transform:rotate(-54deg) translateY(-14px)}44%{transform:rotate(24deg) translateX(12px)}60%{transform:rotate(16deg)}80%{transform:rotate(6deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-punch{0%{transform:rotate(0) translateX(0)}10%{transform:rotate(-6deg) translateX(-6px)}30%{transform:rotate(-28deg) translateX(-22px)}42%{transform:rotate(10deg) translateX(34px)}50%{transform:translateX(36px)}66%{transform:translateX(22px)}84%{transform:translateX(6px)}100%{transform:rotate(0) translateX(0)}}',
    '@keyframes ca-recoil{0%{transform:translateX(0) rotate(0)}10%{transform:translateX(-22px) rotate(-8deg)}22%{transform:translateX(-14px) rotate(-3deg)}34%{transform:translateX(-19px) rotate(-6deg)}48%{transform:translateX(-9px) rotate(-2deg)}64%{transform:translateX(-12px) rotate(-3deg)}82%{transform:translateX(-3px)}100%{transform:translateX(0) rotate(0)}}',
    '@keyframes ca-headhit{0%{transform:rotate(0)}10%{transform:rotate(-16deg) translateX(-4px)}30%{transform:rotate(-9deg)}50%{transform:rotate(-11deg)}72%{transform:rotate(-4deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-armhit{0%{transform:rotate(0)}10%{transform:rotate(24deg)}30%{transform:rotate(14deg)}50%{transform:rotate(18deg)}75%{transform:rotate(6deg)}100%{transform:rotate(0)}}',
    '@keyframes ca-hop{0%,100%{transform:translateY(0) scaleY(.98)}12%{transform:translateY(2px) scaleY(.95)}30%{transform:translateY(-24px) scaleY(1.04)}46%{transform:translateY(0) scaleY(.96)}58%{transform:translateY(3px) scaleY(.96)}72%{transform:translateY(-13px) scaleY(1.02)}86%{transform:translateY(0)}}',
    '@keyframes ca-pump{0%,100%{transform:rotate(0)}30%{transform:rotate(-28deg)}46%{transform:rotate(-8deg)}72%{transform:rotate(-18deg)}86%{transform:rotate(-4deg)}}',
    '@keyframes ca-cheer{0%,100%{transform:rotate(0)}30%{transform:rotate(-5deg)}70%{transform:rotate(5deg)}}',
    '@keyframes ca-slump{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(3px) rotate(-1.2deg)}}',
    '@keyframes ca-droop{0%,100%{transform:rotate(0)}50%{transform:rotate(5deg) translateY(2px)}}',
    '@media (prefers-reduced-motion:reduce){.hchar.ca *,.hchar.ca{animation:none!important}}'
  ].join('');
  (function () { try { var el = document.createElement('style'); el.id = 'hchar-anim'; el.textContent = CSS; document.head.appendChild(el); } catch (e) {} })();
  w.HubChars = { svg: svg, POSES: Object.keys(POSE) };
})(window);
