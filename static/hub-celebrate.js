/* Announcements: tier ups, league promotions and titles, each with the rewards they unlock (gear, card patterns).
   It compares every fresh profile snapshot with the last one this browser saw for that account (localStorage), so it works
   no matter where the XP came from (quiz, duel, chest, reading). The very first snapshot is only stored, never announced. */
(function (w) {
  var S = w.HubSocial, I = w.HubIcons; if (!S || !I) return;
  var Q = [], showing = false, E = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var LG = { day: 'daily', week: 'weekly', month: 'monthly' };
  function key(u) { return 'hub.cel.' + u; }
  function load(u) { try { return JSON.parse(localStorage.getItem(key(u)) || 'null'); } catch (e) { return null; } }
  function save(u, v) { try { localStorage.setItem(key(u), JSON.stringify(v)); } catch (e) {} }
  function snap(m) {
    var L = S.level(m.xp || 0, m.cls), T = m.tiers || {};
    return { cls: m.cls || null, tier: L.tier, level: L.level, lg: { day: T.day || 0, week: T.week || 0, month: T.month || 0 }, titles: (m.titles || []).map(function (t) { return t.k; }) };
  }
  function gearFor(cls, filter) { return w.HubCos ? w.HubCos.LIST.filter(function (c) { return c.cls === cls && filter(c.req || ''); }) : []; }
  function check(m) {
    if (!m || !m.username) return;
    try { if (navigator.webdriver && !localStorage.getItem('hub.cel.test')) return; } catch (e) {}      /* automated browsers: stay quiet unless a test opts in */
    var prev = load(m.username), cur = snap(m); save(m.username, cur);
    if (!prev) return;
    var out = [];
    if (cur.cls && prev.cls === cur.cls && cur.tier > prev.tier) {
      var gear = gearFor(cur.cls, function (r) { if (r.indexOf('tier:') !== 0) return false; var n = +r.slice(5); return n > prev.tier && n <= cur.tier; });
      var pats = (I.PATTERNS || []).filter(function (p) { return p[2] > prev.tier && p[2] <= cur.tier; });
      out.push({ t: 'tier', cls: cur.cls, tier: cur.tier, gear: gear, pats: pats, level: cur.level });
    }
    ['day', 'week', 'month'].forEach(function (k) { if (cur.lg[k] > prev.lg[k]) out.push({ t: 'league', k: k, tier: cur.lg[k] }); });
    cur.titles.forEach(function (k) {
      if (prev.titles.indexOf(k) >= 0 || !S.ACH[k]) return;
      out.push({ t: 'title', k: k, gear: m.cls ? gearFor(m.cls, function (r) { return r === 'title:' + k; }) : [] });
    });
    if (out.length) { Q = Q.concat(out); pump(); }
  }
  function pump() {
    if (showing || !Q.length) return;
    if (w.HubCelebrateHold || document.hidden) { setTimeout(pump, 2500); return; }
    showing = true; render(Q.shift());
  }
  function gearCard(c, cls, tier, n) {
    var prev = w.HubChars ? w.HubChars.svg(cls, tier, 'idle', { size: 84, id: 'cg' + n + c.id, cos: [c.id] }) : '';
    var R = S.RARITY[c.rarity] || S.RARITY.common;
    return '<div class="cel-gear"><div class="cel-gp">' + prev + '</div><b>' + E(c.name) + '</b><span style="color:' + R[1] + '">' + R[0] + ' · ' + E(c.slot) + '</span></div>';
  }
  var n = 0;
  function render(p) {
    n++; var bg, title, sub, art = '', extra = '';
    if (p.t === 'tier') {
      var C = I.CLASSES[I.key(p.cls)], T = I.tierInfo(p.cls, p.tier); bg = C.c;
      title = 'Tier up!'; sub = 'You reached <b>' + E(T.name) + '</b> (Tier ' + (p.tier + 1) + ', level ' + p.level + ')';
      art = '<div class="cel-art">' + I.tier(p.cls, p.tier, 96) + (w.HubChars ? '<div class="cel-char">' + w.HubChars.svg(p.cls, p.tier, 'win', { size: 150, id: 'celc' + n }) + '</div>' : '') + '</div>';
      if (p.gear.length || p.pats.length) extra = '<h4>Unlocked</h4><div class="cel-grid">' + p.gear.map(function (c) { return gearCard(c, p.cls, p.tier, n); }).join('') +
        p.pats.map(function (x) { return '<div class="cel-gear"><div class="cel-gp">' + I.patternSwatch(x[0], p.cls, 84) + '</div><b>' + E(x[1]) + '</b><span>Profile card pattern</span></div>'; }).join('') + '</div><p class="cel-tip">Equip gear on the Friends page → Profile → Gear.</p>';
    } else if (p.t === 'league') {
      var L = I.LEAGUES[p.tier]; bg = L.c; title = 'Promoted!'; sub = 'You moved up to <b>' + E(L.n) + '</b> in the ' + LG[p.k] + ' league';
      art = '<div class="cel-art">' + I.league(p.tier, 110) + '</div>';
      if (p.tier === 6) extra = '<p class="cel-tip">You found the hidden league. Unlocked: the <b>Crystal</b> card pattern, the <b>Mythic crystal</b> chat background and the <b>Mythic</b> chat colour (Friends → Settings).</p>';
    } else {
      var A = S.ACH[p.k]; bg = '#7a4fc0'; title = 'Title unlocked!'; sub = '<b>' + E(A[0]) + '</b><br><span class="muted">' + E(A[1]) + '</span>';
      art = '<div class="cel-art">' + I.title(p.k, 96) + '</div>';
      if (p.gear.length) { var cls = (S.cached && S.cached() || {}).cls; extra = '<h4>Unlocked with it</h4><div class="cel-grid">' + p.gear.map(function (c) { return gearCard(c, c.cls, 0, n); }).join('') + '</div>'; }
    }
    var d = document.createElement('div'); d.className = 'cel-ov'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true'); d.setAttribute('aria-label', title);
    var conf = ''; for (var i = 0; i < 26; i++) conf += '<i style="left:' + Math.round(Math.random() * 100) + '%;animation-delay:' + (Math.random() * 1.2).toFixed(2) + 's;background:' + ['#ffd54a', '#ff7a59', '#4fc3f7', '#9be564', '#d58cff'][i % 5] + '"></i>';
    d.innerHTML = '<div class="cel-conf" aria-hidden="true">' + conf + '</div><div class="cel-card" style="--cc:' + bg + '"><div class="cel-head"><h3>' + title + '</h3><p>' + sub + '</p></div>' + art + extra +
      '<button type="button" class="cel-go">' + (Q.length ? 'Next ›' : 'Awesome!') + '</button></div>';
    document.body.appendChild(d);
    var go = d.querySelector('.cel-go'); go.focus();
    function close() { d.remove(); document.removeEventListener('keydown', key2); showing = false; setTimeout(pump, 250); }
    function key2(e) { if (e.key === 'Escape' || e.key === 'Enter') { e.preventDefault(); close(); } }
    go.onclick = close; d.addEventListener('click', function (e) { if (e.target === d) close(); }); document.addEventListener('keydown', key2);
  }
  w.HubCelebrate = { check: check, _q: Q };
  var m0 = S.cached ? S.cached() : null; if (m0) check(m0);
})(window);
