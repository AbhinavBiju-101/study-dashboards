/* Reading progress per subject: how many notes pages you finished (2+ active minutes and 80% scrolled), from social_page_reads.
 * Put <div data-rp data-slug="evs" data-units="12" data-word="weeks"></div> anywhere; this script fills it in. Signed-out visitors get a hint. */
(function (w) {
  'use strict';
  var cache = null;
  function rows() {
    if (cache) return cache;
    var tm = new Promise(function (r) { setTimeout(function () { r(null); }, 3500); });
    var q = w.HubAuth && w.HubSocial ? Promise.resolve(w.HubAuth.init && w.HubAuth.init()).then(function () { return w.HubSocial.rpc('social_page_reads', {}); }).catch(function () { return null; }) : Promise.resolve(null);
    return (cache = Promise.race([q, tm]));
  }
  function fill(root) {
    var els = [].slice.call((root || document).querySelectorAll('[data-rp]')); if (!els.length) return Promise.resolve();
    return rows().then(function (rs) {
      var tot = { d: 0, n: 0 };
      els.forEach(function (el) {
        var slug = el.dataset.slug, n = +el.dataset.units || 0, word = (el.dataset.word || 'pages').replace(/s$/, ''), d = 0, s = 0;
        if (!n) { el.hidden = true; return; }
        if (!rs) { el.innerHTML = '<div class="rp-t muted">📖 Sign in to track reading progress</div>'; return; }
        rs.forEach(function (r) { if (String(r.page).indexOf(slug + ':') === 0) { if (r.done) d++; else if (r.secs > 0) s++; } });
        d = Math.min(d, n); s = Math.min(s, n - d); tot.d += d; tot.n += n;
        el.innerHTML = '<div class="rp-t"><span>📖 ' + d + ' / ' + n + ' ' + word + (n === 1 ? '' : 's') + ' read' + (s ? ' · ' + s + ' started' : '') + '</span><b>' + Math.round(100 * d / n) + '%</b></div>' +
          '<div class="rp-bar" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="' + Math.round(100 * d / n) + '"><i class="rp-d" style="width:' + (100 * d / n) + '%"></i><i class="rp-s" style="width:' + (100 * s / n) + '%"></i></div>';
      });
      var t = document.getElementById('rp-total'); if (t && rs && tot.n) t.textContent = '📖 ' + tot.d + ' of ' + tot.n + ' notes pages read across all subjects';
    });
  }
  w.HubReadProg = { fill: fill, rows: rows };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { fill(); }); else fill();
})(window);
