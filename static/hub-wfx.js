/* Weapon attack effects for duels. Every epic and legendary weapon has its own scene (name / theme / style).
 *   HubWfx.play({ stage, side, id, onHit })  -> draws an overlay over the stage; the real fighters stay visible and keep their poses.
 *   HubWfx.info(id) -> { rar, dur, hit, name } or null
 * Epic scenes run about 1.4 s, legendary scenes 2.6 s with many more simultaneous layers. The world is a fixed 1000 x 500 box:
 * the attacker's hand is near (270,300), the target near (790,330). Guest-side attacks are mirrored. */
(function (w) {
  'use strict';
  var CSS = '.wx-ov{position:absolute;inset:0;pointer-events:none;z-index:7;overflow:hidden}.wx-ov svg{position:absolute;inset:0;width:100%;height:100%}.wx-ov.guest svg{transform:scaleX(-1)}' +
    '.wx-nm{position:absolute;left:50%;top:6%;transform:translateX(-50%);font:800 clamp(.7rem,2.6vh,1.05rem)/1 system-ui;letter-spacing:.14em;text-transform:uppercase;color:#fff;text-shadow:0 2px 8px #000,0 0 14px var(--wc);opacity:0;animation:wxnm var(--u) ease both;white-space:nowrap}' +
    '@keyframes wxnm{0%{opacity:0;transform:translate(-50%,-8px)}12%,70%{opacity:1;transform:translate(-50%,0)}100%{opacity:0}}' +
    '.wx{animation-duration:var(--u);animation-delay:var(--d);animation-fill-mode:both;animation-timing-function:ease-out;transform-box:fill-box;transform-origin:center}' +
    '.wx-fl{animation-name:wxfl}@keyframes wxfl{0%{opacity:0}25%{opacity:var(--op)}100%{opacity:0}}' +
    '.wx-gl{animation-name:wxgl}@keyframes wxgl{0%{opacity:0;transform:scale(.2)}35%{opacity:var(--op);transform:scale(1)}100%{opacity:0;transform:scale(1.5)}}' +
    '.wx-rg{animation-name:wxrg}@keyframes wxrg{0%{opacity:1;transform:scale(.08)}100%{opacity:0;transform:scale(1)}}' +
    '.wx-dr{animation-name:wxdr;stroke-dasharray:1;animation-timing-function:cubic-bezier(.2,.7,.2,1)}@keyframes wxdr{0%{stroke-dashoffset:1;opacity:1}50%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}' +
    '.wx-mv{animation-name:wxmv;animation-timing-function:cubic-bezier(.4,0,.6,1)}@keyframes wxmv{0%{opacity:0;transform:translate(0,0) rotate(0)}8%{opacity:1}50%{transform:translate(calc(var(--dx)*.5),calc(var(--dy)*.5 + var(--ay,0px))) rotate(calc(var(--rot,0deg)*.5))}86%{opacity:1}100%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot,0deg))}}' +
    '.wx-pp{animation-name:wxpp}@keyframes wxpp{0%{opacity:0;transform:scale(0)}14%{opacity:1;transform:scale(1.18)}26%{transform:scale(1)}74%{opacity:1}100%{opacity:0;transform:scale(1.12)}}' +
    '.wx-sp{animation-name:wxsp}@keyframes wxsp{0%{opacity:1;transform:translate(0,0) scale(1)}100%{opacity:0;transform:translate(var(--dx),var(--dy)) scale(.2)}}' +
    '.wx-cl{animation-name:wxcl;transform-origin:50% 100%}@keyframes wxcl{0%{opacity:0;transform:scaleY(0)}20%{opacity:var(--op,.9);transform:scaleY(1)}70%{opacity:var(--op,.9)}100%{opacity:0;transform:scaleY(1) scaleX(.4)}}' +
    '.wx-sn{animation-name:wxsn;animation-timing-function:linear}@keyframes wxsn{0%{opacity:0;transform:rotate(0)}12%{opacity:1}82%{opacity:1}100%{opacity:0;transform:rotate(var(--deg,360deg))}}' +
    '.wx-fa{animation-name:wxfa;animation-timing-function:linear}@keyframes wxfa{0%{opacity:0;transform:translate(0,0)}12%{opacity:1}100%{opacity:0;transform:translate(var(--dx,0px),var(--dy,200px))}}' +
    '.wx-bo{animation-name:wxbo;animation-timing-function:steps(1)}@keyframes wxbo{0%{opacity:0}8%{opacity:1}22%{opacity:.25}34%{opacity:1}52%{opacity:.3}64%{opacity:.9}100%{opacity:0}}' +
    '.wx-dm{animation-name:wxdm}@keyframes wxdm{0%{opacity:0}18%,76%{opacity:var(--op)}100%{opacity:0}}' +
    '.wx-sk{animation-name:wxsk;transform-origin:left center}@keyframes wxsk{0%{opacity:0;transform:scaleX(0)}30%{opacity:1;transform:scaleX(1)}100%{opacity:0;transform:scaleX(1) translateX(40px)}}' +
    '@media (prefers-reduced-motion:reduce){.wx-ov{display:none}}';
  try { var st = document.createElement('style'); st.id = 'hub-wfx'; st.textContent = CSS; document.head.appendChild(st); } catch (e) {}
  function R(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function f(n) { return (+n).toFixed(1); }
  function U(t, u, x) { return 'style="--d:' + f(t) + 's;--u:' + f(u) + 's;' + (x || '') + '"'; }
  function fl(c, t, u, op) { return '<rect class="wx wx-fl" x="-50" y="-50" width="1100" height="600" fill="' + c + '" ' + U(t, u, '--op:' + (op || .7)) + '/>'; }
  function dim(c, t, u, op) { return '<rect class="wx wx-dm" x="-50" y="-50" width="1100" height="600" fill="' + c + '" ' + U(t, u, '--op:' + (op || .5)) + '/>'; }
  function gl(x, y, r, c, t, u, op) { return '<circle class="wx wx-gl" cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c + '" ' + U(t, u, '--op:' + (op || .6)) + '/>'; }
  function rg(x, y, rx, ry, c, t, u, sw) { return '<ellipse class="wx wx-rg" cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '" fill="none" stroke="' + c + '" stroke-width="' + (sw || 6) + '" ' + U(t, u) + '/>'; }
  function dr(d, c, sw, t, u) { return '<path class="wx wx-dr" pathLength="1" d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + sw + '" stroke-linecap="round" stroke-linejoin="round" ' + U(t, u) + '/>'; }
  function sl(x1, y1, x2, y2, c, sw, t, u, bow) { var mx = (x1 + x2) / 2 + (bow || 0), my = (y1 + y2) / 2 - (bow || 0); return dr('M' + x1 + ' ' + y1 + 'Q' + mx + ' ' + my + ' ' + x2 + ' ' + y2, c, sw, t, u) + dr('M' + x1 + ' ' + y1 + 'Q' + mx + ' ' + my + ' ' + x2 + ' ' + y2, '#fff', Math.max(2, sw * .35), t + .02, u); }
  function mv(x1, y1, x2, y2, t, u, inner, o) { o = o || {}; return '<g transform="translate(' + x1 + ' ' + y1 + ')"><g class="wx wx-mv" ' + U(t, u, '--dx:' + (x2 - x1) + 'px;--dy:' + (y2 - y1) + 'px;--ay:' + (o.ay || 0) + 'px;--rot:' + (o.rot || 0) + 'deg') + '>' + inner + '</g></g>'; }
  function pp(x, y, inner, t, u) { return '<g transform="translate(' + x + ' ' + y + ')"><g class="wx wx-pp" ' + U(t, u) + '>' + inner + '</g></g>'; }
  function sn(x, y, inner, t, u, deg) { return '<g transform="translate(' + x + ' ' + y + ')"><g class="wx wx-sn" ' + U(t, u, '--deg:' + (deg || 360) + 'deg') + '>' + inner + '</g></g>'; }
  function shp(k, s, c) {
    if (k === 'd') return '<path d="M0 ' + -s + 'L' + s * .6 + ' 0L0 ' + s + 'L' + -s * .6 + ' 0Z" fill="' + c + '"/>';
    if (k === 'l') return '<rect x="' + -s * 1.4 + '" y="' + -s * .22 + '" width="' + s * 2.8 + '" height="' + s * .44 + '" rx="' + s * .2 + '" fill="' + c + '"/>';
    if (k === 's') return '<path d="M0 ' + -s + 'L' + s * .3 + ' ' + -s * .3 + 'L' + s + ' 0L' + s * .3 + ' ' + s * .3 + 'L0 ' + s + 'L' + -s * .3 + ' ' + s * .3 + 'L' + -s + ' 0L' + -s * .3 + ' ' + -s * .3 + 'Z" fill="' + c + '"/>';
    if (k === 'p') return '<ellipse rx="' + s * 1.3 + '" ry="' + s * .6 + '" fill="' + c + '"/>';
    return '<circle r="' + s + '" fill="' + c + '"/>';
  }
  function sp(n, x, y, spread, c, t, u, size, seed, k, up) {
    var o = '', i, a, s; for (i = 0; i < n; i++) { a = R(i + (seed || 0)) * 6.283; s = spread * (.35 + R(i + 9 + (seed || 0)) * .75); o += '<g transform="translate(' + x + ' ' + y + ')"><g class="wx wx-sp" ' + U(t + R(i + 3) * .1, u, '--dx:' + f(Math.cos(a) * s) + 'px;--dy:' + f(up ? -Math.abs(Math.sin(a)) * s * 1.1 : Math.sin(a) * s) + 'px') + '>' + shp(k || 'c', size * (.6 + R(i + 5)), Array.isArray(c) ? c[i % c.length] : c) + '</g></g>'; } return o;
  }
  function fa(n, x0, x1, y0, dy, c, t, u, size, seed, k, dx) {
    var o = '', i; for (i = 0; i < n; i++) { o += '<g transform="translate(' + f(x0 + (x1 - x0) * R(i + (seed || 0))) + ' ' + y0 + ')"><g class="wx wx-fa" ' + U(t + R(i + 21 + (seed || 0)) * u * .5, u * (.5 + R(i + 40) * .4), '--dy:' + dy + 'px;--dx:' + (dx || 0) + 'px') + '>' + shp(k || 'c', size * (.6 + R(i + 7)), Array.isArray(c) ? c[i % c.length] : c) + '</g></g>'; } return o;
  }
  function co(x, y, wd, h, c, t, u, op) { return '<rect class="wx wx-cl" x="' + (x - wd / 2) + '" y="' + (y - h) + '" width="' + wd + '" height="' + h + '" rx="' + wd / 2 + '" fill="' + c + '" ' + U(t, u, '--op:' + (op || .85)) + '/>'; }
  function bo(x1, y1, x2, y2, c, sw, t, u, seed) {
    var p = 'M' + x1 + ' ' + y1, i, n = 7; for (i = 1; i < n; i++) p += 'L' + f(x1 + (x2 - x1) * i / n + (R(i + (seed || 0)) - .5) * 60) + ' ' + f(y1 + (y2 - y1) * i / n + (R(i + 11 + (seed || 0)) - .5) * 60);
    p += 'L' + x2 + ' ' + y2;
    return '<g class="wx wx-bo" ' + U(t, u) + '><path d="' + p + '" fill="none" stroke="' + c + '" stroke-width="' + sw * 2.6 + '" stroke-opacity=".35" stroke-linejoin="round"/><path d="' + p + '" fill="none" stroke="#fff" stroke-width="' + sw + '" stroke-linejoin="round"/></g>';
  }
  function crk(x, y, c, t, u, n) { var o = '', i; for (i = 0; i < (n || 7); i++) { var a = -3.14 + i * 3.14 / ((n || 7) - 1), l = 80 + R(i + 4) * 120; o += dr('M' + x + ' ' + y + 'l' + f(Math.cos(a) * l * .5) + ' ' + f(Math.sin(a) * l * .16) + 'l' + f(Math.cos(a + .2) * l * .5) + ' ' + f(Math.sin(a) * l * .16 + 6), c, 4, t + i * .015, u); } return o; }
  function sw(y, hgt, c, t, u, op) { return mv(150, y, 900, y, t, u, '<rect x="-60" y="' + -hgt / 2 + '" width="120" height="' + hgt + '" fill="' + c + '" opacity="' + (op || .5) + '" transform="skewX(-20)"/>'); }
  function orb(x, y, r, n, c, t, u, s, k, deg) { var o = '', i; for (i = 0; i < n; i++) { var a = i / n * 6.283; o += '<g transform="translate(' + f(Math.cos(a) * r) + ' ' + f(Math.sin(a) * r * .6) + ')">' + shp(k || 'c', s, Array.isArray(c) ? c[i % c.length] : c) + '</g>'; } return sn(x, y, o, t, u, deg || 360); }
  function aft(n, t, u, x1, y1, x2, y2, inner, op) { var o = '', i; for (i = 0; i < n; i++) o += '<g opacity="' + f((op || .5) * (1 - i / n)) + '">' + mv(x1, y1, x2, y2, t + i * .05, u, inner) + '</g>'; return o; }
  var HAND = [270, 300], TG = [790, 330];
  /* name: [rarity, duration, hit time, display name, builder] */
  var S = {};
  function add(id, rar, dur, hit, name, fn) { S[id] = { rar: rar, dur: dur, hit: hit, name: name, fn: fn }; }

  /* ---------------- EPIC (10) ---------------- */
  add('warrior_hammer', 'epic', 1.5, .85, 'Thunder Hammer', function () {
    return bo(250, -20, 270, 280, '#ffe14a', 6, .1, .5, 1) + bo(300, -20, 270, 280, '#9ad0ff', 4, .25, .5, 5) + gl(270, 280, 60, '#ffe14a', .2, .7, .7) +
      mv(270, 260, 790, 330, .5, .45, '<circle r="26" fill="#ffe14a"/><circle r="14" fill="#fff"/>') +
      fl('#fff', .85, .25, .8) + bo(760, -30, 790, 360, '#fff', 8, .85, .5, 9) + bo(820, -30, 790, 360, '#ffe14a', 6, .9, .5, 13) + rg(790, 450, 220, 40, '#ffe14a', .87, .7, 8) + rg(790, 450, 140, 24, '#fff', .95, .6, 5) + crk(790, 460, '#2a1a10', .88, .6) + sp(18, 790, 440, 200, ['#ffe14a', '#9ad0ff'], .88, .8, 6, 3, 'd', 1);
  });
  add('warrior_battleaxe', 'epic', 1.4, .7, 'Battle Axe', function () {
    return sn(280, 300, '<path d="M0 -50 L40 -34 L26 0 L40 34 L0 50 L8 0Z" fill="#c8d0dc" stroke="#6a7585" stroke-width="3"/><rect x="-6" y="-4" width="12" height="90" fill="#7a4a2a" transform="translate(0 -4)"/>', .05, .5, 180) +
      mv(300, 300, 790, 320, .15, .5, '<path d="M0 -60 L50 -40 L30 0 L50 40 L0 60 L10 0Z" fill="#dfe6ef" stroke="#8a95a5" stroke-width="3"/>', { rot: 540 }) +
      sl(620, 170, 880, 470, '#ff5a4a', 30, .7, .35, 40) + sl(880, 170, 640, 470, '#ffd0a0', 20, .82, .32, -40) + fl('#fff', .7, .2, .7) + rg(790, 460, 170, 28, '#ff8a6a', .72, .6, 6) + sp(22, 790, 360, 180, ['#ffd0a0', '#c8d0dc', '#ff5a4a'], .7, .7, 5, 8, 'l');
  });
  add('archer_crystalbow', 'epic', 1.5, .8, 'Crystal Bow', function () {
    var arr = function (c) { return '<path d="M-60 0H40" stroke="' + c + '" stroke-width="5" stroke-linecap="round"/><path d="M40 -10L70 0L40 10Z" fill="' + c + '"/>'; };
    return gl(280, 300, 60, '#9ae8ff', .05, .5, .6) + mv(280, 300, 790, 330, .35, .4, arr('#bff4ff')) + mv(280, 300, 790, 300, .4, .4, arr('#e0c8ff'), { ay: -20 }) + mv(280, 300, 790, 360, .45, .4, arr('#fff'), { ay: 20 }) +
      fl('#bff4ff', .8, .2, .6) + sp(26, 790, 330, 200, ['#bff4ff', '#e0c8ff', '#fff'], .8, .7, 9, 2, 'd') + rg(790, 340, 160, 160, '#9ae8ff', .82, .6, 5) + [0, 1, 2, 3, 4, 5].map(function (i) { return dr('M790 330L' + f(790 + Math.cos(i * 1.05) * 200) + ' ' + f(330 + Math.sin(i * 1.05) * 200), ['#ff9aa8', '#ffe08a', '#9aff9a', '#9ae8ff', '#b89aff', '#ff9aa8'][i], 5, .82 + i * .02, .5); }).join('');
  });
  add('archer_thornbow', 'epic', 1.5, .75, 'Thornbow', function () {
    var vine = function (x, y, t, i) { return dr('M' + x + ' ' + y + 'q' + (R(i) * 60 - 30) + ' -40 ' + (R(i + 2) * 40 - 20) + ' -90q' + (R(i + 5) * 50 - 25) + ' -30 ' + (R(i + 6) * 30 - 15) + ' -70', '#5ac85a', 6, t, .8) + '<g transform="translate(' + x + ' ' + (y - 40) + ')"><g class="wx wx-pp" ' + U(t + .15, .65) + '><path d="M0 0L-8 -18L8 -8Z M0 0L14 -10L6 4Z" fill="#c8ff8a"/></g></g>'; };
    return mv(280, 300, 790, 340, .1, .45, '<path d="M-60 0H30" stroke="#5a3a1a" stroke-width="5"/><path d="M30 -10L60 0L30 10Z" fill="#5ac85a"/><path d="M-30 0l-8 -10M-10 0l-8 10" stroke="#3a8a3a" stroke-width="3"/>') + [0, 1, 2, 3, 4].map(function (i) { return vine(720 + i * 36, 470, .72 + i * .06, i); }).join('') + sp(16, 790, 400, 140, '#8aff8a', .75, .7, 6, 5, 'p', 1) + gl(790, 380, 90, '#5ac85a', .75, .6, .45);
  });
  add('wizard_moonstaff', 'epic', 1.4, .8, 'Crescent Staff', function () {
    var cres = '<path d="M-28 -34A44 44 0 1 0 -28 34A34 34 0 1 1 -28 -34Z" fill="#e6efff"/>';
    return gl(270, 290, 70, '#cfe0ff', .05, .6, .5) + mv(280, 290, 790, 320, .3, .5, cres, { rot: 360, ay: -40 }) + mv(280, 300, 790, 340, .42, .5, cres, { rot: -360, ay: 40 }) + fl('#dce8ff', .78, .25, .6) + gl(790, 320, 120, '#cfe0ff', .78, .7, .55) + sp(20, 790, 320, 170, ['#fff', '#cfe0ff'], .8, .75, 7, 4, 's') + rg(790, 330, 150, 150, '#fff', .82, .6, 4);
  });
  add('wizard_dragonstaff', 'epic', 1.5, .85, 'Dragonfire Staff', function () {
    var head = '<path d="M-40 -10Q0 -30 40 0Q0 24 -40 10Z" fill="#ff7a2f"/><path d="M-10 -8Q10 -16 28 0Q8 10 -10 6Z" fill="#ffd54a"/><path d="M-14 -12L-4 -30L4 -12Z M6 -10L18 -26L22 -8Z" fill="#c84a1a"/><circle cx="20" cy="-4" r="3.4" fill="#fff"/>';
    return gl(270, 300, 60, '#ff7a2f', .05, .6, .6) + dr('M290 300C400 220 480 380 600 300S720 340 790 330', '#ff7a2f', 22, .3, .55) + dr('M290 300C400 220 480 380 600 300S720 340 790 330', '#ffd54a', 10, .34, .5) + mv(290, 300, 790, 330, .3, .5, head, { ay: -30 }) +
      fl('#ff8a3d', .83, .3, .7) + gl(790, 330, 130, '#ffb347', .83, .7, .7) + rg(790, 340, 190, 100, '#ff7a2f', .85, .7, 8) + sp(28, 790, 330, 220, ['#ff7a2f', '#ffd54a', '#c84a1a'], .85, .8, 9, 6, 'c', 1);
  });
  add('engineer_plasma', 'epic', 1.4, .75, 'Plasma Cutter', function () {
    return gl(290, 300, 40, '#5ae8ff', .05, .5, .6) + '<g class="wx wx-sk" ' + U(.3, .5) + '><rect x="290" y="293" width="500" height="14" rx="7" fill="#5ae8ff"/><rect x="290" y="297" width="500" height="6" rx="3" fill="#fff"/></g>' + fl('#5ae8ff', .75, .2, .5) + sl(700, 220, 880, 440, '#5ae8ff', 18, .75, .35, 20) + sp(26, 790, 330, 180, ['#fff', '#5ae8ff', '#ffe14a'], .75, .7, 5, 3, 'l') + rg(790, 340, 110, 110, '#5ae8ff', .78, .6, 5);
  });
  add('engineer_lasertorch', 'epic', 1.5, .8, 'Laser Torch', function () {
    return gl(290, 300, 36, '#ff5a3a', .05, .5, .6) + '<g class="wx wx-sk" ' + U(.25, 1) + '><rect x="290" y="296" width="500" height="8" rx="4" fill="#ff5a3a"/><rect x="290" y="299" width="500" height="3" rx="2" fill="#fff"/></g>' + dr('M730 250L850 410', '#ff9a3a', 7, .85, .4) + dr('M850 250L730 410', '#ff9a3a', 7, .95, .35) + sp(30, 790, 330, 150, ['#ffe08a', '#ff5a3a', '#fff'], .8, .9, 4, 9, 'c') + gl(790, 330, 80, '#ff5a3a', .8, .7, .6) + fl('#fff', .8, .15, .4);
  });
  add('striker_spikes', 'epic', 1.4, .6, 'Spiked Knuckles', function () {
    var o = '', i; for (i = 0; i < 5; i++) { o += pp(740 + (i % 2) * 70, 290 + i * 18, shp('s', 40, '#dfe6ef') + shp('s', 20, '#ff5a4a'), .4 + i * .13, .35) + sp(8, 770, 320 + i * 8, 90, '#ffd0a0', .42 + i * .13, .4, 4, i * 3, 'l'); } return mv(280, 310, 740, 330, .1, .35, '<circle r="26" fill="#cfd6e0" stroke="#7a8595" stroke-width="4"/><path d="M12 -20l12 -8M16 -6l16 -2M14 8l16 6" stroke="#fff" stroke-width="5" stroke-linecap="round"/>') + o + fl('#fff', .9, .15, .5) + rg(790, 340, 120, 120, '#ff5a4a', .95, .4, 6);
  });
  add('striker_flamefists', 'epic', 1.5, .7, 'Flame Fists', function () {
    var fist = '<path d="M-30 -10Q-10 -34 20 -20Q40 -6 24 18Q0 30 -26 14Z" fill="#ff7a2f"/><path d="M-12 -6Q4 -20 16 -8Q22 4 10 12Q-6 16 -14 6Z" fill="#ffd54a"/>';
    return aft(4, .12, .4, 280, 310, 770, 330, fist, .7) + mv(280, 310, 770, 330, .12, .4, fist) + fl('#ff8a3d', .6, .3, .6) + gl(790, 330, 110, '#ff7a2f', .6, .7, .7) + rg(790, 340, 170, 90, '#ffb347', .62, .7, 8) + dr('M740 360Q790 250 840 360', '#ffd54a', 10, .66, .5) + sp(30, 790, 330, 210, ['#ff7a2f', '#ffd54a', '#c84a1a'], .62, .85, 8, 5, 'c', 1);
  });

  /* ---------------- LEGENDARY (20): long, many simultaneous layers ---------------- */
  var D = 2.6;
  add('warrior_moonblade', 'legendary', D, 1.5, 'Moonlit Greatsword', function () {
    var moon = '<circle r="90" fill="#e8f0ff"/><circle cx="-24" cy="-16" r="14" fill="#cdd8ee"/><circle cx="26" cy="22" r="20" fill="#cdd8ee"/><circle cx="30" cy="-30" r="9" fill="#cdd8ee"/>';
    return dim('#0a1030', 0, 2.5, .6) + gl(500, 120, 170, '#cfe0ff', .1, 2.2, .6) + pp(500, 120, moon, .15, 2.2) + fa(26, 0, 1000, -10, 480, '#fff', .2, 2.2, 3, 4, 's', 0) +
      sn(270, 300, orb(0, 0, 90, 8, '#cfe0ff', 0, 1, 5), .3, 1.1, 180) + mv(280, 300, 760, 330, 1, .5, '<rect x="-80" y="-10" width="140" height="20" rx="10" fill="#cfe0ff"/><rect x="-80" y="-4" width="140" height="8" rx="4" fill="#fff"/>') +
      sl(560, 120, 900, 480, '#cfe0ff', 46, 1.35, .6, 60) + sl(900, 130, 600, 470, '#fff', 30, 1.5, .55, -60) + co(790, 470, 90, 460, '#cfe0ff', 1.5, .9, .6) + fl('#fff', 1.5, .3, .8) + rg(790, 450, 280, 46, '#cfe0ff', 1.55, 1, 8) + rg(790, 450, 180, 30, '#fff', 1.7, .9, 5) +
      sp(34, 790, 380, 260, ['#fff', '#cfe0ff', '#9ab0ff'], 1.5, 1.1, 7, 3, 's') + fa(14, 650, 930, 120, 330, '#cfe0ff', 1.55, 1, 5, 9, 'p', 40);
  });
  add('warrior_glacier', 'legendary', D, 1.45, 'Glacier Edge', function () {
    var spike = function (x, h, t) { return '<g class="wx wx-cl" ' + U(t, 1.2, '--op:.95') + '><path d="M' + (x - 18) + ' 480L' + x + ' ' + (480 - h) + 'L' + (x + 18) + ' 480Z" fill="#bfeeff" stroke="#fff" stroke-width="3"/></g>'; };
    var o = '', i; for (i = 0; i < 9; i++) o += spike(310 + i * 55, 60 + R(i) * 80 + i * 8, .8 + i * .06);
    return dim('#08254a', .1, 2.3, .4) + gl(270, 300, 80, '#9ae8ff', .1, .9, .6) + fa(30, 100, 900, 0, 480, '#fff', .1, 2.4, 3, 2, 'c', -40) + sn(270, 300, orb(0, 0, 70, 6, '#bfeeff', 0, 1, 8, 'd'), .2, 1, 240) + o +
      mv(300, 300, 780, 330, 1.05, .4, '<path d="M-90 0L40 -16L90 0L40 16Z" fill="#bfeeff" stroke="#fff" stroke-width="3"/>') + fl('#e6f8ff', 1.45, .35, .8) + sl(620, 160, 900, 470, '#9ae8ff', 40, 1.45, .6, 50) + sl(900, 170, 640, 470, '#fff', 24, 1.6, .5, -50) +
      '<g class="wx wx-pp" ' + U(1.55, 1) + '><path d="M740 250L790 190L840 250L850 400L790 460L730 400Z" fill="#bfeeff" fill-opacity=".55" stroke="#fff" stroke-width="4"/></g>' + rg(790, 450, 260, 40, '#9ae8ff', 1.5, 1, 8) + sp(36, 790, 340, 250, ['#bfeeff', '#fff', '#7ac8ff'], 1.5, 1.1, 8, 6, 'd') + gl(790, 340, 150, '#9ae8ff', 1.5, 1, .5);
  });
  add('warrior_katana', 'legendary', D, 1.6, 'Moonwake Katana', function () {
    var o = '', i; for (i = 0; i < 7; i++) o += sl(600 + R(i) * 80, 150 + R(i + 3) * 300, 880 - R(i + 5) * 60, 150 + R(i + 9) * 300, i % 2 ? '#fff' : '#cfe0ff', 5, 1.5 + i * .04, .4);
    return dim('#05081c', 0, 2.5, .75) + pp(180, 100, '<circle r="46" fill="#f0f4ff"/>', .1, 2.3) + gl(180, 100, 120, '#cfe0ff', .1, 2.2, .5) + mv(270, 310, 740, 320, .7, .22, '<rect x="-4" y="-3" width="130" height="6" fill="#fff"/>') + aft(5, .75, .2, 270, 310, 740, 320, '<rect x="-4" y="-3" width="130" height="6" fill="#cfe0ff"/>', .6) + gl(790, 330, 60, '#fff', 1.5, .3, .9) + o +
      '<line x1="790" y1="-20" x2="790" y2="520" stroke="#fff" stroke-width="5" class="wx wx-sk" ' + U(1.78, .7) + '/>' + fl('#fff', 1.78, .25, .85) + rg(790, 330, 260, 130, '#fff', 1.8, .8, 4) + fa(30, 500, 1000, 0, 420, ['#ffb0c8', '#fff'], .2, 2.4, 5, 7, 'p', -120) + sp(18, 790, 330, 200, '#fff', 1.78, .8, 4, 3, 'l');
  });
  add('warrior_suncleaver', 'legendary', D, 1.55, 'Sun Cleaver', function () {
    var sun = '<circle r="80" fill="#ffd54a"/><circle r="52" fill="#fff3b0"/>';
    return fl('#ff9a2a', 0, 2.4, .25) + gl(500, 90, 220, '#ffb347', .1, 1.6, .65) + mv(500, -90, 790, 300, .2, 1.1, sun, { ay: 40 }) + [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return dr('M500 100L' + f(500 + Math.cos(i * .785) * 520) + ' ' + f(100 + Math.sin(i * .785) * 520), '#ffd54a', 8, .4 + i * .05, 1.1); }).join('') +
      sn(280, 300, orb(0, 0, 80, 10, '#ffd54a', 0, 1, 7, 's'), .2, 1.1, 300) + mv(290, 300, 780, 330, 1.2, .35, '<rect x="-70" y="-26" width="150" height="52" rx="12" fill="#ffd54a" stroke="#c8801a" stroke-width="4"/>') + co(790, 480, 120, 480, '#ffd54a', 1.55, 1, .8) + co(790, 480, 60, 480, '#fff', 1.58, .9, .95) +
      fl('#fff3b0', 1.55, .4, .9) + sl(620, 120, 920, 480, '#ffd54a', 50, 1.55, .6, 60) + rg(790, 450, 300, 50, '#ff9a2a', 1.58, 1, 10) + rg(790, 450, 200, 32, '#fff3b0', 1.7, .9, 6) + rg(790, 340, 180, 180, '#ffd54a', 1.75, .9, 6) + sp(40, 790, 340, 280, ['#ffd54a', '#ff9a2a', '#fff'], 1.55, 1.1, 8, 4, 'c', 1) + fa(18, 600, 980, 420, -380, '#ffb347', 1.6, 1, 5, 2, 'c', 20);
  });
  add('archer_sunbow', 'legendary', D, 1.4, 'Sunfire Bow', function () {
    var arrow = '<circle r="34" fill="#ffb347" opacity=".6"/><path d="M-70 0H40" stroke="#ffd54a" stroke-width="6" stroke-linecap="round"/><path d="M40 -12L74 0L40 12Z" fill="#fff3b0"/>';
    return gl(280, 300, 90, '#ffd54a', .05, .9, .6) + orb(280, 300, 70, 8, '#ffb347', .05, 1, 6, 's', 200) + mv(290, 300, 790, 330, .6, .55, arrow) + aft(5, .62, .5, 290, 300, 790, 330, '<circle r="22" fill="#ffb347"/>', .5) +
      [0, 1, 2, 3, 4].map(function (i) { return mv(790, 330, 790 + Math.cos(-1.2 + i * .6) * 260, 330 + Math.sin(-1.2 + i * .6) * 260, 1.4 + i * .04, .6, arrow.replace(/-70/, '-30'), { rot: 0 }); }).join('') + fl('#fff3b0', 1.4, .4, .85) + gl(790, 330, 200, '#ffd54a', 1.4, 1.1, .8) + rg(790, 340, 260, 260, '#ffb347', 1.42, 1, 8) + rg(790, 340, 160, 160, '#fff', 1.55, .9, 5) +
      [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return dr('M790 330L' + f(790 + Math.cos(i * .785) * 300) + ' ' + f(330 + Math.sin(i * .785) * 300), '#ffd54a', 6, 1.45, .8); }).join('') + sp(40, 790, 330, 280, ['#ffd54a', '#ff9a2a', '#fff'], 1.4, 1.2, 7, 3, 'c', 1);
  });
  add('archer_moonbow', 'legendary', D, 1.6, 'Moonlit Longbow', function () {
    var ar = '<path d="M-70 0H40" stroke="#dfe8ff" stroke-width="5" stroke-linecap="round"/><path d="M40 -10L72 0L40 10Z" fill="#fff"/>', o = '', i;
    for (i = 0; i < 9; i++) o += mv(520 + i * 50, -40, 700 + i * 30, 360, 1.0 + i * .08, .5, '<g transform="rotate(75)">' + ar + '</g>');
    return dim('#0a1030', 0, 2.5, .55) + pp(790, 90, '<path d="M-40 -50A60 60 0 1 0 -40 50A44 44 0 1 1 -40 -50Z" fill="#e8f0ff"/>', .1, 2.3) + gl(790, 90, 140, '#cfe0ff', .1, 2.2, .5) + gl(280, 300, 80, '#cfe0ff', .1, .8, .6) + mv(290, 300, 790, 330, .5, .5, ar) + aft(5, .52, .45, 290, 300, 790, 330, '<circle r="14" fill="#cfe0ff"/>', .5) + fa(24, 100, 1000, 0, 480, '#fff', .2, 2.3, 3, 4, 's') + o +
      fl('#cfe0ff', 1.6, .35, .7) + rg(790, 340, 220, 220, '#fff', 1.6, 1, 5) + rg(790, 340, 130, 130, '#cfe0ff', 1.72, .9, 5) + sp(30, 790, 330, 240, ['#fff', '#cfe0ff'], 1.6, 1, 6, 6, 's') + gl(790, 330, 150, '#cfe0ff', 1.6, 1, .6);
  });
  add('archer_vinebow', 'legendary', D, 1.45, 'Vinebow of the Grove', function () {
    var o = '', i; for (i = 0; i < 8; i++) o += dr('M' + (300 + i * 62) + ' 480q' + (R(i) * 80 - 40) + ' -80 ' + (R(i + 3) * 60 - 30) + ' -150q' + (R(i + 6) * 80 - 40) + ' -70 ' + (R(i + 9) * 40 - 20) + ' -110', i % 2 ? '#3aa84a' : '#6ad86a', 7, .5 + i * .08, .9);
    return gl(280, 300, 70, '#8aff8a', .05, .8, .5) + mv(290, 300, 790, 330, .35, .5, '<path d="M-70 0H40" stroke="#6a4a2a" stroke-width="6"/><path d="M40 -12L72 0L40 12Z" fill="#6ad86a"/><path d="M-40 0q10 -14 20 0t20 0" stroke="#3aa84a" stroke-width="4" fill="none"/>') + o +
      [0, 1, 2, 3, 4].map(function (i) { return pp(330 + i * 110, 420 - R(i) * 60, shp('s', 16, ['#ffb0d0', '#fff', '#ffe08a'][i % 3]), 1.0 + i * .08, 1.2); }).join('') + dr('M650 470C700 350 880 350 930 470', '#3aa84a', 12, 1.2, 1) + dr('M680 440C740 330 840 330 900 440', '#6ad86a', 8, 1.3, 1) + fl('#8aff8a', 1.45, .35, .5) + gl(790, 340, 150, '#6ad86a', 1.45, 1, .6) + rg(790, 450, 240, 44, '#6ad86a', 1.5, 1, 8) +
      fa(36, 300, 1000, 0, 480, ['#6ad86a', '#ffb0d0', '#c8ff8a'], .2, 2.4, 6, 9, 'p', 60) + sp(26, 790, 380, 220, ['#ffb0d0', '#c8ff8a', '#fff'], 1.45, 1.1, 7, 7, 'p', 1);
  });
  add('archer_lunarbow', 'legendary', D, 1.65, 'Lunar Bow', function () {
    var ph = function (k, x, y, t) { var c = ['<circle r="26" fill="#2a3566"/>', '<path d="M-26 0A26 26 0 0 1 26 0A26 26 0 0 1 -26 0Z" fill="#2a3566"/><path d="M0 -26A26 26 0 0 1 0 26A14 26 0 0 0 0 -26Z" fill="#e8f0ff"/>', '<circle r="26" fill="#2a3566"/><path d="M0 -26A26 26 0 0 1 0 26Z" fill="#e8f0ff"/>', '<circle r="26" fill="#e8f0ff"/>'][k]; return pp(x, y, c, t, 2.4 - t); }, ar = '<path d="M-60 0H34" stroke="#dfe8ff" stroke-width="5" stroke-linecap="round"/><path d="M34 -10L64 0L34 10Z" fill="#fff"/>';
    return dim('#070c24', 0, 2.5, .6) + [0, 1, 2, 3].map(function (i) { return ph(i, 360 + i * 70, 100, .1 + i * .18) + mv(290, 300, 790, 330, .5 + i * .22, .35, ar, { ay: -30 + i * 20 }); }).join('') + gl(280, 300, 80, '#cfe0ff', .1, .8, .6) + pp(790, 330, '<circle r="90" fill="#0a0f2a" stroke="#cfe0ff" stroke-width="5"/>', 1.4, 1.1) + gl(790, 330, 160, '#ffb070', 1.6, .9, .7) + rg(790, 330, 150, 150, '#ffb070', 1.62, 1, 6) + rg(790, 330, 240, 240, '#cfe0ff', 1.7, 1, 4) +
      fl('#cfe0ff', 1.65, .35, .75) + [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return dr('M790 330L' + f(790 + Math.cos(i * .785) * 320) + ' ' + f(330 + Math.sin(i * .785) * 320), '#fff', 5, 1.65, .8); }).join('') + sp(30, 790, 330, 260, ['#fff', '#cfe0ff', '#ffb070'], 1.65, 1, 6, 8, 's') + fa(20, 100, 1000, 0, 480, '#fff', .2, 2.4, 3, 6, 's');
  });
  add('wizard_starstaff', 'legendary', D, 1.5, 'Starfall Scepter', function () {
    var o = '', i; for (i = 0; i < 12; i++) o += mv(420 + R(i) * 520, -50, 760 + R(i + 4) * 70, 300 + R(i + 7) * 60, .5 + i * .07, .6, '<path d="M0 0L-80 -60" stroke="#ffe08a" stroke-width="5" stroke-linecap="round" opacity=".7"/>' + shp('s', 20, '#fff3b0'));
    return dim('#120a3a', 0, 2.5, .55) + gl(270, 290, 90, '#ffe08a', .05, .9, .6) + orb(270, 290, 80, 7, '#fff3b0', .05, 1.2, 7, 's', 260) + o + mv(300, 290, 790, 320, 1.2, .3, shp('s', 60, '#fff') + shp('s', 36, '#ffe08a')) +
      fl('#fff3b0', 1.5, .4, .85) + gl(790, 330, 200, '#ffe08a', 1.5, 1.1, .8) + rg(790, 340, 260, 260, '#ffe08a', 1.52, 1, 7) + rg(790, 340, 150, 150, '#fff', 1.65, .9, 5) + sn(790, 330, orb(0, 0, 130, 10, ['#ffe08a', '#fff'], 0, 1, 9, 's'), 1.5, 1.1, 200) +
      [0, 1, 2, 3, 4].map(function (i) { return dr('M' + (620 + i * 70) + ' ' + (200 + (i % 2) * 120) + 'L' + (660 + (i + 1) * 70) + ' ' + (260 + ((i + 1) % 2) * 100), '#fff3b0', 3, 1.5 + i * .05, .6); }).join('') + sp(46, 790, 330, 300, ['#ffe08a', '#fff', '#ffb0f0'], 1.5, 1.2, 8, 9, 's');
  });
  add('wizard_singularity', 'legendary', D, 1.7, 'Singularity Staff', function () {
    var pull = function () { var o = '', i; for (i = 0; i < 26; i++) { var a = R(i) * 6.283, r = 240 + R(i + 5) * 120; o += mv(790 + Math.cos(a) * r, 330 + Math.sin(a) * r * .7, 790, 330, .7 + R(i + 2) * .7, .9, shp('c', 3 + R(i + 9) * 4, ['#d8b0ff', '#fff', '#7a5cff'][i % 3]), { rot: 180 }); } return o; };
    return dim('#0a0020', 0, 2.5, .6) + gl(270, 300, 70, '#9a6cff', .05, .8, .6) + mv(290, 300, 790, 330, .4, .45, '<circle r="14" fill="#fff"/><circle r="26" fill="#9a6cff" opacity=".5"/>') + pp(790, 330, '<circle r="60" fill="#000"/><circle r="64" fill="none" stroke="#d8b0ff" stroke-width="6"/>', .8, 1.7) + sn(790, 330, '<ellipse rx="170" ry="52" fill="none" stroke="#9a6cff" stroke-width="6" opacity=".8"/><ellipse rx="120" ry="34" fill="none" stroke="#fff" stroke-width="3"/>', .85, 1.5, 720) + pull() +
      rg(790, 330, 300, 300, '#9a6cff', .9, 1, 5) + rg(790, 330, 200, 200, '#d8b0ff', 1.1, .9, 5) + gl(790, 330, 120, '#000', 1.5, .5, .9) + fl('#fff', 1.7, .25, .9) + rg(790, 340, 380, 380, '#fff', 1.7, .9, 10) + rg(790, 340, 260, 260, '#d8b0ff', 1.78, .9, 7) + sp(36, 790, 330, 300, ['#d8b0ff', '#fff', '#7a5cff'], 1.7, 1, 6, 2, 'c');
  });
  add('wizard_flaskstaff', 'legendary', D, 1.35, 'Philosopher’s Flask', function () {
    var flask = '<path d="M-10 -34H10V-14L28 18Q32 34 14 34H-14Q-32 34 -28 18L-10 -14Z" fill="#b0ffd0" fill-opacity=".7" stroke="#fff" stroke-width="3"/><path d="M-26 14H26L28 18Q32 34 14 34H-14Q-32 34 -28 18Z" fill="#6aff9a"/>';
    return gl(270, 300, 70, '#6aff9a', .05, .8, .5) + fa(10, 240, 310, 340, -150, ['#b0ffd0', '#fff'], .1, .9, 8, 3, 'c') + mv(290, 300, 790, 340, .35, .8, flask, { ay: -150, rot: 540 }) +
      fl('#b0ffd0', 1.35, .3, .7) + [['#ff6a9a', -90, 40], ['#6aa8ff', 0, 90], ['#ffe14a', 90, 40], ['#6aff9a', 0, -20], ['#d86aff', -50, -60]].map(function (c, i) { return pp(790 + c[1], 340 + c[2], '<circle r="' + (60 + i * 6) + '" fill="' + c[0] + '" fill-opacity=".55"/>', 1.35 + i * .06, 1.2); }).join('') + rg(790, 350, 200, 200, '#fff', 1.38, 1, 6) + gl(790, 340, 180, '#ffe14a', 1.7, .8, .7) +
      [0, 1, 2, 3, 4, 5].map(function (i) { return mv(790, 340, 600 + i * 70, 200 + (i % 2) * 40, 1.7 + i * .05, .8, '<circle r="16" fill="#ffd54a" stroke="#c8801a" stroke-width="3"/><circle r="8" fill="none" stroke="#c8801a" stroke-width="2"/>', { ay: -50 }); }).join('') + fa(30, 600, 980, 440, -380, ['#b0ffd0', '#fff', '#ff9ad0'], 1.4, 1.2, 8, 4, 'c', 20) + sp(30, 790, 340, 230, ['#ffd54a', '#6aff9a', '#fff'], 1.4, 1.1, 6, 5, 'd');
  });
  add('wizard_cosmosstaff', 'legendary', D, 1.6, 'Staff of the Cosmos', function () {
    var planets = [[-120, '#ff9a5a', 22], [90, '#6aa8ff', 28], [-40, '#d8b0ff', 16]].map(function (p, i) { return sn(790, 330, '<g transform="translate(' + (p[0] * 1.6) + ' 0)"><circle r="' + p[2] + '" fill="' + p[1] + '"/><ellipse rx="' + p[2] * 1.7 + '" ry="' + p[2] * .4 + '" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="3"/></g>', 1.0 + i * .1, 1.5, 360 + i * 120); }).join('');
    return dim('#08051c', 0, 2.5, .65) + fa(40, 0, 1000, 0, 500, '#fff', .1, 2.4, 2.4, 4, 'c', 0) + gl(270, 300, 80, '#b08cff', .05, .8, .6) + orb(270, 300, 80, 6, ['#ff9a5a', '#6aa8ff', '#fff'], .05, 1, 8, 'c', 300) +
      '<g class="wx wx-sk" ' + U(.45, 1) + '><rect x="290" y="288" width="500" height="24" rx="12" fill="#b08cff" fill-opacity=".7"/><rect x="290" y="296" width="500" height="8" rx="4" fill="#fff"/></g>' + sn(790, 330, '<path d="M0 0Q60 -20 100 20Q140 80 60 120Q-40 150 -110 70Q-170 -10 -80 -90Q20 -160 140 -100" fill="none" stroke="#d8b0ff" stroke-width="10" stroke-linecap="round" opacity=".75"/><path d="M0 0Q40 -14 70 14Q96 56 40 84" fill="none" stroke="#fff" stroke-width="5"/>', 1.0, 1.4, 540) + planets + mv(1000, 40, 600, 300, 1.1, .5, '<path d="M0 0L90 -30" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle r="9" fill="#fff"/>') +
      fl('#d8b0ff', 1.6, .4, .8) + gl(790, 330, 220, '#b08cff', 1.6, 1.1, .8) + rg(790, 340, 280, 280, '#d8b0ff', 1.62, 1, 8) + rg(790, 340, 170, 170, '#fff', 1.75, .9, 5) + sp(46, 790, 330, 320, ['#fff', '#ff9a5a', '#6aa8ff', '#d8b0ff'], 1.6, 1.1, 7, 6, 's');
  });
  add('engineer_tesla', 'legendary', D, 1.4, 'Tesla Rod', function () {
    var o = '', i; for (i = 0; i < 5; i++) o += bo(280, 300, 790 + (i - 2) * 30, 330 + (i - 2) * 40, i % 2 ? '#fff' : '#9ae8ff', 5, 1.4 + i * .08, .5, i * 13);
    return gl(280, 300, 70, '#9ae8ff', .05, .8, .6) + [0, 1, 2].map(function (i) { return bo(280 + i * 10, 300, 780, 330, '#9ae8ff', 4, .3 + i * .12, .4, i * 5); }).join('') + pp(790, 330, '<circle r="40" fill="#fff"/><circle r="64" fill="#9ae8ff" fill-opacity=".4"/>', .9, 1.2) + [0, 1, 2, 3].map(function (i) { return bo(790, 330, 790 + Math.cos(i * 1.57 + .5) * 260, 330 + Math.sin(i * 1.57 + .5) * 200, '#9ae8ff', 4, 1.0 + i * .08, .5, i * 7 + 3); }).join('') + o + fl('#fff', 1.4, .3, .9) + dim('#0a1a30', 1.35, .6, .5) + rg(790, 340, 280, 280, '#9ae8ff', 1.45, 1, 8) + rg(790, 340, 170, 170, '#fff', 1.55, .9, 5) + sp(40, 790, 330, 280, ['#fff', '#9ae8ff', '#ffe14a'], 1.4, 1.1, 5, 5, 'l') + fa(16, 600, 980, 150, 220, '#9ae8ff', 1.7, .7, 4, 3, 'c');
  });
  add('engineer_teslawrench', 'legendary', D, 1.35, 'Tesla Wrench', function () {
    var wr = '<rect x="-50" y="-8" width="100" height="16" rx="8" fill="#cfd6e0" stroke="#6a7585" stroke-width="3"/><path d="M50 -26a20 20 0 1 1 0 52a14 14 0 0 0 0 -52Z" fill="#cfd6e0" stroke="#6a7585" stroke-width="3"/>';
    return gl(280, 300, 70, '#ffe14a', .05, .7, .5) + mv(290, 300, 790, 330, .3, .75, wr + '<circle r="46" fill="none" stroke="#9ae8ff" stroke-width="4" stroke-dasharray="8 8"/>', { rot: 900, ay: -90 }) + aft(4, .35, .7, 290, 300, 790, 330, '<circle r="18" fill="#9ae8ff"/>', .45) + [0, 1, 2, 3].map(function (i) { return bo(290 + i * 110, 300 - Math.sin(i) * 50, 400 + i * 110, 300 - Math.sin(i + 1) * 50, '#9ae8ff', 4, .4 + i * .1, .4, i * 3); }).join('') +
      fl('#ffe14a', 1.35, .3, .7) + rg(790, 340, 220, 220, '#ffe14a', 1.38, 1, 7) + sn(790, 330, '<path d="M-70 0a70 70 0 0 1 140 0M0 -70a70 70 0 0 1 0 140" fill="none" stroke="#cfd6e0" stroke-width="10" stroke-dasharray="26 18"/>', 1.4, 1.1, 360) + [0, 1, 2, 3, 4, 5].map(function (i) { return bo(790, 330, 790 + Math.cos(i * 1.05) * 230, 330 + Math.sin(i * 1.05) * 180, '#9ae8ff', 4, 1.4 + i * .05, .5, i * 5); }).join('') + sp(36, 790, 330, 270, ['#ffe14a', '#cfd6e0', '#9ae8ff'], 1.4, 1.1, 8, 3, 'd', 1);
  });
  add('engineer_pendulum', 'legendary', D, 1.5, 'Pendulum Hammer', function () {
    var pend = '<path d="M0 -300V0" stroke="#8a93a2" stroke-width="6"/><rect x="-50" y="-4" width="100" height="62" rx="10" fill="#7a8595" stroke="#3a4250" stroke-width="5"/><rect x="-62" y="-4" width="124" height="14" rx="6" fill="#cfd6e0"/>';
    return gl(500, 40, 70, '#ffe14a', .05, 1.3, .4) + '<g transform="translate(500 -20)"><g class="wx" style="animation:wxpend 1.5s ease-in-out .1s both;--d:.1s;--u:1.5s;transform-origin:50% 0;transform-box:view-box">' + pend + '</g></g>' + [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return pp(150 + i * 100, 60 + (i % 2) * 40, '<circle r="30" fill="none" stroke="#cfd6e0" stroke-width="6" stroke-dasharray="8 6"/>', .1 + i * .08, 1); }).join('') +
      fl('#fff', 1.5, .3, .8) + rg(790, 450, 320, 56, '#ffe14a', 1.52, 1, 10) + rg(790, 450, 200, 34, '#fff', 1.65, .9, 6) + rg(790, 450, 460, 70, '#cfd6e0', 1.75, 1, 6) + crk(790, 465, '#2a1a10', 1.5, 1) + sp(24, 790, 400, 260, '#cfd6e0', 1.5, 1.1, 14, 3, 'c', 1) + sp(22, 790, 380, 240, ['#ffe14a', '#fff'], 1.5, 1, 7, 6, 'd', 1) + [0, 1, 2, 3].map(function (i) { return mv(790, 380, 790 + (i - 1.5) * 140, 120, 1.5, .9, '<circle r="20" fill="none" stroke="#cfd6e0" stroke-width="8" stroke-dasharray="10 8"/>', { rot: 360 }); }).join('');
  });
  add('engineer_plasmaspanner', 'legendary', D, 1.45, 'Ion Spanner', function () {
    return gl(280, 300, 80, '#5ae8ff', .05, .9, .6) + orb(280, 300, 70, 8, '#5ae8ff', .05, 1.1, 6, 'c', 400) + sn(280, 300, '<circle r="46" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="10 10"/>', .1, 1, 360) + '<g class="wx wx-sk" ' + U(.55, 1) + '><rect x="290" y="286" width="500" height="28" rx="14" fill="#5ae8ff" fill-opacity=".6"/><rect x="290" y="294" width="500" height="12" rx="6" fill="#fff"/></g>' + [0, 1, 2, 3].map(function (i) { return rg(420 + i * 100, 300, 24, 70, '#5ae8ff', .6 + i * .12, .5, 4); }).join('') +
      fl('#5ae8ff', 1.45, .35, .8) + gl(790, 330, 200, '#5ae8ff', 1.45, 1.1, .8) + sn(790, 330, '<circle r="120" fill="none" stroke="#5ae8ff" stroke-width="8" stroke-dasharray="40 16"/><circle r="80" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="14 10"/>', 1.45, 1.1, -360) + rg(790, 340, 290, 290, '#5ae8ff', 1.5, 1, 9) + rg(790, 340, 170, 170, '#fff', 1.62, .9, 5) + sp(40, 790, 330, 290, ['#5ae8ff', '#fff', '#b08cff'], 1.45, 1.1, 6, 5, 'd') + bo(790, -20, 790, 330, '#9ae8ff', 6, 1.45, .6, 3);
  });
  add('striker_goldgloves', 'legendary', D, 1.2, 'Golden Gauntlets', function () {
    var fist = '<path d="M-32 -12Q-10 -36 24 -22Q44 -6 26 20Q0 34 -28 16Z" fill="#ffd54a" stroke="#c8801a" stroke-width="4"/><path d="M-8 -10l30 4M-10 2l34 2" stroke="#fff3b0" stroke-width="4"/>', o = '', i;
    for (i = 0; i < 6; i++) o += mv(280, 300 + (i % 3) * 20, 760, 310 + (i % 3) * 26, .1 + i * .14, .26, fist) + pp(770, 310 + (i % 3) * 26, shp('s', 44, '#fff3b0'), .34 + i * .14, .3) + rg(790, 330, 90, 90, '#ffd54a', .34 + i * .14, .4, 5) + sp(7, 770, 320, 120, ['#ffd54a', '#fff'], .34 + i * .14, .5, 5, i * 3, 'd');
    return gl(280, 300, 80, '#ffd54a', .05, .6, .6) + o + sl(250, 330, 760, 330, '#ffd54a', 30, .95, .4) + co(790, 480, 130, 520, '#ffd54a', 1.2, 1.2, .85) + co(790, 480, 60, 520, '#fff', 1.22, 1.1, .95) + fl('#fff3b0', 1.2, .4, .9) + rg(790, 450, 300, 50, '#ffd54a', 1.22, 1, 9) + rg(790, 340, 220, 220, '#fff', 1.3, 1, 6) + sp(46, 790, 330, 300, ['#ffd54a', '#fff', '#ff9a2a'], 1.2, 1.3, 7, 5, 'c', 1) + fa(26, 600, 980, 420, -380, '#ffd54a', 1.3, 1.1, 5, 4, 's', 20);
  });
  add('striker_plasmafists', 'legendary', D, 1.25, 'Plasma Knuckles', function () {
    var fist = '<path d="M-30 -10Q-8 -34 24 -20Q42 -4 26 18Q0 32 -26 14Z" fill="#ff2fb3"/><path d="M-10 -6Q6 -18 18 -6Q22 6 8 12Q-8 14 -14 4Z" fill="#5ae8ff"/>', o = '', i;
    for (i = 0; i < 5; i++) o += aft(3, .1 + i * .16, .3, 280, 300 + i * 12, 770, 320 + i * 10, fist, .5) + mv(280, 300 + i * 12, 770, 320 + i * 10, .1 + i * .16, .3, fist) + rg(790, 330, 100, 100, i % 2 ? '#5ae8ff' : '#ff2fb3', .38 + i * .16, .5, 6) + bo(770, 330, 770 + R(i) * 160, 120 + R(i + 3) * 300, '#5ae8ff', 4, .4 + i * .16, .4, i * 7);
    return dim('#14052a', 0, 2.2, .4) + gl(280, 300, 80, '#ff2fb3', .05, .7, .6) + o + fl('#fff', 1.25, .3, .9) + gl(790, 330, 200, '#ff2fb3', 1.25, 1.2, .8) + gl(790, 330, 120, '#5ae8ff', 1.3, 1.1, .8) + rg(790, 340, 320, 320, '#ff2fb3', 1.28, 1.1, 10) + rg(790, 340, 200, 200, '#5ae8ff', 1.4, 1, 7) + rg(790, 340, 110, 110, '#fff', 1.5, .9, 5) + sp(46, 790, 330, 300, ['#ff2fb3', '#5ae8ff', '#fff'], 1.25, 1.2, 7, 4, 'd') + sl(640, 170, 900, 480, '#5ae8ff', 30, 1.3, .5, 40);
  });
  add('striker_windstaff', 'legendary', D, 1.5, 'Bo of the Four Winds', function () {
    var tw = function (x, t, c) { var o = '', i; for (i = 0; i < 6; i++) o += '<path d="M' + (-20 - i * 14) + ' ' + (-i * 56) + 'Q0 ' + (-i * 56 - 20) + ' ' + (20 + i * 14) + ' ' + (-i * 56) + '" fill="none" stroke="' + c + '" stroke-width="7" stroke-linecap="round" opacity="' + f(.9 - i * .1) + '"/>'; return '<g transform="translate(' + x + ' 480)"><g class="wx wx-cl" ' + U(t, 1.2, '--op:.9') + '>' + o + '</g></g>'; };
    return gl(280, 300, 70, '#bff0ff', .05, .8, .5) + sn(280, 300, '<path d="M-90 0H90" stroke="#7a5a2a" stroke-width="9" stroke-linecap="round"/>' + orb(0, 0, 80, 4, ['#bff0ff', '#c8ff8a', '#ffe08a', '#ffb0b0'], 0, 1, 12, 'p'), .1, 1, 720) + [0, 1, 2, 3].map(function (i) { return mv(290, 300, 790, 330 + (i - 1.5) * 30, .6 + i * .1, .5, '<path d="M-60 0Q-30 -20 0 0T60 0" fill="none" stroke="' + ['#bff0ff', '#c8ff8a', '#ffe08a', '#ffb0b0'][i] + '" stroke-width="8" stroke-linecap="round"/>', { rot: 0 }); }).join('') +
      tw(790, 1.3, '#bff0ff') + tw(740, 1.38, '#c8ff8a') + tw(840, 1.42, '#ffe08a') + fl('#e6faff', 1.5, .35, .65) + rg(790, 450, 300, 50, '#bff0ff', 1.5, 1, 8) + rg(790, 340, 220, 220, '#fff', 1.6, 1, 5) + sn(790, 330, orb(0, 0, 150, 12, ['#c8ff8a', '#bff0ff'], 0, 1, 9, 'p'), 1.4, 1.1, 720) + fa(40, 300, 1000, 120, 160, ['#c8ff8a', '#bff0ff', '#fff'], .5, 2, 7, 5, 'p', 200);
  });
  add('striker_dragonfist', 'legendary', D, 1.5, 'Dragon Scale Fists', function () {
    var body = 'M280 320C360 200 440 440 540 320S700 230 770 330', head = '<path d="M-50 -14Q0 -44 56 -6Q10 34 -50 14Z" fill="#ffd54a" stroke="#c8801a" stroke-width="4"/><path d="M-20 -18L-6 -46L6 -18Z M10 -14L24 -40L30 -10Z" fill="#ff5a2a"/><circle cx="26" cy="-6" r="5" fill="#fff"/><circle cx="27" cy="-6" r="2" fill="#000"/>';
    return gl(280, 310, 80, '#ff7a2f', .05, .9, .6) + dr(body, '#ff5a2a', 34, .2, 1.1) + dr(body, '#ffd54a', 18, .24, 1.05) + dr(body, '#fff3b0', 6, .3, .95) + mv(280, 320, 780, 330, .2, .85, head, { ay: -60 }) + sp(22, 540, 320, 160, ['#ffd54a', '#ff7a2f'], .6, 1, 8, 3, 'd') + rg(500, 320, 60, 100, '#ffd54a', .8, .6, 5) +
      fl('#ffb347', 1.5, .4, .85) + gl(790, 330, 220, '#ff7a2f', 1.5, 1.1, .8) + rg(790, 340, 300, 300, '#ffd54a', 1.52, 1, 9) + rg(790, 340, 180, 180, '#fff', 1.65, .9, 5) + [0, 1, 2, 3, 4, 5, 6, 7].map(function (i) { return dr('M790 330L' + f(790 + Math.cos(i * .785) * 300) + ' ' + f(330 + Math.sin(i * .785) * 300), '#ff7a2f', 8, 1.52, .8); }).join('') + sp(46, 790, 330, 320, ['#ffd54a', '#ff7a2f', '#c84a1a', '#fff'], 1.5, 1.2, 8, 6, 'd', 1) + fa(24, 600, 980, 440, -400, '#ffb347', 1.6, 1, 6, 5, 'c', 30);
  });

  function info(id) { var s = S[id]; return s ? { rar: s.rar, dur: s.dur, hit: s.hit, name: s.name } : null; }
  function wid(cosList) { var r = null; (cosList || []).forEach(function (id) { if (S[id]) r = id; }); return r; }
  function play(o) {
    var s = S[o.id]; if (!s || !o.stage || document.hidden) return null;
    if (w.matchMedia && w.matchMedia('(prefers-reduced-motion: reduce)').matches) return null;
    var el = document.createElement('div'), col = s.rar === 'legendary' ? '#ffb347' : '#c07aff';
    el.className = 'wx-ov' + (o.side === 'guest' ? ' guest' : ''); el.style.setProperty('--wc', col);
    el.innerHTML = '<svg viewBox="0 0 1000 500" preserveAspectRatio="none">' + s.fn() + '</svg>';
    var nm = document.createElement('div'); nm.className = 'wx-nm'; nm.style.setProperty('--u', s.dur + 's'); nm.style.setProperty('--wc', col); nm.textContent = s.name; el.appendChild(nm);
    o.stage.appendChild(el);
    setTimeout(function () { if (o.onHit) o.onHit(); }, s.hit * 1000);
    setTimeout(function () { el.remove(); if (o.onEnd) o.onEnd(); }, s.dur * 1000 + 150);
    return { dur: s.dur, hit: s.hit };
  }
  var pend = document.createElement('style'); pend.textContent = '@keyframes wxpend{0%{transform:rotate(-70deg);opacity:0}8%{opacity:1}55%{transform:rotate(0)}70%{transform:rotate(14deg)}100%{transform:rotate(-8deg);opacity:0}}'; try { document.head.appendChild(pend); } catch (e) {}
  w.HubWfx = { play: play, info: info, weaponOf: wid, SCENES: S };
})(window);
