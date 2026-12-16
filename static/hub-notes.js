/* HubNotes: highlights and personal notes on any notes page, kept in this browser and, when signed in, in Supabase.
 *
 * Loaded two ways:
 *   - without data-page: only the store + sync API (used by the /notes page)
 *   - with data-page="/evs/week/1": also lets you select text on that page to highlight it and attach a note.
 *
 * A highlight is stored as a text quote (the exact words plus a little text before and after, whitespace ignored) and the section it
 * sits in, never as DOM positions, so it re-attaches after page edits and also shows up in the Common reader view of the same notes.
 */
(function (w) {
  'use strict';
  if (w.HubNotes) return;
  var me = document.currentScript, D = (me && me.dataset) || {};
  var KEY = 'hub.notes.v1', COLORS = { y: '#ffe58a', g: '#bfe8c8', b: '#bcdcf5', p: '#f6c9d9' }, ORDER = ['y', 'g', 'b', 'p'];
  var listeners = [];

  /* ---------- store ---------- */
  function read() { try { var d = JSON.parse(localStorage.getItem(KEY) || 'null'); if (d && Array.isArray(d.items)) return d; } catch (e) {} return { items: [] }; }
  function write(d) { try { localStorage.setItem(KEY, JSON.stringify(d)); return true; } catch (e) { return false; } }
  function emit() { listeners.forEach(function (f) { try { f(); } catch (e) {} }); document.dispatchEvent(new CustomEvent('hubnotes-changed')); }
  function all() { return read().items.filter(function (x) { return !x.del; }); }
  function forPage(p) { return all().filter(function (x) { return x.page === p; }); }
  function get(id) { return read().items.filter(function (x) { return x.id === id && !x.del; })[0] || null; }
  function upsert(it) {
    var d = read(), i = -1; d.items.forEach(function (x, k) { if (x.id === it.id) i = k; });
    it.upd = Date.now(); if (i < 0) d.items.push(it); else d.items[i] = it;
    write(d); emit(); schedulePush(); return it;
  }
  function remove(id) {
    var d = read(); d.items = d.items.map(function (x) { return x.id === id ? { id: x.id, page: x.page, del: true, upd: Date.now() } : x; });   // tombstone: drops the text, keeps the deletion syncable
    write(d); emit(); schedulePush();
  }

  /* ---------- cloud sync (last write wins per highlight) ---------- */
  var pushT = null, syncedFor = null;
  function schedulePush() { clearTimeout(pushT); pushT = setTimeout(function () { sync(); }, 1500); }
  function sync() {
    if (!w.HubAuth) return Promise.resolve(0);
    return w.HubAuth.getClient().then(function (c) {
      if (!c) return 0;
      return c.sb.from('highlights').select('id,data').limit(5000).then(function (r) {
        if (r.error) throw r.error;
        var d = read(), byId = {}, rUpd = {}, changed = 0;
        d.items.forEach(function (x) { byId[x.id] = x; });
        (r.data || []).forEach(function (row) {
          var rd = row.data || {}; rd.id = row.id; rUpd[row.id] = rd.upd || 0;
          var l = byId[row.id];
          if (!l || (rd.upd || 0) > (l.upd || 0)) { byId[row.id] = rd; changed++; }
        });
        d.items = Object.keys(byId).map(function (k) { return byId[k]; });
        var up = d.items.filter(function (x) { return !(x.id in rUpd) || (x.upd || 0) > rUpd[x.id]; }).map(function (x) {
          return { id: x.id, page: x.page, data: x, deleted: !!x.del, updated_at: new Date(x.upd || Date.now()).toISOString() };
        });
        var done = up.length ? c.sb.from('highlights').upsert(up, { onConflict: 'user_id,id' }) : Promise.resolve({});
        return done.then(function (u) { if (u && u.error) throw u.error; if (changed) { write(d); emit(); } return changed; });
      });
    }).catch(function () { return 0; });
  }
  function startSync() {
    if (!w.HubAuth) return;
    function once(s) { var id = s && s.user && s.user.id; if (id && id !== syncedFor) { syncedFor = id; sync(); } }
    document.addEventListener('hubauth', function (e) { once(e.detail); });
    w.HubAuth.init().then(function () { once(w.HubAuth.state()); });
  }

  function uid() { return Date.now().toString(36) + Math.random().toString(36).slice(2, 8); }
  w.HubNotes = { all: all, forPage: forPage, get: get, upsert: upsert, remove: remove, sync: sync, COLORS: COLORS, onchange: function (f) { listeners.push(f); }, id: uid };
  startSync();
  if (!D.page) return;

  /* ---------- page behaviour ---------- */
  var PAGE = D.page, SLUG = D.slug || (PAGE.split('/')[1] || '');
  var SKIP = 'script,style,svg,math,.katex,textarea,input,select,button,nav,header,footer,.hl-ui,#hub-home-pill,#hs-ov,#hs-fab,[data-nohl]';
  var root = null, bar, pop, curId = null, pendingRange = null, selT = null, badge;

  function css() {
    var st = document.createElement('style');
    st.textContent = 'mark.hl{color:inherit;border-radius:2px;padding:0;cursor:pointer}' +
      Object.keys(COLORS).map(function (k) { return 'mark.hl-' + k + '{background:' + COLORS[k] + '}'; }).join('') +
      'mark.hl.has-note{box-shadow:inset 0 -2px 0 rgba(60,50,20,.45)}' +
      'mark.hl.hl-pulse{animation:hlp 1.2s ease 2}@keyframes hlp{50%{outline:3px solid rgba(214,150,30,.75);outline-offset:2px}}' +
      '.hl-ui{position:fixed;z-index:2147483200;font:14px/1.35 system-ui,-apple-system,"Segoe UI",sans-serif;color:#1c2420}' +
      '#hl-bar{-webkit-user-select:none;user-select:none;-webkit-touch-action:manipulation;touch-action:manipulation;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;display:none;gap:6px;align-items:center;padding:6px 8px;background:#1c2420;border-radius:10px;box-shadow:0 6px 20px rgba(0,0,0,.3)}' +
      '#hl-bar button{width:24px;height:24px;border-radius:50%;border:2px solid #fff;cursor:pointer;padding:0}' +
      '@media (pointer:coarse){#hl-bar{gap:9px;padding:8px 12px;border-radius:14px}#hl-bar button{width:40px;height:40px}#hl-bar .note{height:40px;font-size:14px;padding:0 14px}}' +
      '#hl-bar .note{width:auto;height:24px;border-radius:7px;border:0;background:#fff;color:#1c2420;font:600 12px system-ui;padding:0 9px}' +
      '#hl-pop{display:none;width:min(320px,calc(100vw - 20px));background:#fffdf7;border:1px solid #d9d3c2;border-radius:12px;box-shadow:0 10px 34px rgba(0,0,0,.28);padding:10px}' +
      '#hl-pop .q{font-size:12px;color:#6b756f;border-left:3px solid var(--hc,#ffe58a);padding-left:8px;max-height:3.9em;overflow:hidden;margin-bottom:8px}' +
      '#hl-pop textarea{width:100%;box-sizing:border-box;min-height:84px;resize:vertical;font:14px/1.4 inherit;border:1px solid #d9d3c2;border-radius:8px;padding:8px;background:#fff;color:inherit}' +
      '#hl-pop .row{display:flex;gap:6px;align-items:center;margin-top:8px}#hl-pop .row .sp{flex:1}' +
      '#hl-pop .c{width:20px;height:20px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px #d9d3c2;cursor:pointer;padding:0}' +
      '#hl-pop .c.on{box-shadow:0 0 0 2px #1c2420}' +
      '#hl-pop .b{border:1px solid #d9d3c2;background:#fff;border-radius:7px;padding:5px 10px;font:600 12px system-ui;cursor:pointer;color:#1c2420}' +
      '#hl-pop .b.del{color:#a4352f}#hl-pop .b.pri{background:#1c2420;color:#fff;border-color:#1c2420}' +
      '#hl-badge{display:none;right:12px;bottom:12px;padding:7px 12px;border-radius:999px;background:#fff;border:1px solid #d9d3c2;box-shadow:0 2px 8px rgba(0,0,0,.15);font:600 12px/1 system-ui;text-decoration:none;color:#1c2420}';
    document.head.appendChild(st);
  }

  function findRoot() {
    if (D.root) { var r = document.querySelector(D.root); if (r) return r; }
    return document.querySelector('main') || document.querySelector('article') || document.body;
  }

  /* text index with whitespace removed, so quotes match across the original page and the Common reader */
  function buildIndex() {
    var nodes = [], chars = [], nid = [], off = [];
    var tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: function (n) { var p = n.parentElement; return !p || p.closest(SKIP) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } });
    var n;
    while ((n = tw.nextNode())) {
      var s = n.data, ni = nodes.length; nodes.push(n);
      for (var i = 0; i < s.length; i++) { var c = s.charCodeAt(i); if (c === 32 || c === 10 || c === 9 || c === 13 || c === 160 || c === 0x200b) continue; chars.push(s[i]); nid.push(ni); off.push(i); }
    }
    return { nodes: nodes, text: chars.join(''), nid: nid, off: off };
  }
  var sq = function (s) { return String(s || '').replace(/[\s ​]+/g, ''); };
  function common(a, b, fromEnd) { var n = 0, m = Math.min(a.length, b.length); while (n < m && (fromEnd ? a[a.length - 1 - n] === b[b.length - 1 - n] : a[n] === b[n])) n++; return n; }

  function locate(ix, it) {
    var q = sq(it.exact); if (!q) return -1;
    var pre = sq(it.prefix), suf = sq(it.suffix), best = -1, bs = -1, pos = ix.text.indexOf(q);
    while (pos >= 0) {
      var s = common(ix.text.slice(Math.max(0, pos - pre.length), pos), pre, true) + common(ix.text.slice(pos + q.length, pos + q.length + suf.length), suf, false);
      if (s > bs) { bs = s; best = pos; }
      pos = ix.text.indexOf(q, pos + 1);
    }
    return best;
  }

  function wrap(ix, a, b, it) {
    var segs = [], cur = null;
    for (var k = a; k < b; k++) {
      var ni = ix.nid[k];
      if (!cur || cur.ni !== ni) { cur = { ni: ni, from: ix.off[k], to: ix.off[k] + 1 }; segs.push(cur); } else cur.to = ix.off[k] + 1;
    }
    for (var j = segs.length - 1; j >= 0; j--) {
      var sg = segs[j], r = document.createRange(), m = document.createElement('mark');
      r.setStart(ix.nodes[sg.ni], sg.from); r.setEnd(ix.nodes[sg.ni], sg.to);
      m.className = 'hl hl-' + it.color + (it.note ? ' has-note' : ''); m.dataset.id = it.id;
      try { r.surroundContents(m); } catch (e) {}
    }
  }

  function unwrapAll() {
    [].forEach.call(root.querySelectorAll('mark.hl'), function (m) {
      var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize();
    });
  }
  function render() {
    unwrapAll();
    var items = forPage(PAGE);
    items.forEach(function (it) {
      var ix = buildIndex(), pos = locate(ix, it);
      if (pos >= 0) wrap(ix, pos, pos + sq(it.exact).length, it);
    });
    updateBadge(items.length);
  }

  /* ---------- create from selection ---------- */
  function headingBefore(node) {
    var hs = root.querySelectorAll('h1,h2,h3,h4'), found = null;
    for (var i = 0; i < hs.length; i++) { if (hs[i].compareDocumentPosition(node) & Node.DOCUMENT_POSITION_FOLLOWING) found = hs[i]; else break; }
    return found;
  }
  function fromRange(r) {
    var ix = buildIndex(), a = -1, b = -1, shown = [];
    var seen = {};
    ix.nodes.forEach(function (n, ni) {
      if (!r.intersectsNode(n)) return;
      var from = n === r.startContainer ? r.startOffset : 0, to = n === r.endContainer ? r.endOffset : n.length;
      if (to <= from) return;
      shown.push(n.data.slice(from, to));
      seen[ni] = [from, to];
    });
    for (var k = 0; k < ix.nid.length; k++) {
      var s = seen[ix.nid[k]]; if (!s) continue;
      if (ix.off[k] >= s[0] && ix.off[k] < s[1]) { if (a < 0) a = k; b = k + 1; }
    }
    if (a < 0 || b - a < 2) return null;
    var exact = shown.join(' ').replace(/\s+/g, ' ').trim();
    if (exact.length > 3000) return null;
    var h = headingBefore(r.startContainer.nodeType === 1 ? r.startContainer : r.startContainer.parentNode);
    return { exact: exact, prefix: ix.text.slice(Math.max(0, a - 40), a), suffix: ix.text.slice(b, b + 40), secId: h && h.id || '', secTitle: h ? h.textContent.replace(/\s+/g, ' ').trim().slice(0, 90) : '' };
  }
  function pageTitle() { var h = document.querySelector('h1'); return (h ? h.textContent : document.title).replace(/\s+/g, ' ').trim().slice(0, 120); }

  function create(color, openNote) {
    var r = pendingRange; if (!r) return;
    var q = fromRange(r); if (!q) { hideBar(); return; }
    var it = { id: uid(), page: PAGE, slug: SLUG, title: pageTitle(), exact: q.exact, prefix: q.prefix, suffix: q.suffix, secId: q.secId, secTitle: q.secTitle, color: color, note: '', ts: Date.now() };
    upsert(it);
    var s = w.getSelection(); if (s) s.removeAllRanges();
    pendingRange = null; hideBar(); render();
    if (openNote) { var m = root.querySelector('mark.hl[data-id="' + it.id + '"]'); if (m) openPop(it.id, m); }
  }

  /* ---------- UI ---------- */
  function ui() {
    css();
    bar = document.createElement('div'); bar.id = 'hl-bar'; bar.className = 'hl-ui'; bar.setAttribute('role', 'toolbar'); bar.setAttribute('aria-label', 'Highlight');
    bar.innerHTML = ORDER.map(function (k) { return '<button type="button" data-c="' + k + '" style="background:' + COLORS[k] + '" aria-label="Highlight ' + k + '"></button>'; }).join('') + '<button type="button" class="note" data-note="1">✎ Note</button>';
    pop = document.createElement('div'); pop.id = 'hl-pop'; pop.className = 'hl-ui';
    pop.innerHTML = '<div class="q"></div><textarea placeholder="Add a note (optional)…" aria-label="Note"></textarea><div class="row">' +
      ORDER.map(function (k) { return '<button type="button" class="c" data-c="' + k + '" style="background:' + COLORS[k] + '" aria-label="Colour ' + k + '"></button>'; }).join('') +
      '<span class="sp"></span><button type="button" class="b del" data-del="1">Delete</button><button type="button" class="b pri" data-done="1">Done</button></div>';
    badge = document.createElement('a'); badge.id = 'hl-badge'; badge.className = 'hl-ui'; badge.href = '/notes?page=' + encodeURIComponent(PAGE);
    document.body.appendChild(bar); document.body.appendChild(pop); document.body.appendChild(badge);

    /* Android: preventDefault on touchstart swallows the click, and the native selection toolbar can collapse the selection
       before a click lands. So act on pointerup, keep the range we captured, and ignore the selection collapsing while a tap is in flight. */
    var tapUntil = 0, fired = 0;
    function fire(b) {
      if (Date.now() - fired < 400) return; fired = Date.now();
      if (b.dataset.note) create('y', true); else create(b.dataset.c, false);
    }
    bar.addEventListener('pointerdown', function (e) { tapUntil = Date.now() + 1200; if (e.pointerType !== 'touch') e.preventDefault(); });
    bar.addEventListener('mousedown', function (e) { e.preventDefault(); });
    bar.addEventListener('pointerup', function (e) { var b = e.target.closest('button'); if (b) { e.preventDefault(); fire(b); } });
    bar.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) fire(b); });
    bar.hold = function () { return Date.now() < tapUntil; };
    var ta = pop.querySelector('textarea'), saveT = null;
    function saveNote() { clearTimeout(saveT); var it = curId && get(curId); if (it && it.note !== ta.value) { it.note = ta.value; upsert(it); render(); } }
    ta.addEventListener('input', function () { clearTimeout(saveT); saveT = setTimeout(saveNote, 700); });
    pop.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      var it = curId && get(curId); if (!it) return closePop();
      if (b.dataset.del) { remove(it.id); closePop(); render(); }
      else if (b.dataset.done) { saveNote(); closePop(); }
      else if (b.dataset.c) { it.note = ta.value; it.color = b.dataset.c; upsert(it); render(); paintPop(it); }
    });
    pop._save = saveNote;
    document.addEventListener('mousedown', function (e) { if (pop.style.display === 'block' && !pop.contains(e.target) && !(e.target.closest && e.target.closest('mark.hl'))) { pop._save(); closePop(); } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { if (pop.style.display === 'block') { pop._save(); closePop(); } hideBar(); } });
    root.addEventListener('click', function (e) {
      var m = e.target.closest && e.target.closest('mark.hl'); if (!m) return;
      var s = w.getSelection(); if (s && !s.isCollapsed) return;
      e.preventDefault(); openPop(m.dataset.id, m);
    });
    document.addEventListener('selectionchange', function () { clearTimeout(selT); selT = setTimeout(check, 220); });
    w.addEventListener('scroll', function () { if (bar.style.display === 'flex') { hideBar(); clearTimeout(selT); selT = setTimeout(check, 160); } }, { passive: true });   // re-place once scrolling settles
    w.addEventListener('resize', function () { hideBar(); closePop(); });
  }

  function coarse() { try { return matchMedia('(pointer: coarse)').matches; } catch (e) { return false; } }
  function place(el, rect, gap) {
    el.style.display = el.id === 'hl-bar' ? 'flex' : 'block';
    if (el.id === 'hl-bar' && coarse()) {        /* touch: Android's own Copy / Share toolbar floats right above the selection, so dock ours to the screen edge instead */
      var lowSel = rect.bottom > innerHeight - 170;
      el.style.left = '50%'; el.style.transform = 'translateX(-50%)'; el.style.top = lowSel ? 'calc(10px + env(safe-area-inset-top))' : 'auto'; el.style.bottom = lowSel ? 'auto' : 'calc(78px + env(safe-area-inset-bottom))'; return;
    }
    if (el.id === 'hl-bar') { el.style.transform = ''; el.style.bottom = 'auto'; }
    var bw = el.offsetWidth, bh = el.offsetHeight, vw = document.documentElement.clientWidth;
    var left = Math.min(Math.max(8, rect.left + rect.width / 2 - bw / 2), vw - bw - 8);
    var top = rect.top - bh - gap; if (top < 8) top = rect.bottom + gap;
    if (top + bh > innerHeight - 8) top = Math.max(8, innerHeight - bh - 8);
    el.style.left = left + 'px'; el.style.top = top + 'px';
  }
  function check() {
    var s = w.getSelection();
    if (!s || s.isCollapsed || !s.rangeCount) { if (bar && bar.hold && bar.hold() && pendingRange) return; return hideBar(); }
    var r = s.getRangeAt(0), anc = r.commonAncestorContainer; anc = anc.nodeType === 1 ? anc : anc.parentNode;
    if (!root.contains(anc) || anc.closest('.hl-ui') || anc.closest('input,textarea')) return hideBar();
    if (!/\S/.test(r.toString())) return hideBar();
    pendingRange = r.cloneRange(); closePop();
    place(bar, r.getBoundingClientRect(), 10);
  }
  function hideBar() { if (bar) bar.style.display = 'none'; }
  function paintPop(it) {
    pop.querySelector('.q').textContent = it.exact.length > 160 ? it.exact.slice(0, 160) + '…' : it.exact;
    pop.style.setProperty('--hc', COLORS[it.color] || COLORS.y);
    [].forEach.call(pop.querySelectorAll('.c'), function (c) { c.classList.toggle('on', c.dataset.c === it.color); });
  }
  function openPop(id, anchor) {
    var it = get(id); if (!it) return;
    curId = id; hideBar(); paintPop(it);
    pop.querySelector('textarea').value = it.note || '';
    place(pop, anchor.getBoundingClientRect(), 8);
    pop.querySelector('textarea').focus({ preventScroll: true });
  }
  function closePop() { if (pop) pop.style.display = 'none'; curId = null; }
  function updateBadge(n) {
    if (!badge) return;
    badge.textContent = '✎ ' + n + ' highlight' + (n === 1 ? '' : 's') + ' on this page';
    badge.style.display = n ? 'block' : 'none';
    var fab = document.getElementById('hub-home-pill'); badge.style.right = '12px'; badge.style.bottom = '12px';
    if (fab && matchMedia('(max-width:560px)').matches) badge.style.bottom = '90px';
  }

  function deepLink() {
    var id = new URLSearchParams(location.search).get('hl'); if (!id) return;
    var m = root.querySelector('mark.hl[data-id="' + id + '"]'); if (!m) return;
    setTimeout(function () {
      m.scrollIntoView({ block: 'center' });
      [].forEach.call(root.querySelectorAll('mark.hl[data-id="' + id + '"]'), function (x) { x.classList.add('hl-pulse'); });
      try { var u = new URL(location.href); u.searchParams.delete('hl'); history.replaceState(null, '', u.pathname + (u.search || '') + u.hash); } catch (e) {}
    }, 350);
  }

  function start() {
    root = findRoot(); ui(); render(); deepLink();
    w.HubNotes.onchange(function () { if (!pop || curId === null || pop.style.display !== 'block') render(); });   // changes from sync
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  w.addEventListener('load', function () { render(); deepLink(); });   // KaTeX / late content can change the text; anchor again
})(window);
