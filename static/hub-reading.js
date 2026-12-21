/* HubReading: remembers where you stopped reading and offers to continue.
 *
 *   data-mode="track"  (on a notes page)      saves your position every minute while the page is visible (and when you leave it)
 *   data-mode="popup"  (hub home, a dashboard's front page)  asks "Continue reading ...?" with Continue / Not now
 *
 * Kept in this browser; when signed in it is also stored in Supabase so another device can offer to continue too. */
(function (w) {
  'use strict';
  if (w.HubReading && !document.currentScript) return;
  var me = document.currentScript, D = (me && me.dataset) || {};
  var KEY = 'hub.reading.v1', EVERY = 60000;

  function read() { try { var d = JSON.parse(localStorage.getItem(KEY) || 'null'); if (d && typeof d === 'object') { d.bySlug = d.bySlug || {}; return d; } } catch (e) {} return { last: null, bySlug: {} }; }
  function write(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} }
  function merge(a, b) {            // newest position wins, per subject and overall
    var out = { last: a.last, bySlug: {} }, k;
    if (b.last && (!out.last || b.last.ts > out.last.ts)) out.last = b.last;
    [a.bySlug, b.bySlug].forEach(function (m) { for (k in m) if (!out.bySlug[k] || m[k].ts > out.bySlug[k].ts) out.bySlug[k] = m[k]; });
    return out;
  }
  function ago(ts) {
    var s = (Date.now() - ts) / 1000;
    if (s < 90) return 'just now'; if (s < 3600) return Math.round(s / 60) + ' min ago'; if (s < 86400) return Math.round(s / 3600) + ' h ago';
    var d = Math.round(s / 86400); return d === 1 ? 'yesterday' : d + ' days ago';
  }

  /* ---- cloud ---- */
  function cloudGet() {
    if (!w.HubAuth) return Promise.resolve(null);
    return w.HubAuth.getClient().then(function (c) {
      if (!c) return null;
      return c.sb.from('reading_position').select('data').maybeSingle().then(function (r) { return r.error ? null : (r.data && r.data.data) || null; });
    }).catch(function () { return null; });
  }
  function cloudPut(d) {
    if (!w.HubAuth) return;
    w.HubAuth.getClient().then(function (c) {
      if (!c) return;
      return c.sb.from('reading_position').upsert({ user_id: c.user.id, data: d, updated_at: new Date().toISOString() }, { onConflict: 'user_id' });
    }).catch(function () {});
  }

  /* ---- tracking ---- */
  function scrollPct() { var h = document.documentElement.scrollHeight - innerHeight; return h > 0 ? Math.min(1, Math.max(0, scrollY / h)) : 0; }
  function sectionNow() {
    var hs = document.querySelectorAll('h2[id],h3[id],h4[id]'), f = null;
    for (var i = 0; i < hs.length; i++) { if (hs[i].getBoundingClientRect().top <= 140) f = hs[i]; else break; }
    return f ? { id: f.id, title: f.textContent.replace(/\s+/g, ' ').trim().slice(0, 90) } : { id: '', title: '' };
  }
  var lastSaved = -1;
  function save(force) {
    var pct = scrollPct();
    if (!force && Math.abs(pct - lastSaved) < 0.005) return;
    if (scrollY < 200 && !force) return;             // still at the top: nothing worth resuming
    lastSaved = pct;
    var h1 = document.querySelector('h1'), sec = sectionNow();
    var pos = { slug: D.slug, url: location.pathname, view: location.pathname.indexOf('/c/') === 0 ? 'reader' : 'orig',
      title: (h1 ? h1.textContent : document.title).replace(/\s+/g, ' ').trim().slice(0, 120), secId: sec.id, secTitle: sec.title, pct: pct, ts: Date.now() };
    var d = read(); d.last = pos; d.bySlug[D.slug] = pos; write(d); cloudPut(d);
  }
  /* ---- active reading time: counts only while the tab is visible and focused, you interacted in the last 90 s,
   *      and the page has been scrolled (or navigated by keyboard) in the last 3 minutes. Signed-in users earn 3 XP per 2 active minutes. ---- */
  var act = { last: 0, moved: 0, secs: 0, sent: 0, busy: false, pill: null, fade: 0, pct: 0 };
  function pageKey() { var m = location.pathname.match(/^\/c\/([a-z0-9]+)\/(\d+)/) || location.pathname.match(/^\/([a-z0-9]+)\/(?:week|module)\/(\d+)/); return m ? m[1] + ':' + m[2] : null; }
  function mark(e) {
    var t = Date.now(); act.last = t;
    var k = e && e.type === 'keydown' ? e.key : '';
    if (e && e.type === 'scroll') { var sp = scrollPct(); if (sp > act.pct) act.pct = sp; }
    if (!e || e.type === 'scroll' || e.type === 'wheel' || e.type === 'touchmove' || (k && /^(ArrowDown|ArrowUp|PageDown|PageUp|Home|End| )$/.test(k))) act.moved = t;
  }
  function pill(r) {
    if (!r) return;
    if (!act.pill) {
      act.pill = document.createElement('div'); act.pill.setAttribute('role', 'status');
      act.pill.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:2147483000;background:rgba(28,36,32,.88);color:#fff;border-radius:999px;padding:6px 12px;font:600 12px system-ui,-apple-system,sans-serif;pointer-events:none;transition:opacity .4s;opacity:0';
      document.body.appendChild(act.pill);
    }
    var m = Math.floor(r.secs / 60);
    act.pill.textContent = '📖 ' + m + ' min read today · +' + r.xp + ' XP';
    act.pill.style.opacity = '1'; clearTimeout(act.fade); act.fade = setTimeout(function () { act.pill.style.opacity = '0'; }, 5000);
  }
  function flush(final) {
    var delta = act.secs - act.sent;
    if (delta < (final ? 5 : 30) || act.busy || !w.HubAuth) return;
    act.busy = true; var send = Math.min(delta, 120);
    w.HubAuth.getClient().then(function (c) {
      if (!c) { act.sent = act.secs; return; }                         // not signed in: nothing to claim
      return c.sb.rpc('social_read_ping', { p_secs: send, p_slug: D.slug || null, p_page: pageKey(), p_pct: Math.max(act.pct, scrollPct()) }).then(function (r) { if (!r.error) { act.sent += send; pill(r.data); } });
    }).catch(function () {}).then(function () { act.busy = false; });
  }
  function trackActive() {
    ['scroll', 'wheel', 'touchmove', 'keydown', 'pointerdown', 'mousemove'].forEach(function (n) { w.addEventListener(n, mark, { passive: true, capture: true }); });
    setInterval(function () {
      var t = Date.now();
      if (document.visibilityState === 'visible' && document.hasFocus() && t - act.last < 90000 && t - act.moved < 180000) act.secs += 5;
      if (act.secs >= 90 && Math.max(act.pct, scrollPct()) >= 0.9 && !act.doneFired && pageKey()) {
        act.doneFired = true;
        try { document.dispatchEvent(new CustomEvent('hub:pagedone', { detail: { page: pageKey(), slug: D.slug || null, secs: act.secs } })); } catch (e) {}
      }
    }, 5000);
    setInterval(function () { flush(false); }, 60000);
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') flush(true); });
    w.addEventListener('pagehide', function () { flush(true); });
  }
  function track() {
    trackActive();
    setInterval(function () { if (document.visibilityState === 'visible') save(false); }, EVERY);
    document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') save(false); });
    w.addEventListener('pagehide', function () { save(false); });
    resume();
  }
  function resume() {                                // ?resume=1 comes from the "Continue" button
    var q = new URLSearchParams(location.search); if (!q.get('resume')) return;
    var d = read(), pos = d.bySlug[D.slug] || d.last;
    function go() {
      if (pos) {
        var sameView = pos.view === (location.pathname.indexOf('/c/') === 0 ? 'reader' : 'orig'), el = pos.secId && document.getElementById(pos.secId);
        if (sameView || !el) scrollTo(0, pos.pct * (document.documentElement.scrollHeight - innerHeight)); else el.scrollIntoView();
      }
      try { var u = new URL(location.href); u.searchParams.delete('resume'); history.replaceState(null, '', u.pathname + (u.search || '') + u.hash); } catch (e) {}
    }
    if (document.readyState === 'complete') setTimeout(go, 150); else w.addEventListener('load', function () { setTimeout(go, 150); });
  }

  /* ---- popup ---- */
  function popup() {
    var dk = 'hub.cr.no.' + (D.slug || 'all');
    try { if (sessionStorage.getItem(dk)) return; } catch (e) {}
    var local = read();
    var cloud = new Promise(function (res) { var t = setTimeout(function () { res(null); }, 1800); cloudGet().then(function (c) { clearTimeout(t); res(c); }); });
    if (w.HubAuth) w.HubAuth.init();
    cloud.then(function (c) {
      var d = c ? merge(local, c) : local; if (c) write(d);
      var pos = D.slug ? d.bySlug[D.slug] : d.last;
      if (!pos || !pos.url || pos.pct > 0.97 || Date.now() - pos.ts > 60 * 86400000) return;
      show(pos, dk);
    });
  }
  function show(pos, dk) {
    var subj = (w.HUB && w.HUB.subjects && w.HUB.subjects[pos.slug]) || {}, el = document.createElement('div');
    el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'Continue reading');
    el.style.cssText = 'position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:2147483100;width:min(440px,calc(100vw - 24px));box-sizing:border-box;background:#fffdf7;border:1px solid #d9d3c2;border-top:4px solid ' +
      (subj.accent || '#2f6b4f') + ';border-radius:12px;box-shadow:0 10px 34px rgba(0,0,0,.25);padding:12px 14px;font:14px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:#1c2420';
    var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
    el.innerHTML = '<div style="font-weight:700;margin-bottom:2px">Continue reading?</div><div style="color:#5b655f"><b>' + esc((subj.code ? subj.code + ' · ' : '') + pos.title) + '</b>' +
      (pos.secTitle ? '<br>' + esc(pos.secTitle) : '') + '<br><span style="font-size:12px">' + Math.round(pos.pct * 100) + '% through · ' + ago(pos.ts) + '</span></div>' +
      '<div style="display:flex;gap:8px;margin-top:10px;justify-content:flex-end"><button type="button" data-no style="border:1px solid #d9d3c2;background:#fff;border-radius:8px;padding:7px 14px;font:600 13px system-ui;cursor:pointer;color:#1c2420">Not now</button>' +
      '<button type="button" data-yes style="border:0;background:#1c2420;color:#fff;border-radius:8px;padding:7px 14px;font:600 13px system-ui;cursor:pointer">Continue</button></div>';
    el.querySelector('[data-no]').onclick = function () { try { sessionStorage.setItem(dk, '1'); } catch (e) {} el.remove(); };
    el.querySelector('[data-yes]').onclick = function () { location.href = pos.url + '?resume=1'; };
    document.body.appendChild(el);
    el.querySelector('[data-yes]').focus({ preventScroll: true });
  }

  w.HubReading = { get: read };
  function start() { if (D.mode === 'track') track(); else if (D.mode === 'popup') popup(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})(window);
