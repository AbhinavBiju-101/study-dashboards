/* Shared helpers for hub pages. */
(function (w) {
  'use strict';
  var H = w.Hub = {};
  var S = (w.HUB && w.HUB.subjects) || {};

  H.subjects = S;
  H.esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  /* render a list with a "Semester N" divider wherever the semester changes (only when more than one semester exists) */
  H.withSem = function (items, semOf, render) {
    var seen = {}, n = 0; items.forEach(function (x) { var k = semOf(x) || 1; if (!seen[k]) { seen[k] = 1; n++; } });
    var cur = 0; return items.map(function (x) { var k = semOf(x) || 1, h = ''; if (n > 1 && k !== cur) { cur = k; h = '<div class="sem-sep sem-in"><span>Semester ' + k + '</span></div>'; } return h + render(x); }).join('');
  };
  H.semOfSlug = function (slug) { return S[slug] && S[slug].sem || 1; };
  H.pct = function (c, n) { return n ? Math.round(100 * c / n) : 0; };
  H.cls = function (p) { return p >= 75 ? '' : p >= 50 ? 'warn' : 'bad'; };
  H.name = function (slug) { return slug === 'mixed' ? 'Mixed quiz' : (S[slug] ? S[slug].title : slug); };
  H.accent = function (slug) { return S[slug] ? S[slug].accent : '#5f6b63'; };
  H.fmtTime = function (s) {
    s = Math.round(s || 0);
    if (s < 60) return s + 's';
    var m = Math.floor(s / 60), r = s % 60;
    return m < 60 ? m + 'm ' + (r < 10 ? '0' : '') + r + 's' : Math.floor(m / 60) + 'h ' + (m % 60) + 'm';
  };
  H.ago = function (ts) {
    var s = (Date.now() - ts) / 1000;
    if (s < 60) return 'just now';
    if (s < 3600) return Math.floor(s / 60) + ' min ago';
    if (s < 86400) return Math.floor(s / 3600) + ' h ago';
    var d = Math.floor(s / 86400);
    return d === 1 ? 'yesterday' : d < 30 ? d + ' days ago' : new Date(ts).toLocaleDateString();
  };
  H.bar = function (label, right, p, extra) {
    return '<div class="bar-row"><div class="bar-label"><span>' + label + '</span><span>' + right + '</span></div>' +
      '<div class="bar-track"><div class="bar-fill ' + H.cls(p) + '" style="width:' + p + '%"></div></div>' + (extra || '') + '</div>';
  };

})(window);
