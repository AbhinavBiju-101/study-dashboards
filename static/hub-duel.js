/* Friend duel arena: lobby, battle screen, result. The server decides everything; this file draws it. */
(function (w) {
  var S = w.HubSocial, I = w.HubIcons, C = w.HubChars, root = document.getElementById('arena'), code = root.dataset.code;
  var E = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var LAND = [['meadow', 'Meadow'], ['desert', 'Desert'], ['night', 'Night forest'], ['snow', 'Snowfield'], ['volcano', 'Volcano'], ['ruins', 'Sunset Ruins'], ['sky', 'Cloud Citadel'], ['dojo', 'Dojo'], ['colosseum', 'Colosseum'], ['neon', 'Neon Circuit'], ['cosmos', 'Cosmos'], ['citadel', 'Celestial Citadel'], ['throne', 'Throne of Legends']];
  /* unlock rules (mirror arena_req() in social.sql): ['tier', n] = league tier n (level 5n+1), ['duels', n] = n duels played */
  var LREQ = { ruins: ['tier', 1], sky: ['tier', 3], dojo: ['duels', 5], colosseum: ['duels', 25], neon: ['duels', 50], cosmos: ['duels', 100], citadel: ['tier', 8], throne: ['tier', 9] };
  w.HubArena = { scene: function (k) { return scene(k); }, LAND: LAND };
  function landLock(k) {
    var r = LREQ[k], m = S.cachedMe && S.cachedMe(); if (!r || !m) return '';
    if (r[0] === 'tier') { var t = Math.min(9, Math.floor((S.level(m.xp, m.cls).level - 1) / 5)); return t >= r[1] ? '' : 'Level ' + (r[1] * 5 + 1); }
    var n = (m.stats && m.stats.duels) || 0; return n >= r[1] ? '' : n + ' / ' + r[1] + ' duels';
  }
  var st = null, id = null, lastEv = 0, timer = null, chan = null, busy = false, view = null, viewRes = null, picked = null, notice = '', saveT = null, lastStatus = '', fxBusy = {}, deadQ = 0, deadT = 0, deadS = 0, stageBuilt = false, pose = { host: 'idle', guest: 'idle' }, big = false, curMode = null, mqL = w.matchMedia ? w.matchMedia('(orientation: landscape) and (max-height: 520px)') : { matches: false }, cardCache = {}, shownAt = 0, revealIdx = -1, revealT = null, readied = false, lastOk = Date.now(), rtt = 150, flashUntil = 0, offEl = null;


  /* ---------- living arenas: crowds, flames, drifting dust and other loops layered over the painted scenes ---------- */
  function ar(k) {
    var o = '', i, A = function (n, d, extra) { return ' class="' + n + '" style="animation-delay:' + d + 's' + (extra || '') + '"'; };
    function spect(x, y, s, c, hat, arms, d) {
      return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><g' + A('da-bob', d, ';animation-duration:' + (.55 + (d * 7 % 5) * .08).toFixed(2) + 's') + '>' + (arms ? '<g' + A('da-arm', d) + ' stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"><path d="M-7 4L-13 -10"/><path d="M7 4L13 -12"/></g>' : '') + '<rect x="-8" y="2" width="16" height="16" rx="6" fill="' + c + '"/><circle cy="-3" r="6.4" fill="#f1c9a0"/>' + (hat ? '<path d="M-6.4 -4Q0 -13 6.4 -4Z" fill="' + hat + '"/>' : '') + '</g></g>';
    }
    function flame(x, y, s, d, c1, c2) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><g' + A('da-fl', d) + '><path d="M-9 0Q-16 -16 -5 -34Q-3 -19 4 -26Q13 -11 9 0Z" fill="' + (c1 || '#ff7a2f') + '"/><path d="M-4 0Q-7 -10 -1 -19Q5 -10 4 0Z" fill="' + (c2 || '#ffd54a') + '"/></g></g>'; }
    function mote(n, x0, x1, y0, y1, c, seed, cls) { var m = '', q; for (q = 0; q < n; q++) { var rr = function (j) { var t = Math.sin((q + seed) * 91.7 + j * 12.9) * 43758.5; return t - Math.floor(t); }; m += '<circle cx="' + (x0 + rr(1) * (x1 - x0)).toFixed(0) + '" cy="' + (y0 + rr(2) * (y1 - y0)).toFixed(0) + '" r="' + (1.2 + rr(3) * 2).toFixed(1) + '" fill="' + c + '"' + A(cls || 'da-rise', (rr(4) * 5).toFixed(2), ';animation-duration:' + (3 + rr(5) * 4).toFixed(1) + 's') + '/>'; } return m; }
    if (k === 'colosseum') {
      var cols = ['#d94a3a', '#3a6fd9', '#f2c94c', '#f4efe0', '#5aa84a', '#a05ad9'], hats = [null, '#5a3a1a', null, '#2a2a2a', null];
      for (i = 0; i < 34; i++) o += spect(14 + i * 29.6 + (i % 2) * 6, 150 + (i % 3) * 3, .95, cols[i % 6], hats[i % 5], i % 3 !== 0, (i * .13).toFixed(2));
      for (i = 0; i < 30; i++) o += spect(28 + i * 32.4, 172 + (i % 2) * 3, 1.05, cols[(i + 2) % 6], hats[(i + 1) % 5], i % 2 === 0, (i * .17).toFixed(2));
      for (i = 0; i < 26; i++) o += spect(12 + i * 38.4, 196 + (i % 3) * 3, 1.15, cols[(i + 4) % 6], hats[(i + 3) % 5], i % 3 !== 1, (i * .11).toFixed(2));
      o += '<g' + A('da-wave', 0) + '><path d="M120 72h44l-10 14 10 14h-44Z" fill="#b4281f"/></g><g' + A('da-wave', .7) + '><path d="M880 72h-44l10 14 -10 14h44Z" fill="#2a5fd0"/></g>';
      for (i = 0; i < 5; i++) o += '<path d="M' + (200 + i * 150) + ' 120V96" stroke="#5a3a1a" stroke-width="3"/><g' + A('da-wave', i * .3) + '><path d="M' + (200 + i * 150) + ' 96h30l-7 10 7 10h-30Z" fill="' + cols[i % 6] + '"/></g>';
      o += flame(60, 330, 1.3, 0) + flame(940, 330, 1.3, .4) + flame(250, 296, .8, .2) + flame(750, 296, .8, .6) + mote(16, 0, 1000, 250, 320, '#e8d09a', 3, 'da-dust') + mote(12, 20, 980, 120, 200, '#f2c94c', 7, 'da-conf');
    }
    if (k === 'ruins') {
      o += mote(26, 0, 1000, 150, 330, '#ffe2b0', 11, 'da-dust') + '<g transform="translate(230 190)" opacity=".35">' + [0, 1, 2, 3, 4, 5, 6].map(function (n) { return '<path' + A('da-sunr', n * .6) + ' d="M0 0L' + (Math.cos(n * .9) * 520).toFixed(0) + ' ' + (Math.sin(n * .9) * 520).toFixed(0) + 'L' + (Math.cos(n * .9 + .22) * 520).toFixed(0) + ' ' + (Math.sin(n * .9 + .22) * 520).toFixed(0) + 'Z" fill="#fff0c8"/>'; }).join('') + '</g>';
      o += flame(320, 330, 1, 0) + flame(690, 332, 1, .5) + '<g stroke="#4a7a3a" stroke-width="3" fill="none" stroke-linecap="round">' + [150, 430, 560, 820].map(function (x, n) { return '<path' + A('da-sway', n * .4) + ' d="M' + x + ' 306q-6 18 2 34M' + (x + 8) + ' 308q8 14 2 28"/>'; }).join('') + '</g>';
      for (i = 0; i < 6; i++) o += '<rect' + A('da-fallp', i * 1.1, ';animation-duration:5s') + ' x="' + (480 + (i % 3) * 30) + '" y="170" width="5" height="5" fill="#c4aa7c"/>';
    }
    if (k === 'sky') {
      o += '<g transform="translate(150 250)">' + '<g' + A('da-float', 0) + '><path d="M-60 0Q0 40 60 0Q40 -6 0 -6T-60 0Z" fill="#9cc47a"/><path d="M-50 4Q0 56 50 4Q30 24 0 26T-50 4Z" fill="#a98c6a"/></g></g>' + '<g transform="translate(880 210)"><g' + A('da-float', 1.2) + '><path d="M-50 0Q0 34 50 0Q34 -6 0 -6T-50 0Z" fill="#9cc47a"/><path d="M-42 4Q0 44 42 4Q26 20 0 22T-42 4Z" fill="#a98c6a"/></g></g>';
      o += '<g stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" opacity=".7">' + [0, 1, 2, 3, 4].map(function (n) { return '<path' + A('da-wind', n * .9, ';animation-duration:' + (3.4 + n * .4) + 's') + ' d="M0 ' + (100 + n * 46) + 'h' + (70 + n * 12) + 'q14 0 14 -10"/>'; }).join('') + '</g>';
      o += '<g class="dl-bd" stroke="#fff" stroke-width="2.4" fill="none" style="animation-delay:-2s"><path d="M300 190q8 -8 16 0q8 -8 16 0"/><path d="M340 170q6 -6 12 0q6 -6 12 0"/><path d="M380 200q6 -6 12 0q6 -6 12 0"/></g>' + mote(14, 0, 1000, 180, 330, '#fff', 19, 'da-dust');
    }
    if (k === 'dojo') {
      o += [100, 900].map(function (x, n) { return '<g transform="translate(' + x + ' 40)"><g' + A('da-sway', n * .7) + '><path d="M0 0V30" stroke="#2a1a12" stroke-width="3"/><ellipse cy="52" rx="22" ry="28" fill="#ee6a3a" stroke="#6a1a0a" stroke-width="3"/><ellipse cy="52" rx="10" ry="26" fill="#ffd23f" opacity=".55"/></g></g>'; }).join('');
      o += flame(330, 252, .8, 0, '#ffb347', '#fff0a0') + flame(670, 252, .8, .5, '#ffb347', '#fff0a0') + '<g stroke="#e8e0d0" stroke-width="3" fill="none" opacity=".4" stroke-linecap="round">' + [336, 676].map(function (x, n) { return '<path' + A('da-smoke', n * 1.2) + ' d="M' + x + ' 238q-10 -16 0 -30t0 -30"/>'; }).join('') + '</g>';
      for (i = 0; i < 10; i++) o += '<g transform="translate(' + (40 + i * 100) + ' 0)"><path' + A('da-fallp', i * .8, ';animation-duration:6s') + ' d="M0 20Q6 14 12 20Q6 26 0 20Z" fill="#ffb0cf" opacity=".85"/></g>';
      o += '<path' + A('da-wave', 0) + ' d="M440 60H560V190L500 210 440 190Z" fill="none" stroke="#f4d98a" stroke-width="2" opacity=".35"/>';
    }
    if (k === 'neon') {
      o += '<g opacity=".5">' + [0, 1, 2, 3, 4, 5].map(function (n) { return '<rect' + A('da-scan', n * .5) + ' x="0" y="' + (20 + n * 40) + '" width="1000" height="3" fill="#3ff0ff"/>'; }).join('') + '</g>';
      o += '<g transform="translate(790 120)">' + '<circle' + A('da-pulse', 0) + ' r="76" fill="none" stroke="#ff2fb3" stroke-width="3" opacity=".6"/><circle' + A('da-pulse', .8) + ' r="96" fill="none" stroke="#3ff0ff" stroke-width="2" opacity=".5"/></g>';
      o += '<g fill="none" stroke-width="3">' + [[120, 160, '#ff2fb3'], [260, 110, '#3ff0ff'], [900, 230, '#ffd23f'], [430, 190, '#7a5cff']].map(function (q, n) { return '<g transform="translate(' + q[0] + ' ' + q[1] + ')"><path' + A('da-spinS', 0, ';animation-duration:' + (8 + n * 3) + 's') + ' d="M0 -16L14 8H-14Z" stroke="' + q[2] + '"/></g>'; }).join('') + '</g>';
      o += '<g' + A('da-flick', 0) + '><rect x="60" y="62" width="150" height="34" rx="6" fill="none" stroke="#ff2fb3" stroke-width="3"/><text x="135" y="86" text-anchor="middle" font-family="monospace" font-size="20" font-weight="900" fill="#ff7ad0">VERSUS</text></g>';
      o += mote(18, 0, 1000, 160, 330, '#3ff0ff', 23, 'da-rise');
    }
    if (k === 'cosmos') {
      for (i = 0; i < 40; i++) o += '<circle' + A('dl-tw', (i * .31).toFixed(2), ';animation-duration:' + (1.6 + (i % 5) * .5) + 's') + ' cx="' + ((i * 197) % 1000) + '" cy="' + ((i * 83) % 290 + 6) + '" r="' + (i % 4 ? 1.1 : 2) + '" fill="#fff"/>';
      o += '<g' + A('da-shoot', 0, ';animation-duration:7s') + '><path d="M0 0L-90 -50" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".8"/><circle r="3" fill="#fff"/></g><g' + A('da-shoot', 3.6, ';animation-duration:9s') + '><path d="M0 0L-90 -50" stroke="#ffd7a0" stroke-width="2.4" stroke-linecap="round" opacity=".8"/><circle r="3" fill="#ffd7a0"/></g>';
      o += '<g transform="translate(790 120)"><ellipse' + A('da-pulse', 0) + ' rx="130" ry="24" fill="none" stroke="#f4d18a" stroke-width="2" opacity=".5"/></g><g transform="translate(200 90)"><circle' + A('da-pulse', .5) + ' r="44" fill="none" stroke="#7ab8ff" stroke-width="2" opacity=".5"/></g>';
      o += '<g transform="translate(500 60)"><circle' + A('da-orbit', 0, ';animation-duration:14s') + ' cx="0" cy="0" r="3" fill="#fff"/></g>' + '<ellipse' + A('da-pulse', 0) + ' cx="500" cy="250" rx="400" ry="60" fill="#7a5cff" opacity=".12"/>' + mote(14, 0, 1000, 250, 340, '#b8aaff', 29, 'da-rise');
    }
    if (k === 'citadel') {
      o += '<g transform="translate(500 190)" opacity=".5">' + [0, 1, 2, 3, 4, 5, 6, 7].map(function (n) { return '<path' + A('da-sunr', n * .5) + ' d="M0 0L' + (Math.cos(n * .78) * 560).toFixed(0) + ' ' + (Math.sin(n * .78) * 560).toFixed(0) + 'L' + (Math.cos(n * .78 + .16) * 560).toFixed(0) + ' ' + (Math.sin(n * .78 + .16) * 560).toFixed(0) + 'Z" fill="#fff"/>'; }).join('') + '</g>';
      o += '<g transform="translate(500 190)"><g' + A('da-spinS', 0, ';animation-duration:40s') + '><circle r="150" fill="none" stroke="#fff" stroke-width="2.4" stroke-dasharray="10 14" opacity=".7"/></g><g' + A('da-spinS', 0, ';animation-duration:28s;animation-direction:reverse') + '><circle r="112" fill="none" stroke="#ffd35a" stroke-width="2.4" stroke-dasharray="4 10" opacity=".8"/></g></g>';
      o += [320, 680, 410, 590].map(function (x, n) { return '<g transform="translate(' + x + ' ' + (n < 2 ? 120 : 70) + ')"><path' + A('da-wave', n * .5) + ' d="M0 0h34l-8 12 8 12h-34Z" fill="' + (n % 2 ? '#7a5cff' : '#ffd35a') + '"/><path d="M0 -4V60" stroke="#b9a8e6" stroke-width="3"/></g>'; }).join('');
      for (i = 0; i < 10; i++) o += '<g transform="translate(' + (50 + i * 100) + ' 330)"><g' + A('da-lant', (i * .7).toFixed(2), ';animation-duration:' + (7 + i % 3) + 's') + '><ellipse rx="7" ry="9" fill="#ffd9a0"/><ellipse rx="14" ry="16" fill="#ffd9a0" opacity=".3"/></g></g>';
      o += mote(20, 0, 1000, 60, 300, '#fff', 31, 'da-dust');
    }
    if (k === 'throne') {
      o += '<g transform="translate(500 210)" opacity=".55">' + [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (n) { return '<path' + A('da-sunr', n * .45) + ' d="M0 0L' + (Math.cos(n * .7) * 640).toFixed(0) + ' ' + (Math.sin(n * .7) * 640).toFixed(0) + 'L' + (Math.cos(n * .7 + .14) * 640).toFixed(0) + ' ' + (Math.sin(n * .7 + .14) * 640).toFixed(0) + 'Z" fill="#ffe08a"/>'; }).join('') + '</g>';
      o += flame(60, 306, 1.5, 0) + flame(940, 306, 1.5, .3) + flame(180, 306, 1.1, .5) + flame(820, 306, 1.1, .7) + flame(380, 302, .8, .2, '#ff4a1a', '#ffd54a') + flame(620, 302, .8, .6, '#ff4a1a', '#ffd54a');
      o += '<g transform="translate(500 120)"><circle' + A('da-pulse', 0) + ' r="30" fill="#ff5a4a" opacity=".6"/></g><g transform="translate(500 210)"><g' + A('da-spinS', 0, ';animation-duration:30s') + '><circle r="120" fill="none" stroke="#ffcf6a" stroke-width="3" stroke-dasharray="14 12" opacity=".7"/></g><g' + A('da-spinS', 0, ';animation-duration:20s;animation-direction:reverse') + '><circle r="84" fill="none" stroke="#fff3b0" stroke-width="2" stroke-dasharray="4 8" opacity=".7"/></g></g>';
      for (i = 0; i < 40; i++) { var ex = (i * 97) % 1000; o += '<circle' + A('da-ember', (i * .23).toFixed(2), ';animation-duration:' + (3 + (i % 5) * .7) + 's') + ' cx="' + ex + '" cy="' + (300 - (i % 4) * 10) + '" r="' + (1.4 + (i % 3) * .6) + '" fill="' + (i % 2 ? '#ffb347' : '#ffe08a') + '"/>'; }
      o += '<g fill="#ffcf6a" opacity=".85">' + [0, 1, 2, 3, 4, 5].map(function (n) { return '<path' + A('dl-tw', n * .5) + ' d="M' + (400 + n * 40) + ' ' + (60 + (n % 3) * 30) + 'l4 8 8 4 -8 4 -4 8 -4 -8 -8 -4 8 -4z"/>'; }).join('') + '</g>';
    }
    return o;
  }

  /* ---------- landscapes ---------- */
  function scene(k) {
    var g = 'x' + k, o = '', i, j;
    var SKY = { meadow: ['#6ec3f0', '#e9f7ff'], desert: ['#f2a65a', '#fde9c4'], night: ['#0a1233', '#35477a'], snow: ['#9cc3e0', '#f4f9fd'], volcano: ['#1f0c10', '#c24a2a'], ruins: ['#f0a868', '#fde6c4'], sky: ['#3f86e0', '#dff1ff'], dojo: ['#3a2a22', '#8a6446'], colosseum: ['#6fb0e8', '#f8ead0'], neon: ['#10052a', '#4a1470'], cosmos: ['#01020c', '#1c1258'], citadel: ['#1a1450', '#f6c5e8'], throne: ['#2a0a02', '#ffcf6a'] }[k];
    var GR = { meadow: ['#6bb85a', '#47903d'], desert: ['#e0b46a', '#c28f3f'], night: ['#2c5a46', '#1b3a2c'], snow: ['#f1f6fa', '#c3d3e2'], volcano: ['#4a3a38', '#241b1a'], ruins: ['#8aa06a', '#5c7646'], sky: ['#f2f8ff', '#bcd3ee'], dojo: ['#caa066', '#9a6c36'], colosseum: ['#ecd093', '#c8a25a'], neon: ['#1c0a3c', '#0a0422'], cosmos: ['#2c2258', '#120d32'], citadel: ['#f4eefc', '#b9a8e6'], throne: ['#5a3a12', '#2a1806'] }[k];
    function cloud(x, y, s, c, op, cls) { return '<g class="' + (cls || 'dl-cl') + '" opacity="' + op + '" fill="' + c + '" transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><ellipse cx="0" cy="0" rx="62" ry="18"/><ellipse cx="34" cy="-12" rx="36" ry="18"/><ellipse cx="-30" cy="-9" rx="30" ry="14"/></g>'; }
    function pine(x, y, s, c1, c2) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><rect x="-4" y="-6" width="8" height="22" fill="#5a3a22"/><path d="M0-96-26-46H-12L-34-8H34L12-46H26Z" fill="' + c1 + '"/><path d="M0-96 26-46H12L34-8H8Z" fill="' + c2 + '" opacity=".55"/></g>'; }
    function oak(x, y, s, c1, c2) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s + ')"><path d="M-6 20-4-30H4L6 20Z" fill="#6b4423"/><circle cx="0" cy="-52" r="34" fill="' + c1 + '"/><circle cx="-26" cy="-34" r="22" fill="' + c1 + '"/><circle cx="26" cy="-34" r="22" fill="' + c1 + '"/><circle cx="12" cy="-62" r="18" fill="' + c2 + '" opacity=".6"/></g>'; }
    function mount(pts, c, snow) { var d = 'M' + pts.map(function (p) { return p[0] + ' ' + p[1]; }).join('L') + 'V400H' + pts[0][0] + 'Z'; return '<path d="' + d + '" fill="' + c + '"/>' + (snow || ''); }
    o += '<defs><linearGradient id="' + g + 's" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + SKY[0] + '"/><stop offset="1" stop-color="' + SKY[1] + '"/></linearGradient><linearGradient id="' + g + 'g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + GR[0] + '"/><stop offset="1" stop-color="' + GR[1] + '"/></linearGradient><radialGradient id="' + g + 'v" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".28"/></radialGradient></defs><rect width="1000" height="400" fill="url(#' + g + 's)"/>';
    if (k === 'meadow') {
      o += '<circle cx="820" cy="84" r="70" fill="#fff6bf" opacity=".35"/><circle cx="820" cy="84" r="44" fill="#fff6bf"/><g stroke="#fff6bf" stroke-width="3" opacity=".5">'; for (i = 0; i < 12; i++) o += '<path d="M820 84l' + Math.round(Math.cos(i / 6 * Math.PI) * 90) + ' ' + Math.round(Math.sin(i / 6 * Math.PI) * 90) + '"/>'; o += '</g>';
      o += cloud(180, 80, 1.1, '#fff', .95) + cloud(560, 56, .8, '#fff', .85, 'dl-cl dl-cl2') + cloud(900, 150, .6, '#fff', .7);
      o += mount([[0, 250], [120, 170], [220, 230], [360, 150], [500, 240], [660, 180], [800, 245], [1000, 190]], '#a9c8dd', '<path d="M360 150l-26 34 16-6 10 12 10-12 18 8z" fill="#fff" opacity=".9"/>');
      o += '<path d="M0 262Q160 190 330 250T640 225T1000 255V400H0Z" fill="#8bd078"/>';
      for (i = 0; i < 9; i++) o += oak(30 + i * 118 + (i % 2) * 20, 262 + (i % 3) * 6, .5 + (i % 3) * .08, '#4f9a45', '#7cc46a');
      o += '<path d="M0 290Q200 240 420 288T1000 276V400H0Z" fill="#5fae4f"/>';
      o += '<g transform="translate(850 250)"><rect x="-26" y="-20" width="52" height="34" fill="#d9b88a"/><path d="M-34-20 0-52 34-20Z" fill="#b5523a"/><rect x="-6" y="-4" width="12" height="18" fill="#6b4423"/><rect x="10" y="-14" width="10" height="10" fill="#9fd3ec"/></g>';
      o += '<path d="M0 316Q300 304 500 322T1000 312" stroke="#c8ad7c" stroke-width="10" fill="none" opacity=".55"/>';
      for (i = 0; i < 26; i++) { var fx = (i * 197) % 980 + 10, fy = 318 + (i * 41) % 70; o += '<g transform="translate(' + fx + ' ' + fy + ')"><path d="M0 0v-8" stroke="#3f7d37" stroke-width="2"/><circle cy="-10" r="3.2" fill="' + ['#ffd23f', '#ff7aa8', '#fff', '#ff9a4d'][i % 4] + '"/></g>'; }
      o += '<g fill="#fff"><path class="dl-bd" d="M300 110q8-8 16 0q8-8 16 0" stroke="#fff" stroke-width="2.4" fill="none"/><path class="dl-bd dl-bd2" d="M380 90q6-6 12 0q6-6 12 0" stroke="#fff" stroke-width="2" fill="none"/></g>';
    }
    if (k === 'desert') {
      o += '<circle cx="180" cy="96" r="80" fill="#fff3c9" opacity=".35"/><circle cx="180" cy="96" r="50" fill="#fff3c9"/>';
      o += cloud(560, 70, .9, '#fff2dc', .6) + cloud(860, 120, .6, '#fff2dc', .5, 'dl-cl dl-cl2');
      o += mount([[0, 250], [150, 190], [260, 250], [430, 170], [560, 250], [760, 200], [900, 250], [1000, 215]], '#d99c6a', '<path d="M430 170l60 80H380Z" fill="#c4834f" opacity=".5"/>');
      o += '<path d="M0 270Q180 210 360 262T720 242T1000 270V400H0Z" fill="#edc57e"/><path d="M0 285Q240 250 520 290T1000 280V400H0Z" fill="#dfae5f"/>';
      o += '<g fill="#5f8f4a" stroke="#4a7a38"><g transform="translate(790 280)"><rect x="-8" y="-86" width="16" height="86" rx="8"/><path d="M-8-40H-26Q-34-40-34-52V-62" stroke-width="12" stroke-linecap="round" fill="none" stroke="#5f8f4a"/><path d="M8-30H24Q32-30 32-42V-54" stroke-width="12" stroke-linecap="round" fill="none" stroke="#5f8f4a"/></g><g transform="translate(120 300) scale(.7)"><rect x="-8" y="-86" width="16" height="86" rx="8"/><path d="M8-34H24Q32-34 32-46V-58" stroke-width="12" stroke-linecap="round" fill="none" stroke="#5f8f4a"/></g></g>';
      o += '<g transform="translate(560 236)"><path d="M-70 14 0-60 70 14Z" fill="#d9b178"/><path d="M0-60 70 14H20Z" fill="#c29559"/><path d="M-70 14H70" stroke="#a97a3d" stroke-width="2"/></g><g transform="translate(300 268)"><path d="M-44 10 0-34 44 10Z" fill="#d9b178"/><path d="M0-34 44 10H14Z" fill="#c29559"/></g>';
      o += '<path d="M0 330Q120 312 240 332T480 330T760 334T1000 322" stroke="#c8943f" stroke-width="3" fill="none" opacity=".6"/>';
      o += '<g fill="#7a6a4a"><ellipse cx="200" cy="350" rx="14" ry="7"/><ellipse cx="880" cy="342" rx="10" ry="5"/></g><g transform="translate(920 320)" fill="none" stroke="#8a6a3a" stroke-width="3" stroke-linecap="round"><path d="M0 0Q-10-20-20-14M0 0Q6-24 16-20M0 0Q0-26 -4-30"/></g>';
      o += '<g class="dl-bd" fill="#6a5a44"><path d="M420 90q10-8 20 0q10-8 20 0" stroke="#6a5a44" stroke-width="2.4" fill="none"/></g>';
    }
    if (k === 'night') {
      o += '<g fill="#fff">'; for (i = 0; i < 70; i++) o += '<circle class="' + (i % 5 === 0 ? 'dl-tw' : '') + '" cx="' + ((i * 137) % 1000) + '" cy="' + ((i * 53) % 220 + 6) + '" r="' + (i % 4 ? 1 : 1.8) + '" opacity="' + (.45 + (i % 5) * .12) + '"/>'; o += '</g>';
      o += '<circle cx="800" cy="84" r="70" fill="#f4f1d8" opacity=".12"/><circle cx="800" cy="84" r="38" fill="#f4f1d8"/><g fill="#dcd8b8" opacity=".6"><circle cx="790" cy="76" r="7"/><circle cx="812" cy="96" r="5"/><circle cx="800" cy="66" r="3"/></g>';
      o += '<path d="M120 60Q300 20 480 70" stroke="#6ea0ff" stroke-width="30" fill="none" opacity=".08"/><path d="M200 90Q420 60 640 100" stroke="#b69cff" stroke-width="22" fill="none" opacity=".07"/>';
      o += mount([[0, 260], [140, 190], [300, 250], [460, 180], [620, 250], [780, 200], [1000, 250]], '#1a2a4d');
      for (i = 0; i < 16; i++) o += pine(20 + i * 64 + (i % 3) * 12, 276 + (i % 2) * 6, .55 + (i % 3) * .1, '#17402f', '#2c6a50');
      o += '<path d="M0 292Q300 255 600 292T1000 280V400H0Z" fill="#245242"/>';
      for (i = 0; i < 6; i++) o += pine(40 + i * 190 + (i % 2) * 40, 330, 1.05 + (i % 2) * .15, '#112e22', '#1d4a38');
      o += '<g transform="translate(500 312)"><path d="M-22 6-6-12 0-4 8-14 22 6Z" fill="#4a2a1a"/><path d="M0 4C-12-6-4-22 0-34 8-20 14-8 0 4Z" fill="#ff8a3d"/><path d="M0 4C-5-2-2-12 0-18 4-10 6-4 0 4Z" fill="#ffd23f"/><circle cx="0" cy="-10" r="46" fill="#ff8a3d" opacity=".12"/></g>';
      o += '<g fill="#ffe27a">'; for (i = 0; i < 9; i++) o += '<circle class="dl-ff" cx="' + (60 + i * 110) + '" cy="' + (300 + (i * 29) % 70) + '" r="2.2" style="animation-delay:' + (i * .4) + 's"/>'; o += '</g>';
      o += '<g fill="#c9b8ff"><circle cx="150" cy="340" r="9"/><rect x="146" y="340" width="8" height="14"/></g><g fill="#e87a8a"><circle cx="880" cy="346" r="8"/><rect x="876" y="346" width="8" height="12"/></g>';
    }
    if (k === 'snow') {
      o += '<circle cx="860" cy="80" r="36" fill="#fff" opacity=".55"/>';
      o += cloud(220, 70, 1, '#fff', .8) + cloud(640, 50, .8, '#fff', .7, 'dl-cl dl-cl2');
      o += mount([[0, 240], [140, 100], [270, 220], [390, 130], [520, 240], [700, 90], [870, 230], [1000, 150]], '#b6cfe3', '<path d="M140 100 108 148 138 138 160 156 174 138 196 148Z" fill="#fff"/><path d="M700 90 662 146 692 134 716 154 734 134 760 146Z" fill="#fff"/><path d="M390 130 366 166 388 158 404 170 418 158Z" fill="#fff"/>');
      o += '<path d="M0 270Q250 226 520 270T1000 262V400H0Z" fill="#e6eff6"/>';
      for (i = 0; i < 10; i++) o += pine(50 + i * 100 + (i % 2) * 24, 290 + (i % 3) * 6, .6 + (i % 3) * .1, '#2f6a58', '#4f9a82').replace('</g>', '<path d="M-26-46-12-52 0-46 12-52 26-46 20-40H-20Z" fill="#fff" opacity=".9"/></g>');
      o += '<path d="M0 300Q300 280 500 304T1000 292V400H0Z" fill="#f4f9fc"/>';
      o += '<g transform="translate(150 322)"><circle r="20" fill="#fff" stroke="#cddae6" stroke-width="2"/><circle cy="-30" r="14" fill="#fff" stroke="#cddae6" stroke-width="2"/><circle cx="-5" cy="-33" r="1.6" fill="#222"/><circle cx="5" cy="-33" r="1.6" fill="#222"/><path d="M0-30l10 3-10 1z" fill="#ff8a3d"/><path d="M-16-44h32v-4h-24l-4-14h-8z" fill="#c23a30" opacity="0"/><rect x="-12" y="-46" width="24" height="3" fill="#c23a30"/><rect x="-8" y="-58" width="16" height="12" fill="#3a3a44"/></g>';
      o += '<g fill="#8ac7e8" opacity=".85"><path d="M820 330l8-22 8 22zM845 334l6-16 6 16zM800 336l5-12 5 12z"/></g>';
      o += '<g fill="#fff">'; for (i = 0; i < 50; i++) o += '<circle class="dl-sn" cx="' + ((i * 83) % 1000) + '" cy="' + ((i * 47) % 380) + '" r="' + (i % 3 ? 2 : 3) + '" opacity=".85" style="animation-delay:' + ((i % 8) * .5) + 's"/>'; o += '</g>';
    }
    if (k === 'volcano') {
      o += '<g fill="#ff6a2a" opacity=".16"><ellipse cx="500" cy="60" rx="300" ry="60"/></g>';
      o += '<g fill="#2b1a1a" opacity=".8"><ellipse cx="420" cy="50" rx="90" ry="26"/><ellipse cx="540" cy="36" rx="110" ry="30"/><ellipse cx="680" cy="64" rx="80" ry="22"/></g>';
      o += mount([[0, 250], [120, 190], [240, 250], [760, 240], [880, 180], [1000, 245]], '#2b1c1e');
      o += '<path d="M280 300 450 96H550L730 300Z" fill="#26171a"/><path d="M450 96Q500 126 550 96 520 66 500 34 480 66 450 96Z" fill="#ff8a3d"/><path d="M470 96 450 160 480 220 460 300M530 96 556 170 520 240 560 300" stroke="#ff6a2a" stroke-width="5" fill="none" stroke-linecap="round" opacity=".85"/><path d="M470 96 450 160 480 220 460 300M530 96 556 170 520 240 560 300" stroke="#ffd23f" stroke-width="1.6" fill="none" opacity=".8"/>';
      o += '<g fill="#ff9a4d">'; for (i = 0; i < 12; i++) o += '<circle class="dl-em" cx="' + (440 + (i * 23) % 130) + '" cy="' + (30 + (i * 31) % 60) + '" r="' + (2 + i % 3) + '" style="animation-delay:' + (i * .25) + 's"/>'; o += '</g>';
      o += '<path d="M0 290Q300 262 600 292T1000 272V400H0Z" fill="#3b2a28"/>';
      o += '<path d="M40 336Q200 314 340 342T620 336T960 344" stroke="#ff7a2f" stroke-width="7" fill="none" opacity=".9"/><path d="M40 336Q200 314 340 342T620 336T960 344" stroke="#ffd23f" stroke-width="2.4" fill="none"/>';
      o += '<g fill="#1c1213"><path d="M110 330l16-34 14 34zM850 332l18-40 16 40zM640 326l10-22 10 22z"/></g>';
      o += '<g transform="translate(300 330)" fill="#e8dcc0"><circle r="9"/><rect x="-6" y="6" width="12" height="4"/><circle cx="-3" cy="-1" r="2" fill="#222"/><circle cx="3" cy="-1" r="2" fill="#222"/></g>';
    }

    if (k === 'ruins') {
      o += '<circle cx="230" cy="190" r="120" fill="#ffd9a0" opacity=".35"/><circle cx="230" cy="190" r="64" fill="#fff0c8"/>';
      o += cloud(560, 70, 1, '#ffe2c0', .6) + cloud(880, 130, .7, '#ffd0a0', .5, 'dl-cl dl-cl2');
      o += mount([[0, 270], [200, 210], [380, 262], [620, 200], [860, 258], [1000, 226]], '#c98f6a');
      o += '<path d="M0 282Q250 244 520 284T1000 270V400H0Z" fill="#9db374"/>';
      for (i = 0; i < 5; i++) { var cx2 = 90 + i * 215 + (i % 2) * 20, ch = 70 + (i * 37) % 60; o += '<g transform="translate(' + cx2 + ' 316)"><rect x="-14" y="' + -ch + '" width="28" height="' + ch + '" fill="#e6d5b4" stroke="#b39a6c" stroke-width="2"/><rect x="-20" y="' + (-ch - 8) + '" width="40" height="10" fill="#d8c59f" stroke="#b39a6c" stroke-width="2"/><path d="M-6 ' + -ch + 'v' + ch + 'M6 ' + (-ch + 6) + 'v' + (ch - 6) + '" stroke="#b39a6c" stroke-width="1.4"/>' + (i % 2 ? '<path d="M-14 ' + (-ch * .4) + 'l12 -8 8 6 10 -4" stroke="#5f7a48" stroke-width="3" fill="none"/>' : '') + '</g>'; }
      o += '<g transform="translate(500 316)"><path d="M-70 0V-110Q0 -190 70 -110V0H44V-100Q0 -150 -44 -100V0Z" fill="#e0cca4" stroke="#b39a6c" stroke-width="2.4"/><path d="M-70 -110Q0 -190 70 -110" fill="none" stroke="#c4aa7c" stroke-width="3"/><path d="M-66 -60q10 -10 14 0q10 -8 14 4" stroke="#5f7a48" stroke-width="3" fill="none"/></g>';
      o += '<g fill="#b8a27a" stroke="#8e7a52" stroke-width="1.6"><path d="M120 332l26 -10 18 10 -10 12z"/><path d="M820 340l30 -8 14 12 -26 6z"/><path d="M640 334l18 -6 12 8 -16 8z"/></g>';
      o += '<g class="dl-bd" stroke="#5a3a2a" stroke-width="2.4" fill="none"><path d="M300 100q8 -8 16 0q8 -8 16 0"/><path d="M360 80q6 -6 12 0q6 -6 12 0"/></g>';
    }
    if (k === 'sky') {
      o += '<circle cx="800" cy="90" r="90" fill="#fff8d0" opacity=".4"/><circle cx="800" cy="90" r="46" fill="#fffbe0"/><g stroke="#fffbe0" stroke-width="3" opacity=".4">'; for (i = 0; i < 14; i++) o += '<path d="M800 90L' + (800 + Math.cos(i * .45) * 420) + ' ' + (90 + Math.sin(i * .45) * 420) + '"/>'; o += '</g>';
      o += cloud(140, 90, 1.2, '#fff', .9) + cloud(480, 60, .9, '#fff', .85, 'dl-cl dl-cl2') + cloud(700, 160, 1, '#fff', .8);
      o += '<g transform="translate(250 190)"><path d="M-80 0Q0 40 80 0Q60 -8 0 -8T-80 0Z" fill="#9cc47a"/><path d="M-70 4Q0 70 70 4Q40 30 0 34T-70 4Z" fill="#a98c6a"/><rect x="-14" y="-50" width="28" height="42" fill="#f4eee0" stroke="#bfb49a" stroke-width="2"/><path d="M-20 -50L0 -80 20 -50Z" fill="#6aa6e8"/><rect x="-4" y="-30" width="8" height="22" fill="#6a8fd0"/></g>';
      o += '<g transform="translate(760 220) scale(.8)"><path d="M-80 0Q0 40 80 0Q60 -8 0 -8T-80 0Z" fill="#9cc47a"/><path d="M-70 4Q0 70 70 4Q40 30 0 34T-70 4Z" fill="#a98c6a"/><rect x="-30" y="-44" width="14" height="38" fill="#f4eee0" stroke="#bfb49a" stroke-width="2"/><rect x="10" y="-60" width="18" height="54" fill="#f4eee0" stroke="#bfb49a" stroke-width="2"/><path d="M6 -60L19 -86 32 -60Z" fill="#e87a6a"/></g>';
      o += '<path d="M0 290Q200 262 420 292T800 272T1000 288V400H0Z" fill="#fff"/><path d="M0 316Q300 292 600 318T1000 308V400H0Z" fill="#e6f0fb"/>';
      o += '<g class="dl-bd" stroke="#fff" stroke-width="2.4" fill="none"><path d="M520 130q8 -8 16 0q8 -8 16 0"/><path d="M590 110q6 -6 12 0q6 -6 12 0"/></g>';
      for (i = 0; i < 7; i++) o += cloud(40 + i * 150, 336 + (i % 2) * 22, .7 + (i % 3) * .1, '#fff', .9);
    }
    if (k === 'dojo') {
      o += '<rect width="1000" height="300" fill="#4a3426"/>';
      for (i = 0; i < 9; i++) o += '<rect x="' + (i * 112 + 4) + '" y="40" width="104" height="236" fill="#f6efe0" stroke="#6a4a30" stroke-width="5"/><path d="M' + (i * 112 + 56) + ' 40V276M' + (i * 112 + 4) + ' 118H' + (i * 112 + 108) + 'M' + (i * 112 + 4) + ' 196H' + (i * 112 + 108) + '" stroke="#6a4a30" stroke-width="2.4"/>';
      o += '<rect y="24" width="1000" height="22" fill="#2a1a12"/><rect y="270" width="1000" height="16" fill="#2a1a12"/>';
      o += '<g transform="translate(500 60)"><path d="M-60 0H60V130L0 150 -60 130Z" fill="#b4281f" stroke="#5a0f0a" stroke-width="3"/><path d="M-26 34h52M-26 62h52M-26 90h52M0 22V110" stroke="#f4d98a" stroke-width="5" stroke-linecap="round"/></g>';
      o += '<g transform="translate(150 70)"><path d="M-26 0V90" stroke="#2a1a12" stroke-width="3"/><ellipse cy="110" rx="30" ry="40" fill="#ee6a3a" stroke="#6a1a0a" stroke-width="3"/><ellipse cy="110" rx="14" ry="38" fill="#ffd23f" opacity=".5"/></g><g transform="translate(850 70)"><path d="M0 0V70" stroke="#2a1a12" stroke-width="3"/><ellipse cy="110" rx="30" ry="40" fill="#ee6a3a" stroke="#6a1a0a" stroke-width="3"/><ellipse cy="110" rx="14" ry="38" fill="#ffd23f" opacity=".5"/></g>';
      o += '<g fill="#8a6446" stroke="#3a2418" stroke-width="2"><rect x="300" y="262" width="60" height="14"/><rect x="640" y="262" width="60" height="14"/></g><g transform="translate(330 250)"><path d="M0 0l8 -10 8 10z" fill="#e8dcc0" stroke="#7a6a4a" stroke-width="1.4"/></g>';
      o += '<g fill="#fff6c0" opacity=".5">'; for (i = 0; i < 12; i++) o += '<circle class="dl-ff" cx="' + (60 + i * 80) + '" cy="' + (150 + (i * 37) % 100) + '" r="2" style="animation-delay:' + (i * .3) + 's"/>'; o += '</g>';
    }
    if (k === 'colosseum') {
      o += cloud(200, 70, 1, '#fff', .8) + cloud(720, 54, .8, '#fff', .7, 'dl-cl dl-cl2');
      o += '<path d="M0 300V150Q0 120 30 120H970Q1000 120 1000 150V300Z" fill="#dcc79a" stroke="#a98f5e" stroke-width="3"/>';
      for (var r2 = 0; r2 < 3; r2++) for (i = 0; i < 14; i++) o += '<path d="M' + (i * 71 + 10) + ' ' + (r2 * 62 + 160) + 'v36q0 -34 26 -34t26 34v-36" fill="#8d7142" opacity=".75"/><path d="M' + (i * 71 + 10) + ' ' + (r2 * 62 + 196) + 'h52" stroke="#a98f5e" stroke-width="2"/>';
      o += '<g>'; for (i = 0; i < 60; i++) o += '<circle cx="' + (14 + (i * 67) % 980) + '" cy="' + (134 + (i * 23) % 22) + '" r="5" fill="' + ['#d94a3a', '#3a6fd9', '#f2c94c', '#fff', '#5aa84a'][i % 5] + '" opacity=".85"/>'; o += '</g>';
      o += '<g><path d="M120 120V70" stroke="#5a3a1a" stroke-width="3"/><path d="M120 72h44l-10 14 10 14h-44Z" fill="#b4281f"/></g><g><path d="M880 120V70" stroke="#5a3a1a" stroke-width="3"/><path d="M880 72h-44l10 14 -10 14h44Z" fill="#2a5fd0"/></g><g><path d="M500 120V60" stroke="#5a3a1a" stroke-width="3"/><path d="M500 62h44l-10 14 10 14h-44Z" fill="#f2c94c"/></g>';
      o += '<path d="M0 300Q300 286 520 302T1000 292V400H0Z" fill="#e8d09a"/>';
      o += '<g fill="none" stroke="#c4a566" stroke-width="2.4" opacity=".7"><ellipse cx="500" cy="350" rx="300" ry="26"/><ellipse cx="500" cy="350" rx="140" ry="12"/></g>';
      o += '<g fill="#a98f5e"><path d="M130 336l12 -14 12 14zM840 342l10 -12 10 12z"/></g>';
    }
    if (k === 'citadel') {
      o += '<g fill="#fff">'; for (i = 0; i < 60; i++) o += '<circle class="' + (i % 5 === 0 ? 'dl-tw' : '') + '" cx="' + ((i * 149) % 1000) + '" cy="' + ((i * 41) % 200 + 4) + '" r="' + (i % 4 ? .9 : 1.7) + '" opacity=".85"/>'; o += '</g>';
      o += '<circle cx="500" cy="190" r="170" fill="#ffd1f0" opacity=".22"/><circle cx="500" cy="190" r="110" fill="#fff" opacity=".3"/>';
      o += cloud(160, 260, 1.5, '#fff', .55) + cloud(840, 240, 1.7, '#fff', .5);
      o += '<g fill="#efe6ff" stroke="#b9a8e6" stroke-width="2"><path d="M420 300V150L440 120 460 150V300ZM540 300V150L560 120 580 150V300Z"/><path d="M455 300V90L500 40 545 90V300Z" fill="#fff"/><path d="M300 300V190L316 168 332 190V300ZM668 300V190L684 168 700 190V300Z"/></g>';
      o += '<g fill="#ffd35a"><circle cx="500" cy="40" r="6"/><circle cx="440" cy="120" r="4"/><circle cx="560" cy="120" r="4"/></g><path d="M500 300V110M470 300V160M530 300V160" stroke="#b9a8e6" stroke-width="2" opacity=".6"/>';
      o += '<g fill="none" stroke="#fff" stroke-width="3" opacity=".6"><ellipse cx="500" cy="330" rx="340" ry="26"/><ellipse cx="500" cy="330" rx="190" ry="14"/></g>';
    }
    if (k === 'throne') {
      o += '<circle cx="500" cy="210" r="210" fill="#ffd35a" opacity=".16"/><circle cx="500" cy="210" r="130" fill="#fff3b0" opacity=".26"/>';
      o += '<g stroke="#ffe08a" stroke-width="3" opacity=".35">'; for (i = 0; i < 18; i++) o += '<path d="M500 210L' + (500 + Math.cos(i * .349) * 700).toFixed(0) + ' ' + (210 + Math.sin(i * .349) * 700).toFixed(0) + '"/>'; o += '</g>';
      o += '<g fill="#5a3a12" stroke="#ffcf6a" stroke-width="3"><path d="M0 300V120H70V300ZM930 300V120H1000V300Z"/><path d="M150 300V160H210V300ZM790 300V160H850V300Z"/></g>';
      o += '<g fill="#3a2410" stroke="#ffcf6a" stroke-width="3"><path d="M410 300V190H590V300Z"/><path d="M440 190V120Q500 70 560 120V190Z"/><path d="M468 120 500 60 532 120Z" fill="#ffcf6a"/></g><circle cx="500" cy="176" r="9" fill="#ff5a4a"/>';
      o += '<g fill="#ffcf6a" opacity=".9">'; for (i = 0; i < 24; i++) o += '<circle class="dl-tw" cx="' + ((i * 113) % 1000) + '" cy="' + ((i * 59) % 280 + 6) + '" r="1.6"/>'; o += '</g>';
      o += '<path d="M380 300H620L660 330H340Z" fill="#7a4a18" stroke="#ffcf6a" stroke-width="2"/>';
    }
    if (k === 'neon') {
      o += '<g fill="#fff">'; for (i = 0; i < 40; i++) o += '<circle class="' + (i % 4 === 0 ? 'dl-tw' : '') + '" cx="' + ((i * 151) % 1000) + '" cy="' + ((i * 47) % 150 + 6) + '" r="1.2" opacity=".8"/>'; o += '</g>';
      o += '<circle cx="500" cy="210" r="150" fill="#ff3db8" opacity=".18"/><circle cx="500" cy="210" r="96" fill="#ff7ad0" opacity=".3"/>';
      var cols = ['#00e5ff', '#ff3db8', '#b36bff', '#ffe03a'];
      for (i = 0; i < 17; i++) { var bw = 40 + (i * 13) % 34, bh = 70 + (i * 61) % 130, bx = i * 62 - 6; o += '<rect x="' + bx + '" y="' + (300 - bh) + '" width="' + bw + '" height="' + bh + '" fill="#160a3a" stroke="' + cols[i % 4] + '" stroke-width="2"/>'; for (j = 0; j < 4; j++) o += '<rect class="' + ((i + j) % 3 === 0 ? 'dl-tw' : '') + '" x="' + (bx + 6 + (j % 2) * 16) + '" y="' + (300 - bh + 10 + Math.floor(j / 2) * 22) + '" width="8" height="10" fill="' + cols[(i + j) % 4] + '" opacity=".85"/>'; }
      o += '<path d="M0 300H1000" stroke="#00e5ff" stroke-width="3"/><path d="M0 300H1000" stroke="#00e5ff" stroke-width="9" opacity=".3"/>';
      o += '<g stroke="#ff3db8" stroke-width="1.6" opacity=".7">'; for (i = 0; i < 12; i++) o += '<path d="M500 300L' + (i * 100 - 100) + ' 400"/>'; for (j = 1; j < 6; j++) o += '<path d="M0 ' + (300 + j * j * 3.2) + 'H1000"/>'; o += '</g>';
      o += '<g transform="translate(150 330)"><rect x="-26" y="-18" width="52" height="26" rx="5" fill="#160a3a" stroke="#00e5ff" stroke-width="2"/><circle cx="-10" cy="-5" r="3" fill="#00e5ff"/><circle cx="10" cy="-5" r="3" fill="#ff3db8"/></g>';
    }
    if (k === 'cosmos') {
      o += '<g fill="#fff">'; for (i = 0; i < 110; i++) o += '<circle class="' + (i % 6 === 0 ? 'dl-tw' : '') + '" cx="' + ((i * 137) % 1000) + '" cy="' + ((i * 53) % 330 + 4) + '" r="' + (i % 5 ? .9 : 1.8) + '" opacity=".9"/>'; o += '</g>';
      o += '<ellipse cx="300" cy="120" rx="260" ry="70" fill="#7a3ad0" opacity=".16" transform="rotate(-18 300 120)"/><ellipse cx="760" cy="200" rx="240" ry="60" fill="#2aa0e0" opacity=".14" transform="rotate(14 760 200)"/>';
      o += '<g transform="translate(790 120)"><circle r="62" fill="#e8913a"/><path d="M-62 -10Q0 10 62 -10M-58 20Q0 40 58 20" stroke="#b5601f" stroke-width="8" fill="none" opacity=".6"/><ellipse rx="104" ry="16" fill="none" stroke="#f4d18a" stroke-width="6" opacity=".8" transform="rotate(-18)"/></g>';
      o += '<g transform="translate(200 90)"><circle r="30" fill="#4a8fe0"/><path d="M-20 -8q12 -12 24 -2q4 14 -8 16q-12 4 -16 -14Z" fill="#5aa84a"/><circle cx="46" cy="-24" r="7" fill="#cfd6e0"/></g>';
      o += '<g fill="#4a4278" stroke="#6a62a0" stroke-width="2"><path d="M420 214l40 -16 30 12 -6 28 -44 8z"/><path d="M640 260l26 -10 22 10 -4 18 -32 4z"/><path d="M60 250l22 -8 16 8 -4 14 -28 4z"/></g>';
      o += '<path d="M0 300Q260 280 520 300T1000 292V400H0Z" fill="#3a2e70"/><g fill="#6a5ad0" opacity=".5"><circle cx="160" cy="340" r="10"/><circle cx="420" cy="360" r="6"/><circle cx="760" cy="346" r="12"/></g>';
      o += '<g stroke="#8a7af0" stroke-width="2" fill="none" opacity=".5"><ellipse cx="500" cy="352" rx="280" ry="22"/><ellipse cx="500" cy="352" rx="120" ry="9"/></g>';
    }
    o += ar(k);
    o += '<rect y="300" width="1000" height="100" fill="url(#' + g + 'g)"/>';
    if (k === 'meadow') o += '<g stroke="#3f7d37" stroke-width="2" fill="none">'; else o += '<g stroke="' + GR[1] + '" stroke-width="2" fill="none" opacity=".6">';
    for (j = 0; j < 40; j++) { var gx = (j * 151) % 1000, gy = 352 + (j * 29) % 44; o += '<path d="M' + gx + ' ' + gy + 'l-3-8M' + gx + ' ' + gy + 'l1-9M' + gx + ' ' + gy + 'l4-7"/>'; }
    o += '</g><rect y="352" width="1000" height="48" fill="#000" opacity=".08"/><rect width="1000" height="400" fill="url(#' + g + 'v)"/>';
    return '<svg viewBox="0 0 1000 400" preserveAspectRatio="xMidYMid slice" class="dl-bg" aria-hidden="true">' + o + '</svg>';
  }



  /* tap / hover a compact player card in the arena to see the full profile card */
  function expandCard(el) {
    var old = document.getElementById('dlx'); if (old) { old.remove(); if (old.dataset.side === el.dataset.side) return; }
    var p = st && (el.dataset.side === 'host' ? st.host : st.guest); if (!p) return;
    var box = document.createElement('div'); box.id = 'dlx'; box.className = 'dl-xp'; box.dataset.side = el.dataset.side;
    var put = function (d) { box.innerHTML = '<button type="button" class="dl-xc" aria-label="Close">×</button>' + S.cardSVG(d, '').replace('<svg ', '<svg class="dl-cardsvg" '); };
    put({ username: p.username, display_name: p.display_name, cls: p.cls, level: p.level, tier: p.tier, title_key: p.title_key, card_pattern: p.card_pattern });
    var host = document.getElementById('dstage') || document.body; host.appendChild(box);
    var done = function (d) { if (document.getElementById('dlx') === box) put(d); };
    if (cardCache[p.username]) done(cardCache[p.username]); else S.rpc('social_card', { p_username: p.username }).then(function (d) { if (d) { cardCache[p.username] = d; done(d); } }, function () {});
  }
  document.addEventListener('click', function (e) {
    var x = e.target.closest && e.target.closest('.dl-xp'); if (x) { if (e.target.closest('.dl-xc') || true) x.remove(); return; }
    var c = e.target.closest && e.target.closest('.dl-arena .dl-pc[data-side]:not(.dl-wait)'); if (c) expandCard(c); else { var o = document.getElementById('dlx'); if (o) o.remove(); }
  });

  /* ---------- small pieces ---------- */
  function msg(t) { notice = t || ''; var el = document.getElementById('dlmsg'); if (el) el.textContent = notice; }
  function fail(e) { msg(S.friendly(e)); }
  function pcard(p, side, hp, max, name) {
    if (!p) return '<div class="dl-pc dl-wait" data-side="' + side + '"><div class="dl-wh">Waiting for your opponent…</div></div>';
    var t = I.tierInfo(p.cls, p.tier || 0), k = I.key(p.cls), col = I.CLASSES[k].c || t.color, ttl = p.title_key && S.ACH[p.title_key] ? S.ACH[p.title_key][0] : '';
    var pct = max ? Math.max(0, Math.round(hp / max * 100)) : 100;
    return '<div class="dl-pc" data-side="' + side + '" style="--pc:' + col + '"><svg class="dl-pat" viewBox="0 0 400 120" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' + I.pattern(p.card_pattern || 'plain', 400, 120, 'd' + side) + '</svg>' +
      '<div class="dl-pi"><span class="dl-tb">' + I.tier(p.cls, p.tier || 0, 46) + '</span><div class="dl-pn"><b>' + E(p.display_name || p.username) + '</b><span>@' + E(p.username) + '</span><span>Lv ' + (p.level || 1) + ' · ' + E(t.name) + (ttl ? ' · <i>' + E(ttl) + '</i>' : '') + '</span></div></div>' +
      (hp == null ? '' : '<div class="dl-hp" data-hp="' + side + '"><i style="width:' + pct + '%"></i><em>' + hp + ' / ' + max + '</em></div>') + '</div>';
  }
  function fmt(ms) { var s = Math.max(0, Math.ceil(ms / 1000)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }

  /* ---------- lobby ---------- */
  function lobby() {
    var s = st.settings, host = st.side === 'host', link = location.origin + '/duel/' + st.code;
    var land = LAND.map(function (l) { var lk = host ? landLock(l[0]) : ''; return '<button type="button" class="dl-land' + (s.landscape === l[0] ? ' on' : '') + (lk ? ' locked' : '') + '" data-land="' + l[0] + '"' + (host && !lk ? '' : ' disabled') + '><span>' + scene(l[0]) + (lk ? '<i class="dl-lk">🔒 ' + lk + '</i>' : '') + '</span><b>' + l[1] + '</b></button>'; }).join('');
    function sel(key, vals, lab) { return '<label class="dl-fld">' + lab + '<select data-set="' + key + '"' + (host ? '' : ' disabled') + '>' + vals.map(function (v) { return '<option value="' + v[0] + '"' + (+s[key] === v[0] ? ' selected' : '') + '>' + v[1] + '</option>'; }).join('') + '</select></label>'; }
    root.innerHTML = '<div class="page-head"><p class="eyebrow">Duel lobby</p><h1>' + (host ? 'Invite your opponent.' : 'Waiting for the host.') + '</h1><p class="lede">' + st.total + ' questions. Answer first and correctly to strike (or heal). Lowest HP loses.</p></div>' +
      '<div class="dl-row">' + pcard(st.host, 'host') + '<div class="dl-vs">VS</div>' + pcard(st.guest, 'guest') + '</div>' +
      '<div class="card dl-box"><h3>Invite link</h3><div class="dl-link"><input readonly id="dlink" value="' + E(link) + '"><button class="btn" id="dcopy">Copy</button><button class="btn" id="dshare">Share</button></div><div class="muted small">Code <b>' + E(st.code) + '</b>. Your friend needs to be signed in. You can also send it to a friend in chat below.</div><div id="dfr" class="dl-fr"></div></div>' + (host && !st.guest ? '<div class="card dl-box" id="dqm"></div>' : '') +
      '<div class="card dl-box"><h3>Arena' + (host ? '' : ' <span class="muted small">(set by the host)</span>') + '</h3><div class="dl-lands">' + land + '</div><div class="dl-sets">' +
      sel('q_time', [[10, '10 s'], [15, '15 s'], [20, '20 s'], [30, '30 s'], [45, '45 s'], [60, '60 s']], 'Time per question') +
      sel('total_time', [[120, '2 min'], [180, '3 min'], [300, '5 min'], [600, '10 min'], [900, '15 min']], 'Total timer') +
      sel('hp', [[60, '60 HP (quick)'], [100, '100 HP'], [150, '150 HP (long)']], 'Health') + '</div><label class="small" style="display:flex;gap:8px;align-items:center;margin-top:12px"><input type="checkbox" id="dcutx"' + (w.HubCut && w.HubCut.on() ? ' checked' : '') + '> 🎬 Play critical-hit cutscenes <span class="muted">(this device only)</span></label></div>' +
      '<div class="dl-actions">' + (host ? '<button class="btn primary" id="dstart"' + (st.guest ? '' : ' disabled') + '>' + (st.guest ? 'Start duel ⚔️' : 'Waiting for opponent…') + '</button>' : '<span class="muted">The host starts the duel when ready.</span>') + '<button class="btn" id="dleave">Leave</button></div><div id="dlmsg" class="so-msg err">' + E(notice) + '</div>';
    var $ = function (x) { return document.getElementById(x); };
    $('dcopy').onclick = function () { var i = $('dlink'); i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).catch(function () { document.execCommand('copy'); }); $('dcopy').textContent = 'Copied ✓'; };
    $('dshare').onclick = function () { if (navigator.share) navigator.share({ title: 'Duel me on Study Dashboards', url: link }).catch(function () {}); else $('dcopy').click(); };
    $('dcutx').onchange = function () { try { localStorage.setItem('hub.cuts', this.checked ? '1' : '0'); } catch (e) {} };
    $('dleave').onclick = function () { S.rpc('duel_leave', { p_id: id }).then(function () { location.href = '/duel'; }, fail); };
    if (host) {
      var st0 = $('dstart'); st0.onclick = function () { st0.disabled = true; S.rpc('duel_start', { p_id: id }).then(function () { poll(); ping(); }, function (e) { fail(e); st0.disabled = false; }); };
      [].forEach.call(root.querySelectorAll('[data-land]'), function (b) { b.onclick = function () { save({ landscape: b.dataset.land }); }; });
      [].forEach.call(root.querySelectorAll('[data-set]'), function (x) { x.onchange = function () { var o = {}; o[x.dataset.set] = +x.value; save(o); }; });
    }
    if (host && !st.guest) { friendsBox(); qmPaint(true); if (!qmChecked) { qmChecked = true; S.rpc('duel_mm_status').then(function (r) { if (r && r.state !== 'idle') qmApply(r); }, function () {}); } }
  }

  /* ---------- quick match from the lobby: look for a stranger with this lobby's questions, or go back to waiting for friends ---------- */
  var qmOn = false, qmLast = null, qmT = null, qmTk = null, qmLeft = 0, qmAt = 0, qmSig = '', qmChecked = false;
  function treeHtml(sm) {
    var t = (sm && sm.tree) || {}, ks = Object.keys(t); if (!ks.length) return '<span class="muted small">No topic details</span>';
    return ks.map(function (sj) {
      return '<div class="qt-s"><b>' + E(String(sj).toUpperCase()) + '</b>' + Object.keys(t[sj]).map(function (g) {
        return '<div class="qt-g">' + (g ? '<span>' + E(g) + '</span>' : '') + '<ul>' + t[sj][g].map(function (x) { return '<li>' + E(x) + '</li>'; }).join('') + '</ul></div>'; }).join('') + '</div>';
    }).join('');
  }
  function propHtml(t, sm, who, key, picked) {
    sm = sm || {};
    return '<button type="button" class="qm-prop' + (picked ? ' on' : '') + '" data-vote="' + key + '"><b>' + E(t) + '</b><span class="muted small">' + E(who) + '</span>' +
      '<span class="qm-tree">' + treeHtml(sm) + '</span><span><i>Levels</i> ' + E((sm.levels || []).join(', ') || 'all') + ' · <i>Questions</i> ' + (sm.count || 12) + '</span>' + (picked ? '<em>Your pick ✓</em>' : '') + '</button>';
  }
  function qmPaint(force) {
    var el = document.getElementById('dqm'); if (!el) return; var r = qmOn ? qmLast : null;
    var sig = r ? JSON.stringify([r.state, r.my_vote, r.their_vote, r.opp && r.opp.username]) : 'idle';
    if (!force && sig === qmSig && el.firstChild) return; qmSig = sig;
    if (!r || r.state === 'idle') {
      el.innerHTML = '<h3>⚡ Quick match</h3><div class="muted small">Do not want to wait? Look for a stranger who is also searching, using this lobby’s questions. If you both agree on a format the duel starts. You can stop any time and go back to waiting for your friends.</div><div style="margin-top:10px"><button class="btn primary" id="qmgo">Find a stranger</button></div>';
      document.getElementById('qmgo').onclick = qmStart;
    } else if (r.state === 'proposal') {
      var o = r.opp || {}, nm = o.display_name || o.username;
      qmLeft = r.left_ms || 0; qmAt = Date.now();
      el.innerHTML = '<h3>🤝 Opponent found: ' + E(nm) + ' <span class="muted small">level ' + (o.level || 1) + '</span></h3><div class="muted small">Pick whose duel format to use. If you both pick the same one, the fight starts; otherwise we keep searching. <b id="qmt"></b></div>' +
        '<div class="qm-props">' + propHtml('Your format', r.mine, 'what you proposed', 'me', r.my_vote === 'me') + propHtml(nm + '’s format', r.theirs, 'what they proposed', 'them', r.my_vote === 'them') + '</div>' +
        '<div class="muted small">' + (r.their_vote ? 'They picked ' + (r.their_vote === 'me' ? 'your' : 'their own') + ' format.' : 'They have not picked yet.') + '</div><div style="margin-top:8px"><button class="btn" id="qmskip">Skip opponent</button> <button class="btn" id="qmstop">Stop searching</button></div>';
      [].forEach.call(el.querySelectorAll('[data-vote]'), function (b) { b.onclick = function () { S.rpc('duel_mm_vote', { p_for: b.dataset.vote }).then(qmApply, fail); }; });
      document.getElementById('qmskip').onclick = function () { S.rpc('duel_mm_skip').then(qmApply, fail); };
      document.getElementById('qmstop').onclick = qmStop;
    } else {
      el.innerHTML = '<h3>🔍 Looking for an opponent…</h3><div class="muted small" id="qmw"></div><div style="margin-top:10px"><button class="btn" id="qmstop">Stop searching, wait for friends</button></div>';
      document.getElementById('qmstop').onclick = qmStop;
    }
    qmText();
  }
  function qmText() {
    var r = qmLast, t = document.getElementById('qmt'), w2 = document.getElementById('qmw');
    if (t && r) t.textContent = Math.ceil(Math.max(0, qmLeft - (Date.now() - qmAt)) / 1000) + ' s';
    if (w2 && r) w2.textContent = 'Waiting ' + (r.waited || 0) + ' s · ' + (r.searching || 1) + ' searching now. Your invite link still works: if a friend joins, the search stops.';
  }
  function qmApply(r) {
    clearTimeout(qmT); clearInterval(qmTk);
    if (r && r.state === 'matched') { qmOn = false; root.innerHTML = '<div class="card"><h2>Opponent found! ⚔️</h2></div>'; location.href = '/duel/' + r.code; return; }
    if (!r || r.state === 'idle') { qmOn = false; qmLast = null; qmPaint(); return; }
    qmOn = true; qmLast = r; qmPaint();
    qmTk = setInterval(qmText, 250);
    qmT = setTimeout(function () { S.rpc('duel_mm_status').then(qmApply, function () { qmT = setTimeout(function () { S.rpc('duel_mm_status').then(qmApply, function () {}); }, 3000); }); }, r.state === 'proposal' ? 700 : 2000);
  }
  function qmStart() { var b = document.getElementById('qmgo'); if (b) b.disabled = true; S.rpc('duel_mm_join_lobby', { p_id: id }).then(qmApply, function (e) { if (b) b.disabled = false; fail(e); }); }
  function qmStop() { clearTimeout(qmT); clearInterval(qmTk); qmOn = false; qmLast = null; S.rpc('duel_mm_leave').then(function () { qmPaint(true); }, function () { qmPaint(true); }); }
  function save(o) {
    var s = Object.assign({}, st.settings, o); st.settings = s;
    [].forEach.call(root.querySelectorAll('[data-land]'), function (b) { b.classList.toggle('on', b.dataset.land === s.landscape); });
    S.rpc('duel_set', { p_id: id, p_settings: s }).then(ping, fail);
  }
  function friendsBox() {
    S.friends().then(function (l) {
      var f = (l || []).filter(function (x) { return x.status === 'accepted'; }).slice(0, 8), el = document.getElementById('dfr'); if (!el || !f.length) return;
      el.innerHTML = '<span class="muted small">Send the invite to:</span> ' + f.map(function (x) { return '<button class="chip" data-inv="' + E(x.username) + '">' + E(x.display_name || x.username) + '</button>'; }).join('');
      [].forEach.call(el.querySelectorAll('[data-inv]'), function (b) { b.onclick = function () { b.disabled = true; S.rpc('social_send', { p_to: b.dataset.inv, p_body: '⚔️ Duel me! ' + location.origin + '/duel/' + st.code, p_att: null }).then(function () { b.textContent = '✓ ' + b.textContent; }, fail); }; });
    }, function () {});
  }

  /* ---------- battle ---------- */
  /* Two layouts share the same element ids. 'classic' = page layout (compact cards on top, stage, question below; full profile cards
     at the sides on wide screens). 'arena' = full-viewport battle for phones in landscape and the Fullscreen button: fighters at the
     sides, the question in the middle between them. */
  function mode() { return big || mqL.matches ? 'arena' : 'classic'; }
  function hpbar(side) { var pct = st.hp_max ? Math.max(0, Math.round((side === 'host' ? st.hp_host : st.hp_guest) / st.hp_max * 100)) : 100, hp = side === 'host' ? st.hp_host : st.hp_guest; return '<div class="dl-hp' + (pct < 30 ? ' low' : '') + '" data-hp="' + side + '"><i style="width:' + pct + '%"></i><em>' + hp + ' / ' + st.hp_max + '</em></div>'; }
    function build() {
    stageBuilt = true; curMode = mode();
    var s = st.settings, h = st.host, g = st.guest, m = curMode;
    document.documentElement.classList.toggle('dl-lock', m === 'arena');
    if (m === 'arena') {
      root.innerHTML = '<div class="dl-arena" id="dstage">' + scene(s.landscape) + '<div class="dl-fx" id="dfx"></div>' +
        '<div class="dl-ar-bar"><span class="dl-clock" id="dclock">--:--</span><span class="dl-qn" id="dqn"></span><span class="dl-ar-btns"><button class="btn" id="dfs" title="' + (big ? 'Exit full screen' : 'Full screen') + '">' + (big ? '✕ Exit' : '⛶') + '</button><button class="btn" id="dff">Forfeit</button></span></div>' +
        '<div class="dl-ar-grid"><div class="dl-ar-s">' + pcard(h, 'host', st.hp_host, st.hp_max) + '<div class="dl-f dl-fl" id="fhost"></div></div>' +
        '<div class="dl-ar-m"><div class="card dl-q" id="dq"></div><div id="dlmsg" class="so-msg err"></div></div>' +
        '<div class="dl-ar-s">' + pcard(g, 'guest', st.hp_guest, st.hp_max) + '<div class="dl-f dl-fr2" id="fguest"></div></div></div><div class="dl-cd" id="dcd" hidden></div></div>';
    } else {
      root.innerHTML = '<div class="dl-classic"><aside class="dl-fc" data-side="host"><div class="dl-cardbox" id="cardhost"></div>' + hpbar('host') + '</aside><div class="dl-main">' +
        '<div class="dl-top">' + pcard(h, 'host', st.hp_host, st.hp_max) + '<div class="dl-mid"><div class="dl-clock" id="dclock">--:--</div><div class="dl-qn" id="dqn"></div></div>' + pcard(g, 'guest', st.hp_guest, st.hp_max) + '</div>' +
        '<div class="dl-stage" id="dstage">' + scene(s.landscape) + '<div class="dl-fx" id="dfx"></div><div class="dl-f dl-fl" id="fhost"></div><div class="dl-f dl-fr2" id="fguest"></div><div class="dl-cd" id="dcd" hidden></div></div>' +
        '<div class="card dl-q" id="dq"></div><div id="dlmsg" class="so-msg err"></div><div class="dl-actions"><button class="btn" id="dfs">⛶ Full screen</button><button class="btn" id="dff">Forfeit</button></div></div>' +
        '<aside class="dl-fc" data-side="guest"><div class="dl-cardbox" id="cardguest"></div>' + hpbar('guest') + '</aside></div>';
      ['host', 'guest'].forEach(function (sd) { fullCard(sd); });
    }
    setPose('host', 'idle'); setPose('guest', 'idle');
    document.getElementById('dff').onclick = function () { if (confirm('Forfeit this duel? You lose, and no XP is given.')) S.rpc('duel_leave', { p_id: id }).then(poll, fail); };
    document.getElementById('dfs').onclick = function () { setBig(!big); };
    if (view) paintQ();
  }
  function fullCard(side) {
    var p = st[side], box = document.getElementById('card' + side); if (!p || !box) return;
    var show = function (d) { var b = document.getElementById('card' + side); if (b && d) { b.innerHTML = S.cardSVG(d, '').replace('<svg ', '<svg class="dl-cardsvg" '); b.closest('.dl-classic').classList.add('has-full'); } };
    if (cardCache[p.username]) return show(cardCache[p.username]);
    S.rpc('social_card', { p_username: p.username }).then(function (d) { if (d) { cardCache[p.username] = d; show(d); } }, function () {});
  }
  function setBig(on) {
    big = !!on; var de = document.documentElement;
    try { if (big && de.requestFullscreen && !document.fullscreenElement) de.requestFullscreen().catch(function () {}); else if (!big && document.fullscreenElement && document.exitFullscreen) document.exitFullscreen(); } catch (e) {}
    relayout();
  }
  function relayout() {
    if (!st || !stageBuilt || st.status === 'lobby' || mode() === curMode) { if (st && st.status === 'lobby') document.documentElement.classList.remove('dl-lock'); if (curMode === 'arena' && document.getElementById('dfs')) { var b = document.getElementById('dfs'); b.textContent = big ? '✕ Exit' : '⛶'; } return; }
    build(); applyQ(); if (st.status === 'done') result();
  }
  if (mqL.addEventListener) mqL.addEventListener('change', relayout); else if (mqL.addListener) mqL.addListener(relayout);
  document.addEventListener('fullscreenchange', function () { if (!document.fullscreenElement && big) { big = false; relayout(); } });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && big && !document.fullscreenElement) setBig(false); });
  /* Each fighter keeps one pre-rendered SVG per pose (both fighters, opponent included, are local copies driven by the event
     stream). Switching pose only toggles visibility, so there is no re-parse lag and the idle loop never restarts mid-fight. */
  var POSES = ['idle', 'attack', 'hit', 'win', 'lose'];
  function fighter(side) {
    var p = st[side], cur = pose[side] || 'idle';
    return POSES.map(function (po) { return '<span class="dl-pz" data-pz="' + po + '"' + (po === cur ? '' : ' hidden') + '>' + C.svg(p.cls, p.tier || 0, po, { size: 220, flip: side === 'guest', id: 'f' + side + po, cos: p.cos }) + '</span>'; }).join('');
  }
  function setPose(side, po) {
    var el = document.getElementById('f' + side); if (!el || !st[side]) { pose[side] = po; return; }
    var key = (st[side].cls || '') + '|' + (st[side].tier || 0) + '|' + JSON.stringify(st[side].cos || []);
    if (el.dataset.key !== key || !el.firstChild) { el.dataset.key = key; pose[side] = po; el.innerHTML = fighter(side); return; }
    if (pose[side] === po) return;
    pose[side] = po;
    [].forEach.call(el.children, function (c) { c.hidden = c.dataset.pz !== po; });
  }
  function float(side, text, cls) {
    var fx = document.getElementById('dfx'); if (!fx) return; var n = document.createElement('div'); n.className = 'dl-float ' + cls + ' ' + side; n.textContent = text; fx.appendChild(n); setTimeout(function () { n.remove(); }, 1400);
  }
  var histBatch = false;
  function playEvents(evs) {
    var hist = histBatch; histBatch = false;
    /* a critical hit/heal plays its full cutscene INSTEAD of the normal attack: no orbs, arrows or weapon scene underneath it */
    var cutOf = function (e) { return !hist && e.crit && (e.kind === 'strike' || e.kind === 'heal') && w.HubCut && w.HubCut.on() && !document.hidden; };
    var wxOf = function (e) { return !hist && !cutOf(e) && e.kind === 'strike' && w.HubWfx && st[e.side] && w.HubWfx.weaponOf(st[e.side].cos); };
    var at = [], acc = 0;
    evs.forEach(function (e) { at.push(acc); var id = wxOf(e), inf = id && w.HubWfx.info(id); acc += hist ? 450 : cutOf(e) ? w.HubCut.TOTAL * 1000 + 350 : (inf && inf.rar === 'legendary' ? 3000 : 2400); });
    evs.forEach(function (e, n) {
      setTimeout(function () {
        if (st.status === 'done' && !document.getElementById('fhost')) return;
        var A = e.side, B = A === 'host' ? 'guest' : 'host', box = document.getElementById('dstage');
        var cut = false;
        if (cutOf(e) && st.status === 'active' && st[A] && st[B] && box) {
          var who = function (sd) { var p = st[sd]; return { cls: p.cls, tier: p.tier || 0, cos: p.cos, name: p.display_name || p.username }; };
          cut = !!w.HubCut.play({ stage: box, side: A, A: who(A), B: who(B), kind: e.kind === 'heal' ? 'heal' : 'attack', amount: e.amount });
        }
        if (cut) {                                   /* the cutscene owns the visuals; land the numbers when its blow lands */
          var hit = Math.round((w.HubCut.lastHit || 2) * 1000);
          setTimeout(function () {
            if (e.kind === 'strike') { box.classList.add('shake-' + B); setPose(B, 'hit'); float(B, 'CRIT -' + e.amount, 'crit'); }
            else { setPose(A, 'win'); float(A, 'CRIT +' + e.amount, 'heal'); }
            hpBars(e.hp_host, e.hp_guest);
          }, hit);
          setTimeout(function () { setPose(A, 'idle'); setPose(B, 'idle'); box.classList.remove('shake-' + B); }, w.HubCut.TOTAL * 1000 + 150);
        } else if (e.kind === 'strike') {
          var cls = st[A] && I.key(st[A].cls), ranged = cls === 'archer' || cls === 'wizard';
          var wid = wxOf(e), winf = wid && w.HubWfx.info(wid), played = false;
          setPose(A, 'attack');
          if (wid && box && st.status === 'active') played = !!w.HubWfx.play({ stage: box, side: A, id: wid, onHit: function () { box.classList.add('shake-' + B); setPose(B, 'hit'); float(B, (e.crit ? 'CRIT -' : '-') + e.amount, e.crit ? 'crit' : 'dmg'); } });
          if (!played) {
            if (ranged) setTimeout(function () { shoot(A, cls); }, 420);
            setTimeout(function () { box && box.classList.add('shake-' + B); setPose(B, 'hit'); float(B, (e.crit ? 'CRIT -' : '-') + e.amount, e.crit ? 'crit' : 'dmg'); }, ranged ? 980 : 620);
          }
          setTimeout(function () { setPose(A, 'idle'); setPose(B, 'idle'); box && box.classList.remove('shake-' + B); }, played ? winf.dur * 1000 + 250 : 2300);
        } else if (e.kind === 'heal') { setPose(A, 'win'); float(A, (e.crit ? 'CRIT +' : '+') + e.amount, 'heal'); setTimeout(function () { setPose(A, 'idle'); }, 1700); }
        else float('host', 'Nobody got it', 'miss');
        if (!cut) hpBars(e.hp_host, e.hp_guest);
        if (view && e.idx === view.idx) { viewRes = { ans: e.ans, kind: e.kind, side: e.side, ms: e.ms }; paintQ(); }
      }, at[n]);
    });
  }
  function shoot(A, cls) {
    var fx = document.getElementById('dfx'); if (!fx) return; var n = document.createElement('div'); n.className = 'dl-shot ' + A + ' ' + cls; n.textContent = cls === 'archer' ? '➳' : '✦'; fx.appendChild(n); setTimeout(function () { n.remove(); }, 1000);
  }
  function hpBars(a, b) {
    [['host', a], ['guest', b]].forEach(function (x) { [].forEach.call(root.querySelectorAll('[data-hp="' + x[0] + '"]'), function (el) { el.firstChild.style.width = Math.max(0, Math.round(x[1] / st.hp_max * 100)) + '%'; el.lastChild.textContent = x[1] + ' / ' + st.hp_max; el.classList.toggle('low', x[1] / st.hp_max < .3); }); });
  }
  function paintQ() {
    var el = document.getElementById('dq'); if (!el) return;
    if (!view) { el.innerHTML = '<div class="muted" style="text-align:center;padding:14px">Get ready…</div>'; return; }
    var q = view, done = viewRes != null, kindL = q.kind === 'heal' ? '<span class="dl-k heal">💚 Heal round: first correct restores your HP</span>' : '<span class="dl-k atk">⚔️ Attack round: first correct strikes</span>';
    var locked = q.locked || (picked != null && picked.idx === q.idx && picked.wrong);
    el.innerHTML = '<div class="dl-qh">' + kindL + '<span class="muted small">' + E(q.subject || '') + (q.section ? ' · ' + E(q.section) : '') + '</span></div><div class="dl-qt">' + RT(q.text) + '</div><div class="dl-bar"><i id="dbar"></i></div>' +
      '<div class="dl-opts">' + q.options.map(function (o, i) {
        var c = ''; if (done && viewRes.ans === i) c = ' right'; else if (picked && picked.idx === q.idx && picked.c === i && picked.wrong) c = ' bad';
        return '<button class="dl-opt' + c + '" data-o="' + i + '"' + (done || locked || (picked && picked.idx === q.idx && !picked.wrong) ? ' disabled' : '') + '><kbd>' + 'ABCDEF'[i] + '</kbd><span>' + RT(o) + '</span></button>';
      }).join('') + '</div><div class="dl-note">' + (done ? (viewRes.kind === 'miss' ? 'Nobody got it right in time.' : (viewRes.side === st.side ? 'You were first! ' : 'Your opponent was first. ') + (viewRes.ms != null ? '(' + (viewRes.ms / 1000).toFixed(2) + ' s)' : '')) : picked && picked.idx === q.idx && !picked.wrong ? 'Locked in! Checking who was first…' : locked ? 'Wrong answer. You are locked out of this one' + (q.other_locked ? ', and so is your opponent.' : '. Your opponent can still answer.') : (q.other_locked ? 'Your opponent got it wrong. Answer now!' : 'Be fast and be right.')) + '</div>';
    [].forEach.call(el.querySelectorAll('[data-o]'), function (b) { b.onclick = function () { answer(+b.dataset.o); }; });
  }
  function answer(c) {
    if (!view || viewRes != null || busy) return; busy = true; var idx = view.idx;
    picked = { idx: idx, c: c, wrong: false }; paintQ();
    var ms = Math.max(0, Math.round(performance.now() - shownAt));      /* our own stopwatch: from the moment the question appeared on this screen */
    S.rpc('duel_answer', { p_id: id, p_idx: idx, p_choice: c, p_ms: ms }).then(function (r) {
      busy = false;
      if (r && r.accepted && r.correct === false) { picked.wrong = true; view.locked = true; }
      else if (r && !r.accepted) { picked = null; if (r.why === 'late') msg('Too slow. That question is over.'); }
      paintQ(); poll(); ping();
    }, function (e) { busy = false; picked = null; fail(e); paintQ(); });
  }
  function showQ(q) { view = q; viewRes = null; picked = null; msg(''); shownAt = performance.now(); if (q.idx === 0) flashUntil = Date.now() + 900; paintQ(); }
  function applyQ() {
    var q = st.q, cd = document.getElementById('dcd'); if (!cd) return;
    deadS = q && !q.waiting ? Date.now() + q.starts_in : 0; deadQ = q ? Date.now() + q.left : 0; deadT = Date.now() + (st.time_left || 0);
    if (q && q.text != null && (!view || view.idx !== q.idx)) {
      /* the text arrives slightly before the start; show it exactly on the dot, and start our own stopwatch then */
      if (q.starts_in > 30) { if (revealIdx !== q.idx) { revealIdx = q.idx; clearTimeout(revealT); revealT = setTimeout(function () { var n = st && st.q && st.q.idx === q.idx && st.q.text != null ? st.q : q; if (!view || view.idx !== n.idx) showQ(n); }, q.starts_in); } }
      else showQ(q);
    }
    else if (q && view && q.idx === view.idx) { view.locked = q.locked; view.other_locked = q.other_locked; view.mine_pending = q.mine_pending; if (q.locked) paintQ(); }
    document.getElementById('dqn').textContent = 'Question ' + Math.min(st.cur + 1, st.total) + ' of ' + st.total;
  }
  function tick() {
    var cd = document.getElementById('dcd'), clock = document.getElementById('dclock'); if (!clock || st.status !== 'active') return;
    clock.textContent = fmt(deadT - Date.now()); clock.classList.toggle('low', deadT - Date.now() < 30000);
    var s = deadS - Date.now(), wait = st.q && st.q.waiting, flash = Date.now() < flashUntil;
    cd.hidden = !(wait || (s > 0 && st.q) || flash);
    if (!cd.hidden) {
      var t = wait ? 'Waiting for both players…' : flash && s <= 0 ? 'FIGHT!' : st.cur === 0 && st.q && !view ? String(Math.min(3, Math.ceil(s / 1000))) : 'Next…';
      if (cd.dataset.t !== t) { cd.dataset.t = t; cd.textContent = t; cd.className = 'dl-cd ' + (wait ? 'wait' : t === 'FIGHT!' ? 'go' : /^\d$/.test(t) ? 'num' : 'next'); void cd.offsetWidth; cd.classList.add('pop'); }
    }
    var bar = document.getElementById('dbar'); if (bar && view) bar.style.width = Math.max(0, Math.min(100, (deadQ - Date.now()) / (st.settings.q_time * 1000) * 100)) + '%';
    connection();
  }
  /* connection watchdog: our own poll failing for 15 s, or the opponent silent for 15 s */
  function overlay(html) {
    if (!html) { if (offEl) { offEl.remove(); offEl = null; } return; }
    if (!offEl) { offEl = document.createElement('div'); offEl.className = 'dl-off'; offEl.setAttribute('role', 'alertdialog'); document.body.appendChild(offEl); offEl.onclick = function (e) { var b = e.target.closest('[data-claim]'); if (b) { b.disabled = true; S.rpc('duel_claim_timeout', { p_id: id }).then(poll, fail); } }; }
    if (offEl.dataset.h !== html) { offEl.dataset.h = html; offEl.innerHTML = html; }
  }
  function connection() {
    if (!st || st.status !== 'active') return overlay(null);
    var me = Date.now() - lastOk;
    if (me > 15000) return overlay('<div class="dl-offc"><div class="dl-offi">📡</div><h3>You are disconnected</h3><p>We cannot reach the server. Check your connection; the duel carries on as soon as it is back.</p><p class="small">Last contact ' + Math.round(me / 1000) + ' s ago</p></div>');
    var gone = (st.opp_ago || 0) + me;
    if (gone > 15000) { var left = Math.max(0, 30 - Math.round(gone / 1000));
      return overlay('<div class="dl-offc"><div class="dl-offi">🔌</div><h3>Your opponent disconnected</h3><p>' + (st.q && st.q.waiting ? 'They have not finished loading the arena.' : 'They stopped responding.') + ' The duel waits for them to come back.</p>' + (left ? '<p class="small">You can claim the win in ' + left + ' s.</p>' : '<button class="btn primary" data-claim>Claim the win</button><p class="small">Otherwise the duel ends by itself after a minute.</p>') + '</div>'); }
    overlay(null);
  }

  /* ---------- result ---------- */
  function duelXp() {
    var x = st.duel_xp;
    if (st.result === 'forfeit') return 'No XP for forfeited duels.' + (x ? ' ' + left(x) : '');
    if (!x) return draw0() + ' XP (up to 5 duels a day)';
    if (x.earned != null) return '+' + x.earned + ' XP · ' + left(x);
    return 'No XP this time: ' + (x.left <= 0 ? 'you have used all ' + x.cap + ' XP-earning duels today.' : 'the duel was too short.') + ' ' + left(x);
  }
  function left(x) { return x.left > 0 ? x.left + ' of ' + x.cap + ' XP duels left today.' : '0 of ' + x.cap + ' XP duels left today. You can keep playing for fun, or use an <a href="/social#items">arena ticket</a> for 10 more.'; }
  function draw0() { return st.winner === 'draw' ? '+25' : st.winner === st.side ? '+40' : '+15'; }
  function result() {
    var me = st.side, w2 = st.winner, win = w2 === me, draw = w2 === 'draw', why = { ko: 'Knockout!', time: 'Time ran out: higher HP wins.', questions: 'Out of questions: higher HP wins.', forfeit: 'A player left the duel.' }[st.result] || '';
    overlay(null); if (!document.getElementById('fhost')) { build(); applyQ(); }
    setPose('host', w2 === 'host' ? 'win' : draw ? 'idle' : 'lose'); setPose('guest', w2 === 'guest' ? 'win' : draw ? 'idle' : 'lose'); hpBars(st.hp_host, st.hp_guest);
    var st2 = document.getElementById('dstage'); if (st2 && !document.getElementById('dres')) {
      var d = document.createElement('div'); d.id = 'dres'; d.className = 'dl-res ' + (draw ? 'draw' : win ? 'win' : 'lose');
      d.innerHTML = '<h2>' + (draw ? 'Draw' : win ? 'Victory!' : 'Defeat') + '</h2><p>' + E(why) + '</p><p class="small">' + duelXp() + '</p><div><button class="btn primary" id="dagain">Play again</button> <a class="btn" href="/duel">New duel</a> <a class="btn" href="/social">Back to friends</a></div><p class="small" id="dagm"></p>';
      st2.appendChild(d); again();
    }
    msg(''); var dq = document.getElementById('dq'); if (dq) dq.hidden = true; var ff = document.getElementById('dff'); if (ff) ff.hidden = true; var fb = document.getElementById('dfs'); if (fb && curMode === 'classic') fb.hidden = true;
  }

  /* a rematch draws new questions from the same topics and levels (as many as before, never repeating the last set unless the topics run dry) */
  function RT(t) { return window.HubRich ? HubRich.html(t) : E(t); }
  function shuf(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function freshQuestions() {
    return Promise.all([S.rpc('duel_topics', { p_id: id }), fetch('/api/bank').then(function (r) { return r.json(); })]).then(function (x) {
      var tp = x[0], B = x[1], want = {}, secs = {}, used = {}, lv = {};
      (tp.sections || []).forEach(function (t) { want[(t.s || '') + '|' + (t.c || '') + '|' + (t.g || '')] = 1; });
      (tp.used || []).forEach(function (q) { used[q] = 1; }); (tp.levels || []).forEach(function (l) { lv[l] = 1; });
      B.subjects.forEach(function (sj) { sj.sections.forEach(function (sc) { if (want[sj.slug + '|' + sc.label + '|' + (sc.group || '')]) secs[sc.id] = 1; }); });
      var pool = B.questions.filter(function (q) { return secs[q.c] && (!Object.keys(lv).length || lv[q.l]); });
      if (pool.length < 3) return null;                              // unknown topics: fall back to replaying the old set
      var n = Math.min(Math.max(3, tp.count || 10), 60), fresh = shuf(pool.filter(function (q) { return !used[q.q]; })), old = shuf(pool.filter(function (q) { return used[q.q]; }));
      var pick = fresh.slice(0, n); if (pick.length < n) pick = pick.concat(old.slice(0, n - pick.length));
      var lab = {}; B.subjects.forEach(function (sj) { sj.sections.forEach(function (sc) { lab[sc.id] = [sc.label, sc.group || '']; }); });
      return shuf(pick).map(function (src) {
        var order = shuf(src.o.map(function (_, i) { return i; }));
        return { q: src.q, o: order.map(function (i) { return src.o[i]; }), a: order.indexOf(src.a), s: src.s, c: (lab[src.c] || [''])[0], g: (lab[src.c] || ['', ''])[1], l: src.l };
      });
    }).catch(function () { return null; });
  }
  function again() {
    var b = document.getElementById('dagain'); if (!b) return;
    b.onclick = function () {
      b.disabled = true; var m0 = document.getElementById('dagm'); if (m0) m0.textContent = 'Shuffling new questions…';
      freshQuestions().then(function (qs) { return S.rpc('duel_rematch', { p_id: id, p_questions: qs }); }).then(function (r) { location.href = '/duel/' + r.code; }, function (e) { b.disabled = false; var m = document.getElementById('dagm'); if (m) m.textContent = S.friendly(e); });
    };
    clearInterval(again.t); again.t = setInterval(function () {
      S.rpc('duel_state', { p_id: id, p_after: 9e15 }).then(function (s) {
        var m = document.getElementById('dagm'), bb = document.getElementById('dagain'); if (!m || !bb) return;
        var op = st[st.side === 'host' ? 'guest' : 'host'] || {}, nm = op.display_name || op.username || 'Your opponent';
        if (s.rematch && !s.rematch.mine) { bb.textContent = 'Accept rematch ⚔️'; m.textContent = nm + ' wants to play again.'; }
        else if (s.rematch) { bb.textContent = 'Open rematch lobby'; m.textContent = 'Waiting for ' + nm + ' to join the rematch…'; }
      }, function () {});
    }, 2500);
  }

  /* ---------- loop ---------- */
  function ping() { try { if (chan) chan.send({ type: 'broadcast', event: 'p', payload: {} }); } catch (e) {} }
  function poll() {
    if (!id) return Promise.resolve();
    var t0 = performance.now();
    return S.rpc('duel_state', { p_id: id, p_after: lastEv }).then(function (s) {
      lastOk = Date.now(); rtt = Math.round(rtt * .7 + (performance.now() - t0) * .3);
      var prev = st; st = s; var evs = s.events || []; if (evs.length) lastEv = evs[evs.length - 1].id;
      if (s.status === 'lobby') { if (qmOn && s.guest) qmStop(); var sig = JSON.stringify([s.settings, s.guest && s.guest.username, s.total]); if (lastStatus !== 'lobby' || sig !== (poll.sig || '')) { poll.sig = sig; lobby(); } lastStatus = 'lobby'; return; }
      if (s.status === 'cancelled' && qmOn) { S.rpc('duel_mm_status').then(function (r) { if (r && r.state === 'matched') qmApply(r); else { qmOn = false; st.status = 'cancelled'; poll(); } }, function () { qmOn = false; }); stop(); return; }
      if (s.status === 'cancelled') { overlay(null); document.documentElement.classList.remove('dl-lock'); root.innerHTML = '<div class="card"><h2>Duel cancelled</h2><p class="muted">The host closed this lobby.</p><a class="btn primary" href="/duel">Start a new duel</a></div>'; stop(); return; }
      if (lastStatus !== 'active' && lastStatus !== 'done') { stageBuilt = false; }
      if (!stageBuilt) { build(); lastEv = 0; evs = s.events; histBatch = !!(evs && evs.length); }
      lastStatus = s.status; applyQ();
      if (s.status === 'active' && !readied) { readied = true; S.rpc('duel_ready', { p_id: id }).then(function () { poll(); ping(); }, function () { readied = false; }); }
      if (s.status === 'active') { if (evs.length) playEvents(evs); }
      else if (s.status === 'done') { var fin = function () { result(); stop(true); }; if (evs.length) { playEvents(evs); setTimeout(fin, evs.length * 700 + 900); } else fin(); }
    }, function (e) { if (/duel_not_found/.test(e.message || '')) { root.innerHTML = '<div class="card"><h2>Duel not found</h2><p class="muted">' + E(S.friendly(e)) + '</p><a class="btn primary" href="/duel">Back</a></div>'; stop(); } });
  }
  function stop(keepTick) { clearInterval(timer); timer = null; if (!keepTick) clearInterval(stop.tk); }
  function loop() {
    clearInterval(timer); timer = setInterval(function () { if (!document.hidden || st) poll(); }, st && st.status === 'active' ? 700 : 2000);
  }
  function realtime() {
    w.HubAuth.getClient().then(function (c) { if (!c || !c.sb.channel) return; chan = c.sb.channel('duel:' + id, { config: { broadcast: { self: false } } }); chan.on('broadcast', { event: 'p' }, function () { poll(); }); chan.subscribe(); }).catch(function () {});
  }
  function begin() {
    S.me().then(function (m) {
      if (m === undefined) { root.innerHTML = '<div class="card"><h2>Sign in to duel</h2><p class="muted" style="margin:8px 0 14px">Duels need an account so XP and results can be tracked.</p><button class="btn primary" id="si">Sign in with Google</button></div>'; document.getElementById('si').onclick = function () { HubAuth.signIn(); return false; }; return; }
      if (m === null) { root.innerHTML = '<div class="card"><h2>Create your profile first</h2><p class="muted" style="margin:8px 0 14px">Pick a username on the Friends page, then come back to this link.</p><a class="btn primary" href="/social">Open Friends</a></div>'; return; }
      S.rpc('duel_join', { p_code: code }).then(function (r) { id = r.id || r; realtime(); poll().then(function () { loop(); }); ping(); setInterval(function () { if (st && st.status === 'active') { loop(); } }, 5000); setInterval(function () { if (st && st.status === 'active') S.rpc('duel_ping', { p_id: id, p_rtt: rtt }).catch(function () {}); }, 3000); stop.tk = setInterval(tick, 100); }, function (e) { root.innerHTML = '<div class="card"><h2>Cannot join</h2><p class="muted">' + E(S.friendly(e)) + '</p><a class="btn primary" href="/duel">Back</a></div>'; });
    });
  }
  document.addEventListener('keydown', function (e) { if (st && st.status === 'active' && view && !/input|select|textarea/i.test(e.target.tagName)) { var k = (e.key || '').toUpperCase(), i = '1234'.indexOf(k); if (i < 0) i = 'ABCD'.indexOf(k); if (i >= 0 && i < view.options.length) answer(i); } });
  HubAuth.init().then(function () { if (!begin.done) { begin.done = true; begin(); } });
})(window);
