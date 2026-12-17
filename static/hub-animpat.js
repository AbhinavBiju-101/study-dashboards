/* Animated card backgrounds. They are drawn as groups of SVG shapes moved by CSS animations (transform/opacity only),
 * so they play on the live card and are captured frame by frame by the GIF export (hub-gif.js). Loaded right after hub-icons.js. */
(function (w) {
  'use strict';
  var I = w.HubIcons; if (!I || I._anim) return; I._anim = 1;
  var CSS = [
    '.ap{animation-iteration-count:infinite;animation-timing-function:linear}',
    '.ap-fall{animation-name:ap-fall}.ap-rise{animation-name:ap-rise}.ap-tw{animation-name:ap-tw;animation-timing-function:ease-in-out;transform-box:fill-box;transform-origin:center}',
    '.ap-ring{animation-name:ap-ring;animation-timing-function:ease-out;transform-box:fill-box;transform-origin:center}',
    '.ap-sweep{animation-name:ap-sweep;animation-timing-function:ease-in-out}.ap-scan{animation-name:ap-scan}',
    '.ap-spin{animation-name:ap-spin;transform-box:view-box;transform-origin:600px 430px}.ap-sway{animation-name:ap-sway;animation-timing-function:ease-in-out}',
    '.ap-pulse{animation-name:ap-pulse;animation-timing-function:ease-in-out}.ap-flip{animation-name:ap-flip;transform-box:fill-box;transform-origin:center}',
    '@keyframes ap-fall{from{transform:translate(0,-80px)}to{transform:translate(var(--dx,0px),1300px)}}',
    '@keyframes ap-rise{from{transform:translate(0,80px)}to{transform:translate(var(--dx,0px),-1300px)}}',
    '@keyframes ap-tw{0%,100%{opacity:.1;transform:scale(.5)}50%{opacity:1;transform:scale(1.15)}}',
    '@keyframes ap-ring{from{transform:scale(.2);opacity:.9}to{transform:scale(1);opacity:0}}',
    '@keyframes ap-sweep{from{transform:translateX(-900px)}to{transform:translateX(1700px)}}',
    '@keyframes ap-scan{from{transform:translateY(-60px)}to{transform:translateY(1300px)}}',
    '@keyframes ap-spin{to{transform:rotate(360deg)}}',
    '@keyframes ap-sway{0%,100%{transform:translateX(-60px)}50%{transform:translateX(60px)}}',
    '@keyframes ap-pulse{0%,100%{opacity:.35}50%{opacity:1}}',
    '@keyframes ap-flip{0%,100%{transform:scale(1,1) rotate(0)}50%{transform:scale(.2,1) rotate(40deg)}}',
    '@media (prefers-reduced-motion:reduce){.ap{animation:none!important}}'
  ].join('');
  try { var st = document.createElement('style'); st.id = 'hub-animpat'; st.textContent = CSS; document.head.appendChild(st); } catch (e) {}

  function R(seed) { var s = seed * 9301 + 49297; return function () { s = (s * 9301 + 49297) % 233280; return s / 233280; }; }
  function f(n) { return n.toFixed(1); }
  function an(cls, dur, delay, extra) { return ' class="ap ' + cls + '" style="animation-duration:' + f(dur) + 's;animation-delay:-' + f(delay) + 's' + (extra || '') + '"'; }
  /* n elements spread over the card, each on its own clock; make(x, y, r, i) -> svg markup */
  function field(w_, h_, n, seed, cls, dur0, spread, make, extra) {
    var r = R(seed), o = '', i;
    for (i = 0; i < n; i++) { var x = r() * w_, y = r() * h_, d = dur0 * (1 - spread / 2 + r() * spread); o += '<g' + an(cls, d, r() * d, extra ? extra(r) : '') + '>' + make(x, y, r, i) + '</g>'; }
    return o;
  }
  var A = {
    rain: function (W, H) { return field(W, 0, 70, 1, 'ap-fall', 1.1, .6, function (x, y, r) { var l = 30 + r() * 40; return '<path d="M' + f(x) + ' 0l-5 ' + f(l) + '" stroke="#fff" stroke-opacity="' + f(.22 + r() * .3) + '" stroke-width="' + f(1.4 + r()) + '" stroke-linecap="round"/>'; }, function () { return ';--dx:-60px'; }); },
    snowfall: function (W, H) { return field(W, 0, 60, 2, 'ap-fall', 9, .7, function (x, y, r) { return '<circle cx="' + f(x) + '" cy="0" r="' + f(2 + r() * 4) + '" fill="#fff" fill-opacity="' + f(.25 + r() * .35) + '"/>'; }, function (r) { return ';--dx:' + Math.round((r() - .5) * 140) + 'px'; }); },
    embers: function (W, H) { return field(W, H, 46, 3, 'ap-rise', 7, .7, function (x, y, r) { return '<circle cx="' + f(x) + '" cy="' + f(H) + '" r="' + f(1.6 + r() * 3) + '" fill="#fff" fill-opacity="' + f(.3 + r() * .4) + '"/>'; }, function (r) { return ';--dx:' + Math.round((r() - .5) * 120) + 'px'; }) + '<rect y="' + f(H * .7) + '" width="' + W + '" height="' + f(H * .3) + '" fill="#fff" fill-opacity=".05"/>'; },
    twinkle: function (W, H) { return field(W, H, 70, 4, 'ap-tw', 3, .9, function (x, y, r) { var s = 3 + r() * 6; return '<path d="M' + f(x) + ' ' + f(y - s) + ' ' + f(x + s * .3) + ' ' + f(y - s * .3) + ' ' + f(x + s) + ' ' + f(y) + ' ' + f(x + s * .3) + ' ' + f(y + s * .3) + ' ' + f(x) + ' ' + f(y + s) + ' ' + f(x - s * .3) + ' ' + f(y + s * .3) + ' ' + f(x - s) + ' ' + f(y) + ' ' + f(x - s * .3) + ' ' + f(y - s * .3) + 'Z" fill="#fff" fill-opacity=".85"/>'; }); },
    ripples: function (W, H) { var o = '', k, r = R(5); for (k = 0; k < 4; k++) { var cx = W * (.2 + r() * .6), cy = H * (.2 + r() * .6); for (var j = 0; j < 3; j++) o += '<circle cx="' + f(cx) + '" cy="' + f(cy) + '" r="' + (150 + k * 30) + '" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3"' + an('ap-ring', 5 + k, j * (5 + k) / 3 + k) + '/>'; } return o; },
    matrix: function (W, H) { var r = R(6), o = '', k, ch = '01ABCDEF/=+*'; for (k = 0; k < 26; k++) { var x = 20 + k * (W - 40) / 25, n = 6 + Math.floor(r() * 7), g = ''; for (var j = 0; j < n; j++) g += '<text x="' + f(x) + '" y="' + (j * 20) + '" font-family="monospace" font-size="18" fill="#fff" fill-opacity="' + f(.08 + .4 * j / n) + '">' + ch.charAt(Math.floor(r() * ch.length)) + '</text>'; var d = 4 + r() * 5; o += '<g' + an('ap-fall', d, r() * d) + '>' + g + '</g>'; } return o; },
    drift: function (W, H) { return field(W, H, 30, 7, 'ap-rise', 11, .7, function (x, y, r) { var s = 8 + r() * 26; return '<circle cx="' + f(x) + '" cy="' + f(H) + '" r="' + f(s) + '" fill="#fff" fill-opacity=".07" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>'; }, function (r) { return ';--dx:' + Math.round((r() - .5) * 100) + 'px'; }); },
    sweep: function (W, H) { return '<g' + an('ap-sweep', 5.5, 0) + '><path d="M0 0H170L90 ' + (H + 200) + 'H-80Z" transform="translate(0 -100)" fill="#fff" fill-opacity=".16"/><path d="M200 0H230L150 ' + (H + 200) + 'H120Z" transform="translate(0 -100)" fill="#fff" fill-opacity=".1"/></g>'; },
    scanner: function (W, H) { var o = '', k; for (k = 0; k <= W; k += 60) o += '<path d="M' + k + ' 0V' + H + '" stroke="#fff" stroke-opacity=".07" stroke-width="1.4"/>'; for (k = 0; k <= H; k += 60) o += '<path d="M0 ' + k + 'H' + W + '" stroke="#fff" stroke-opacity=".07" stroke-width="1.4"/>'; return o + '<g' + an('ap-scan', 4.2, 0) + '><rect width="' + W + '" height="90" y="-90" fill="#fff" fill-opacity=".05"/><rect width="' + W + '" height="4" y="-4" fill="#fff" fill-opacity=".5"/></g>'; },
    confetti: function (W, H) { return field(W, 0, 44, 8, 'ap-fall', 7, .7, function (x, y, r) { var a = Math.floor(r() * 180); return '<rect x="' + f(x) + '" y="0" width="' + f(8 + r() * 8) + '" height="' + f(4 + r() * 4) + '" rx="1.5" fill="#fff" fill-opacity="' + f(.25 + r() * .35) + '" transform="rotate(' + a + ' ' + f(x) + ' 0)"/>'; }, function (r) { return ';--dx:' + Math.round((r() - .5) * 160) + 'px'; }); },
    orbits: function (W, H) { var o = '', k; for (k = 1; k <= 4; k++) { var rr = 140 + k * 120, n = 2 + k; o += '<g' + an('ap-spin', 30 + k * 12, k * 7, k % 2 ? ';animation-direction:reverse' : '') + '><ellipse cx="600" cy="430" rx="' + rr + '" ry="' + f(rr * .42) + '" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="2" stroke-dasharray="6 14"/>'; for (var j = 0; j < n; j++) { var a = j / n * 6.283; o += '<circle cx="' + f(600 + rr * Math.cos(a)) + '" cy="' + f(430 + rr * .42 * Math.sin(a)) + '" r="' + (5 + (j % 2) * 3) + '" fill="#fff" fill-opacity=".6"/>'; } o += '</g>'; } return o; },
    aurorafl: function (W, H) { var o = '', k; for (k = 0; k < 4; k++) { var y = H * (.25 + k * .17), d = 9 + k * 3; o += '<g' + an('ap-sway', d, k * 3) + '><path d="M-100 ' + f(y) + 'C' + f(W * .25) + ' ' + f(y - 150) + ' ' + f(W * .5) + ' ' + f(y + 150) + ' ' + f(W * .75) + ' ' + f(y - 40) + 'S' + f(W + 60) + ' ' + f(y + 60) + ' ' + (W + 100) + ' ' + f(y) + 'V' + f(y + 90) + 'H-100Z" fill="#fff" fill-opacity="' + f(.07 + k * .015) + '"/></g>'; } return o; },
    pulsegrid: function (W, H) { var o = '', x, y; for (y = 30; y < H; y += 60) for (x = 30; x < W; x += 60) o += '<circle cx="' + x + '" cy="' + y + '" r="4" fill="#fff"' + an('ap-pulse', 3, ((x + y) / 60 % 12) * .25) + '/>'; return o; }
  };
  var LIST = [['rain', 'Rainfall', 'rare'], ['snowfall', 'Snowfall', 'rare'], ['twinkle', 'Twinkling stars', 'rare'], ['pulsegrid', 'Pulse grid', 'rare'], ['embers', 'Embers', 'epic'], ['ripples', 'Ripples', 'epic'], ['drift', 'Bubbles', 'epic'], ['sweep', 'Light sweep', 'epic'], ['scanner', 'Scanner', 'epic'], ['matrix', 'Code rain', 'epic'], ['confetti', 'Confetti', 'legendary'], ['orbits', 'Orbits', 'legendary'], ['aurorafl', 'Aurora flow', 'legendary']];
  LIST.forEach(function (p) { I.PATTERNS.push([p[0], p[1], 99, p[2], 1]); });
  I.ANIMPAT = A;
  /* hook used by HubIcons.pattern() */
  I.animPattern = function (id, W, H) { return A[id] ? A[id](W, H) : ''; };
})(window);
