/* Animated cosmetics.  Loaded after hub-cos.js; replaces HubCos.layers with a version that
 *  1. wraps every cosmetic in an inner group with a motion preset (wings flap, capes sway, rings pulse, familiars hover...),
 *  2. adds procedural effect overlays (flames, embers, lightning, glints, glows, falling leaves/stars) for the effect items,
 *  3. adds a rarity sparkle to epic and legendary items.
 * Effects are only drawn when the character is animated (HubChars passes anim:true). Everything is CSS keyframes
 * in the character's own coordinate space; prefers-reduced-motion switches it all off. */
(function (w) {
  'use strict';
  var Cos = w.HubCos; if (!Cos) return;

  /* ---------- motion presets, by cosmetic id (anything not listed stays still) ---------- */
  var MOTION = {
    /* wings flap */
    warrior_dragonwings: 'flap', archer_wings: 'flap', archer_flamewings: 'flap', wizard_arcanewings: 'flap',
    /* cloth sways */
    warrior_cape: 'sway', wizard_starcloak: 'sway', wizard_constellation: 'sway', striker_shockcape: 'sway', archer_windcloak: 'flutter',
    warrior_banner: 'wave', engineer_solar: 'sway', engineer_mecharms: 'wave', striker_spiritdragon: 'coil', striker_rope: 'sway', striker_gloves: 'sway',
    /* floating companions */
    wizard_tome: 'hover', wizard_ghost: 'hover', engineer_drone: 'hover', archer_falcon: 'bob', wizard_owl: 'bob', wizard_orbs: 'hover',
    /* head */
    warrior_plume: 'flutter', archer_feather: 'flutter', archer_phoenixplume: 'tilt', striker_flamecrest: 'tilt', striker_dragonhair: 'tilt',
    engineer_propeller: 'buzz', engineer_antenna: 'blink', wizard_starhalo: 'twinkle', wizard_astral: 'twinkle', wizard_hatband: 'twinkle',
    warrior_laurel: 'bob', archer_leafcrown: 'bob',
    /* chest */
    warrior_phoenixmantle: 'tilt', engineer_core: 'beat', wizard_amulet: 'beat', wizard_runecollar: 'beat', warrior_medal: 'beat', archer_brooch: 'beat', wizard_healsash: 'beat',
    /* auras */
    warrior_embers: 'pulse', warrior_bloodmoon: 'pulse', warrior_thunder: 'flash', warrior_critsparks: 'twinkle', archer_leaffall: 'pulse', archer_gale: 'spin',
    archer_glade: 'twinkle', wizard_runecircle: 'shimmer', wizard_starfall: 'pulse', wizard_manamist: 'drift', engineer_sparks: 'flash', engineer_hologram: 'shimmer',
    engineer_orbitgears: 'spin', engineer_steam: 'drift', striker_dust: 'drift', striker_lightning: 'flash', striker_chirings: 'ring', striker_mats: 'pulse',
    /* weapons with a living part */
    wizard_crook: 'beat', wizard_moonstaff: 'beat', archer_vinebow: 'beat'
  };

  /* ---------- effect overlay builders (coordinates are in the cosmetic's own space) ---------- */
  function at(x, y, s, inner, cls) { return '<g transform="translate(' + x + ' ' + y + ')' + (s && s !== 1 ? ' scale(' + s + ')' : '') + '"><g class="' + cls + '">' + inner + '</g></g>'; }
  function flame(x, y, s, c1, c2, d) {
    return at(x, y, s, '<path d="M-8 0Q-15 -14 -5 -30Q-3 -17 3 -23Q11 -10 8 0Z" fill="' + c1 + '"/><path d="M-4 0Q-7 -9 -1 -17Q4 -9 4 0Z" fill="' + c2 + '"/>', 'cx-flick').replace('class="cx-flick"', 'class="cx-flick" style="animation-delay:' + (d || 0) + 's"');
  }
  function glow(x, y, r, c, op) { return at(x, y, 1, '<circle r="' + r + '" fill="' + c + '" opacity="' + (op || .32) + '"/>', 'cx-glow'); }
  function embers(x, y, spread, c, n) {
    var o = '';
    for (var i = 0; i < n; i++) { var dx = (i / Math.max(1, n - 1) - .5) * 2 * spread; o += '<circle class="cx-rise" cx="' + (x + dx).toFixed(1) + '" cy="' + y + '" r="' + (1.6 + (i % 3) * .5) + '" fill="' + c + '" style="animation-delay:' + (i * .37).toFixed(2) + 's"/>'; }
    return o;
  }
  function fall(x, y, spread, c, n, shape) {
    var o = '';
    for (var i = 0; i < n; i++) { var dx = (i / Math.max(1, n - 1) - .5) * 2 * spread; o += '<g transform="translate(' + (x + dx).toFixed(1) + ' ' + y + ')"><g class="cx-fall" style="animation-delay:' + (i * .6).toFixed(2) + 's">' + (shape === 'star' ? '<path d="M0 -4 1 -1 4 0 1 1 0 4-1 1-4 0-1-1Z" fill="' + c + '"/>' : '<ellipse rx="4" ry="2" fill="' + c + '" transform="rotate(' + (i * 40 - 60) + ')"/>') + '</g></g>'; }
    return o;
  }
  function bolt(x, y, rot, len, c, d) {
    var k = len / 4;
    return '<g transform="translate(' + x + ' ' + y + ') rotate(' + rot + ')"><path class="cx-flash" style="animation-delay:' + (d || 0) + 's" d="M0 0 ' + (k * .5) + ' ' + (-k) + ' ' + (-k * .4) + ' ' + (-k * 1.6) + ' ' + (k * .6) + ' ' + (-k * 2.8) + ' ' + (-k * .2) + ' ' + (-len) + '" fill="none" stroke="' + c + '" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/></g>';
  }
  function twinkle(x, y, s, c, d) { return at(x, y, s, '<path d="M0 -7 2 -2 7 0 2 2 0 7-2 2-7 0-2-2Z" fill="' + c + '"/>', 'cx-tw').replace('class="cx-tw"', 'class="cx-tw" style="animation-delay:' + (d || 0) + 's"'); }
  function glint(x1, y1, x2, y2, c, d) {
    return '<g transform="translate(' + x1 + ' ' + y1 + ')"><g class="cx-glint" style="--dx:' + (x2 - x1) + 'px;--dy:' + (y2 - y1) + 'px;animation-delay:' + (d || 0) + 's"><path d="M0 -6 1.6 -1.6 6 0 1.6 1.6 0 6-1.6 1.6-6 0-1.6-1.6Z" fill="' + c + '"/></g></g>';
  }
  function beam(x, y0, y1, c, wd) { return '<g transform="translate(' + x + ' 0)"><path class="cx-beam" d="M0 ' + y0 + 'V' + y1 + '" stroke="' + c + '" stroke-width="' + wd + '" stroke-linecap="round" fill="none"/></g>'; }

  /* ---------- overlays per cosmetic: [drawn behind the item, drawn in front of it] ---------- */
  var FX = {
    warrior_flameblade: [function () { return glow(0, -50, 26, '#ff8a3d', .28); }, function () { return flame(9, -58, .9, '#ff7a2f', '#ffd23f', 0) + flame(-9, -46, .7, '#ff7a2f', '#ffd23f', .25) + flame(0, -78, 1.1, '#ff9a3d', '#fff0a0', .1) + embers(0, -84, 14, '#ffb347', 5); }],
    warrior_moonblade: [function () { return glow(0, -52, 34, '#bfe6ff', .22); }, function () { return glint(0, -12, 0, -92, '#fff', 0) + twinkle(0, -102, .9, '#e8f6ff', .4); }],
    warrior_hammer: [null, function () { return bolt(-26, -66, -50, 22, '#ffe36a', 0) + bolt(26, -66, 50, 22, '#ffe36a', .7) + bolt(0, -80, 0, 18, '#fff6a8', 1.3); }],
    warrior_battleaxe: [null, function () { return glint(-20, -70, 20, -40, '#fff', 0); }],
    warrior_longsword: [null, function () { return glint(0, -12, 0, -72, '#fff', 0); }],
    warrior_bloodmoon: [null, function () { return embers(0, -40, 60, '#ff5a5a', 6); }],
    warrior_embers: [null, function () { return embers(0, -4, 56, '#ffb347', 8); }],
    warrior_dragonhelm: [null, function () { return embers(0, -30, 20, '#ffb347', 3); }],
    warrior_phoenixmantle: [null, function () { return embers(0, 112, 34, '#ffb347', 5); }],
    archer_flamewings: [null, function () { return embers(0, 80, 80, '#ffb347', 8); }],
    archer_leaffall: [null, function () { return fall(0, -170, 64, '#7bd07a', 6, 'leaf'); }],
    archer_glade: [null, function () { return embers(0, -10, 52, '#e8ff8a', 6); }],
    archer_sunbow: [function () { return glow(8, 0, 40, '#ffd54a', .22); }, function () { return twinkle(14, -34, .8, '#fff6bf', 0) + twinkle(14, 34, .7, '#fff6bf', .8); }],
    archer_crystalbow: [null, function () { return glint(4, -44, 26, 0, '#fff', 0) + glint(26, 0, 4, 44, '#d8f6ff', 1.1); }],
    archer_phoenixplume: [null, function () { return embers(26, -70, 12, '#ffb347', 4); }],
    wizard_dragonstaff: [function () { return glow(0, -72, 26, '#ff7a2f', .3); }, function () { return flame(0, -62, 1, '#ff7a2f', '#ffd54a', 0) + embers(0, -86, 12, '#ffb347', 4); }],
    wizard_starstaff: [null, function () { return fall(0, -88, 22, '#ffe9a0', 5, 'star') + twinkle(0, -70, .9, '#fff', .3); }],
    wizard_starfall: [null, function () { return fall(0, -150, 62, '#ffe9a0', 6, 'star'); }],
    wizard_orbs: [null, function () { return twinkle(-70, -110, .7, '#ffe9a0', 0) + twinkle(70, -110, .7, '#ffe9a0', .6); }],
    wizard_astral: [null, function () { return twinkle(-16, -50, .7, '#fff', 0) + twinkle(14, -58, .8, '#ffe9a0', .5); }],
    wizard_thirdeye: [null, function () { return glow(0, -12, 12, '#b080ff', .35); }],
    engineer_tesla: [function () { return glow(0, -78, 24, '#5ae3ff', .25); }, function () { return bolt(0, -78, -70, 26, '#9af0ff', 0) + bolt(0, -78, 70, 26, '#9af0ff', .5) + bolt(0, -88, 0, 22, '#dffaff', 1); }],
    engineer_plasma: [function () { return glow(0, -84, 18, '#5ae3ff', .35); }, function () { return embers(0, -90, 8, '#9af0ff', 3); }],
    engineer_lasertorch: [function () { return glow(0, -96, 16, '#ff4a6a', .3); }, function () { return beam(0, -54, -96, '#ffd0da', 1.4) + embers(0, -98, 8, '#ff9ab0', 3); }],
    engineer_goldwrench: [null, function () { return glint(0, 14, 0, -50, '#fff', 0); }],
    engineer_jetpack: [null, function () { return flame(-19, 168, 1.1, '#ff9a3d', '#9af0ff', 0).replace('<g class="cx-flick"', '<g class="cx-flick cx-down"') + flame(19, 168, 1.1, '#ff9a3d', '#9af0ff', .15).replace('<g class="cx-flick"', '<g class="cx-flick cx-down"'); }],
    engineer_holovisor: [null, function () { return glint(-26, 4, 26, 4, '#9af0ff', 0); }],
    engineer_core: [function () { return glow(0, 130, 20, '#5ae3ff', .4); }, null],
    engineer_steam: [null, function () { return embers(0, -10, 48, '#fff', 5); }],
    striker_flamefists: [function () { return glow(0, -14, 26, '#ff7a2f', .3); }, function () { return flame(0, -8, 1.25, '#ff7a2f', '#ffd54a', 0) + embers(0, -34, 10, '#ffb347', 4); }],
    striker_goldgloves: [null, function () { return glint(-9, -9, 9, 9, '#fff', 0) + twinkle(14, -14, .8, '#fff6bf', .6); }],
    striker_flamecrest: [null, function () { return embers(0, -70, 12, '#ffb347', 3); }],
    striker_dragonhair: [null, function () { return twinkle(0, -64, .8, '#fff6bf', 0); }],
    striker_lightning: [null, function () { return bolt(-60, -10, -12, 50, '#ffe36a', .2) + bolt(62, -10, 10, 50, '#ffe36a', .9); }],
    striker_spiritdragon: [null, function () { return twinkle(-44, 140, .8, '#ffe9a0', 0); }]
  };

  /* epic / legendary items get a rarity glint wherever the slot is */
  var SPARK = { head: [[18, -52], [-22, -44]], back: [[-46, 130], [48, 150]], chest: [[16, 122], [-16, 150]], aura: [[-60, -70], [58, -110]], weapon: [[10, -60], [-8, -30]] };
  function rarity(c) {
    if (c.rarity !== 'epic' && c.rarity !== 'legendary') return '';
    var p = SPARK[c.slot], col = c.rarity === 'legendary' ? '#fff3b0' : '#e8dcff', o = twinkle(p[0][0], p[0][1], .8, col, 0);
    if (c.rarity === 'legendary') o += twinkle(p[1][0], p[1][1], .65, col, 1.2);
    return o;
  }

  /* ---------- CSS ---------- */
  var CSS = [
    '.hchar.ca .cx{transform-box:view-box}',
    '.hchar .cx[class*=" cm-"]{transform-box:view-box}',
    '.hchar .cx-flick,.hchar .cx-glow,.hchar .cx-tw,.hchar .cx-glint,.hchar .cx-flash,.hchar .cx-rise,.hchar .cx-fall,.hchar .cx-beam{transform-box:view-box}',
    '.hchar.ca .cm-flap{transform-origin:0 112px;animation:cx-flap 1.7s ease-in-out infinite}',
    '.hchar.ca .cm-sway{transform-origin:0 108px;animation:cx-sway 4.2s ease-in-out infinite}',
    '.hchar.ca .cm-flutter{transform-origin:0 100px;animation:cx-flutter 2.3s ease-in-out infinite}',
    '.hchar.ca .cx.cm-hflut{transform-box:fill-box;transform-origin:50% 100%;animation:cx-hflut 2.8s ease-in-out infinite}',
    '.hchar.ca .cm-wave{transform-origin:30px 90px;animation:cx-wave 2.6s ease-in-out infinite}',
    '.hchar.ca .cm-coil{transform-origin:0 160px;animation:cx-coil 4.8s ease-in-out infinite}',
    '.hchar.ca .cm-hover{animation:cx-hover 3.1s ease-in-out infinite}',
    '.hchar.ca .cm-bob{animation:cx-bob 2.6s ease-in-out infinite}',
    '.hchar.ca .cm-buzz{transform-origin:0 -34px;animation:cx-buzz .22s linear infinite}',
    '.hchar.ca .cm-blink{animation:cx-blink 1.6s steps(1) infinite}',
    '.hchar.ca .cm-twinkle{animation:cx-twinkle 2.4s ease-in-out infinite}',
    '.hchar.ca .cm-beat{animation:cm-beat 2.8s ease-in-out infinite}',
    '.hchar.ca .cm-tilt{animation:cm-tilt 3.6s ease-in-out infinite}',
    '.hchar.ca .cx-flick{animation:cx-flick .5s ease-in-out infinite alternate}',
    '.hchar.ca .cm-pulse{transform-origin:0 -50px;animation:cx-pulse 3.2s ease-in-out infinite}',
    '.hchar.ca .cm-shimmer{transform-origin:0 0;animation:cx-shimmer 3s ease-in-out infinite}',
    '.hchar.ca .cm-spin{transform-origin:0 -90px;animation:cx-spin 16s linear infinite}',
    '.hchar.ca .cm-drift{animation:cx-drift 5s ease-in-out infinite}',
    '.hchar.ca .cm-ring{transform-origin:0 0;animation:cx-ring 2.4s ease-out infinite}',
    '.hchar.ca .cm-flash{animation:cx-flashall .9s steps(1) infinite}',
    '.hchar.ca .cm-glowo{animation:cx-glowo 2.4s ease-in-out infinite}',
    /* overlay particles */
    '.hchar.ca .cx-glow{animation:cx-glowp 2.2s ease-in-out infinite}',
    '.hchar.ca .cx-flick{transform-origin:0 0}',
    '.hchar.ca .cx-down{transform:scaleY(-1)}',
    '.hchar.ca .cx-tw{transform-origin:0 0;animation:cx-tw 2.2s ease-in-out infinite}',
    '.hchar.ca .cx-glint{animation:cx-glint 2.8s ease-in-out infinite}',
    '.hchar.ca .cx-flash{animation:cx-flash 1.6s steps(1) infinite}',
    '.hchar.ca .cx-rise{animation:cx-rise 2s ease-out infinite}',
    '.hchar.ca .cx-fall{animation:cx-fall 3.2s linear infinite}',
    '.hchar.ca .cx-beam{animation:cx-beam .5s ease-in-out infinite alternate}',
    /* actions intensify the effects */
    '.hchar.ca[data-pose=attack] .cx-flick{animation-duration:.14s;transform:scale(1.5)}',
    '.hchar.ca[data-pose=attack] .cx-glow{animation-duration:.4s}',
    '.hchar.ca[data-pose=attack] .cx-flash{animation-duration:.35s}',
    '.hchar.ca[data-pose=attack] .cx-rise{animation-duration:.8s}',
    '.hchar.ca[data-pose=attack] .cx-tw,.hchar.ca[data-pose=win] .cx-tw{animation-duration:.7s}',
    '.hchar.ca[data-pose=win] .cx-glint{animation-duration:1.2s}',
    '.hchar.ca[data-pose=lose] .hcos{opacity:.7}',
    '@keyframes cx-flap{0%,100%{transform:scaleX(1) skewY(0)}45%{transform:scaleX(.74) skewY(2deg)}70%{transform:scaleX(1.06)}}',
    '@keyframes cx-sway{0%,100%{transform:rotate(0) skewX(0)}50%{transform:rotate(2.2deg) skewX(-2deg)}}',
    '@keyframes cx-hflut{0%,100%{transform:rotate(0) skewX(0)}35%{transform:rotate(1.4deg) skewX(-1.5deg)}70%{transform:rotate(-1deg) skewX(1deg)}}',
    '@keyframes cx-flutter{0%,100%{transform:rotate(0) skewX(0)}30%{transform:rotate(3deg) skewX(-4deg)}65%{transform:rotate(-1.5deg) skewX(3deg)}}',
    '@keyframes cx-wave{0%,100%{transform:rotate(0) skewY(0)}50%{transform:rotate(3deg) skewY(4deg)}}',
    '@keyframes cx-coil{0%,100%{transform:rotate(-2deg) scaleY(1)}50%{transform:rotate(3deg) scaleY(1.03)}}',
    '@keyframes cx-hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}',
    '@keyframes cx-bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}',
    '@keyframes cx-buzz{0%{transform:scaleX(1)}50%{transform:scaleX(.35)}100%{transform:scaleX(1)}}',
    '@keyframes cx-blink{0%,60%{opacity:1}70%{opacity:.25}100%{opacity:1}}',
    '@keyframes cx-twinkle{0%,100%{opacity:.55}50%{opacity:1}}',
    '@keyframes cx-flick{0%{transform:scale(1,1) skewX(0)}100%{transform:scale(.92,1.1) skewX(4deg)}}',
    '@keyframes cx-pulse{0%,100%{opacity:.78}50%{opacity:1}}',
    '@keyframes cm-beat{0%,100%{opacity:.88;filter:brightness(1)}50%{opacity:1;filter:brightness(1.22)}}',
    '@keyframes cm-tilt{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.8deg)}}',
    '@keyframes cx-shimmer{0%,100%{opacity:.78}50%{opacity:1}}',
    '@keyframes cx-spin{to{transform:rotate(360deg)}}',
    '@keyframes cx-drift{0%,100%{transform:translate(0,0)}50%{transform:translate(5px,-6px)}}',
    '@keyframes cx-ring{0%{transform:scale(.9);opacity:1}100%{transform:scale(1.12);opacity:.35}}',
    '@keyframes cx-flashall{0%,100%{opacity:1}45%{opacity:.4}50%{opacity:1}}',
    '@keyframes cx-glowo{0%,100%{opacity:.8}50%{opacity:1}}',
    '@keyframes cx-glowp{0%,100%{transform:scale(.85);opacity:.7}50%{transform:scale(1.18);opacity:1}}',
    '@keyframes cx-tw{0%,100%{transform:scale(.2) rotate(0);opacity:0}50%{transform:scale(1) rotate(45deg);opacity:1}}',
    '@keyframes cx-glint{0%{transform:translate(0,0) scale(0);opacity:0}15%{transform:translate(calc(var(--dx)*.15),calc(var(--dy)*.15)) scale(1);opacity:1}60%{transform:translate(var(--dx),var(--dy)) scale(.6);opacity:0}100%{opacity:0}}',
    '@keyframes cx-flash{0%,55%,100%{opacity:0}58%{opacity:1}62%{opacity:.15}66%{opacity:1}72%{opacity:0}}',
    '@keyframes cx-rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-36px);opacity:0}}',
    '@keyframes cx-fall{0%{transform:translate(0,0) rotate(0);opacity:0}12%{opacity:1}100%{transform:translate(10px,60px) rotate(120deg);opacity:0}}',
    '@keyframes cx-beam{from{opacity:.75;stroke-width:3}to{opacity:1;stroke-width:5}}',
    '@media (prefers-reduced-motion:reduce){.hchar.ca [class*=cx-]{animation:none!important}}'
  ].join('');
  try { var st = document.createElement('style'); st.id = 'hchar-cosfx'; st.textContent = CSS; document.head.appendChild(st); } catch (e) {}

  /* ---------- layers ---------- */
  var uid = 1;
  function layers(cls, ids, a) {
    var L = { aura: '', back: '', chest: '', head: '', weapon: '' }, C = w.HubIcons.CLASSES[cls], seen = {};
    (ids || []).forEach(function (id) {
      var c = Cos.BY[id]; if (!c || c.crit || c.cls !== cls || seen[c.slot]) return; seen[c.slot] = 1;
      var g = c.draw(C.c, C.d), t = c.slot === 'head' ? a.hx + ' ' + a.hy : c.slot === 'aura' ? a.gx + ' 238' : c.slot === 'weapon' ? a.fx + ' ' + a.fy + ') rotate(' + a.wa + (a.atk ? ') scale(.74' : '') : a.sx + ' 0';
      var inner = g;
      if (a.anim) {
        var rc = Cos.R && Cos.R[id], mots;
        if (rc) { var R = rc(C.c, C.d, uid++); inner = (R.back || '') + (R.replace ? '' : g) + (R.front || '') + rarity(c); mots = R.mot || []; }
        else { var fx = FX[id] || [], k = MOTION[id]; inner = (fx[0] ? fx[0]() : '') + g + (fx[1] ? fx[1]() : '') + rarity(c); mots = k ? [k] : []; }
        if (c.slot === 'head') mots = mots.map(function (m) { return /^(flutter|sway|flap|wave)(@|$)/.test(m) ? 'hflut' : m; });
        mots.slice().reverse().forEach(function (m) {
          var q = m.split('@'), st = (q[1] ? 'transform-origin:' + q[1].replace(',', 'px ') + 'px;' : '') + (q[2] ? 'animation-duration:' + q[2] + 's;' : '');
          inner = '<g class="cx cm-' + q[0] + '"' + (st ? ' style="' + st + '"' : '') + '>' + inner + '</g>';
        });
      }
      L[c.slot] += '<g class="hcos" data-cosid="' + id + '" transform="translate(' + t + ')">' + inner + '</g>';
    });
    return L;
  }
  Cos.layers = layers; Cos.MOTION = MOTION; Cos.FX = FX;
})(window);
