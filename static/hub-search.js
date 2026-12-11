/* HubSearch: press "/" (or Ctrl/Cmd+K) on ANY page, hub or dashboard, to search every subject's notes, your own highlights,
 * and jump anywhere.  Enter opens the selected result, which can be in a different dashboard.  Esc closes.
 * Light and dependency-free; injected into every dashboard page by the hub. */
(function (w) {
  'use strict';
  if (w.HubSearch) return;
  var ov, input, list, hint, items = [], sel = -1, subjects = null, timer, ctl, lastQ = '', open = false;

  var CSS = '#hs-ov{position:fixed;inset:0;z-index:2147483600;background:rgba(28,36,32,.42);display:none;align-items:flex-start;justify-content:center;padding:9vh 12px 12px;font:15px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:#1c2420}' +
    '#hs-ov.on{display:flex}' +
    '#hs-box{width:min(680px,100%);max-height:80vh;display:flex;flex-direction:column;background:#fffdf7;border:1px solid #d9d3c2;border-radius:14px;box-shadow:0 18px 60px rgba(0,0,0,.3);overflow:hidden}' +
    '#hs-top{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid #e6e1d3}' +
    '#hs-top svg{flex:none;opacity:.55}' +
    '#hs-in{flex:1;min-width:0;border:0;outline:0;background:transparent;font:inherit;font-size:17px;color:inherit}' +
    '#hs-esc{flex:none;font:600 11px system-ui;color:#6b756f;border:1px solid #d9d3c2;border-radius:6px;padding:2px 6px;background:#f4efe0}' +
    '#hs-list{overflow:auto;padding:6px}' +
    '.hs-sec{font:700 11px system-ui;letter-spacing:.08em;text-transform:uppercase;color:#8a8f89;padding:10px 10px 4px}' +
    '.hs-it{display:flex;gap:10px;align-items:flex-start;padding:9px 10px;border-radius:9px;text-decoration:none;color:inherit;cursor:pointer}' +
    '.hs-it.on{background:#efe9d6}' +
    '.hs-tag{flex:none;margin-top:2px;font:700 10.5px system-ui;letter-spacing:.04em;padding:3px 7px;border-radius:5px;color:#fff;background:var(--c,#5f6b63);white-space:nowrap}' +
    '.hs-main{min-width:0;flex:1}.hs-h{font-weight:650;overflow-wrap:anywhere}.hs-s{font-size:13px;color:#5b655f;margin-top:2px;overflow-wrap:anywhere}' +
    '.hs-s mark,.hs-h mark{background:#ffe58a;color:inherit;border-radius:2px;padding:0 1px}' +
    '.hs-p{font-size:12px;color:#8a8f89;margin-top:2px}' +
    '#hs-foot{display:flex;gap:14px;flex-wrap:wrap;padding:8px 14px;border-top:1px solid #e6e1d3;font-size:12px;color:#6b756f;background:#faf6ea}' +
    '#hs-foot kbd{font:600 11px system-ui;border:1px solid #d9d3c2;border-radius:4px;padding:1px 5px;background:#fff}' +
    '#hs-fab{position:fixed;left:12px;bottom:52px;z-index:2147482999;display:flex;align-items:center;gap:6px;padding:7px 12px;border-radius:999px;background:#fff;color:#1c2420;border:1px solid #d9d3c2;font:600 12px/1 system-ui,sans-serif;cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.15)}' +
    '#hs-fab kbd{font:600 10px system-ui;border:1px solid #d9d3c2;border-radius:4px;padding:1px 4px;background:#f4efe0}' +
    '@media(max-width:560px){#hs-ov{padding-top:4vh}#hs-foot .k{display:none}}';

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function typing(t) { return t && (/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName) || t.isContentEditable); }

  function getSubjects() {
    if (subjects) return Promise.resolve(subjects);
    if (w.HUB && w.HUB.subjects) { subjects = w.HUB.subjects; return Promise.resolve(subjects); }
    return fetch('/api/subjects.json').then(function (r) { return r.json(); }).then(function (j) { subjects = j; return j; }).catch(function () { subjects = {}; return subjects; });
  }
  function localNotes() { try { var d = JSON.parse(localStorage.getItem('hub.notes.v1') || 'null'); return d && d.items ? d.items.filter(function (x) { return !x.del; }) : []; } catch (e) { return []; } }
  function lastRead() { try { var d = JSON.parse(localStorage.getItem('hub.reading.v1') || 'null'); return d && d.last; } catch (e) { return null; } }

  function style() { if (document.getElementById('hs-css')) return; var st = document.createElement('style'); st.id = 'hs-css'; st.textContent = CSS; document.head.appendChild(st); }
  function mountFab() {
    if (!document.getElementById('hub-home-pill') || document.getElementById('hs-fab')) return;   // dashboards only; hub pages have a search box
    style();
    var fab = document.createElement('button'); fab.id = 'hs-fab'; fab.type = 'button'; fab.setAttribute('aria-label', 'Search all notes');
    fab.innerHTML = '<span aria-hidden="true">&#128269;</span> Search <kbd>/</kbd>'; fab.onclick = show;
    document.body.appendChild(fab);
  }

  function build() {
    style();
    ov = document.createElement('div'); ov.id = 'hs-ov'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Search all notes');
    ov.innerHTML = '<div id="hs-box"><div id="hs-top"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>' +
      '<input id="hs-in" type="text" autocomplete="off" spellcheck="false" placeholder="Search notes in every subject, or jump to a page…" aria-label="Search"><span id="hs-esc">Esc</span></div>' +
      '<div id="hs-list" role="listbox"></div><div id="hs-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> move</span><span><kbd>Enter</kbd> open</span><span class="k"><kbd>Ctrl</kbd>+<kbd>Enter</kbd> all results</span><span><kbd>Esc</kbd> close</span></div></div>';
    document.body.appendChild(ov);
    input = ov.querySelector('#hs-in'); list = ov.querySelector('#hs-list');
    ov.addEventListener('mousedown', function (e) { if (e.target === ov) close(); });
    ov.querySelector('#hs-esc').onclick = close;
    input.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 130); });
    // keep quiz shortcuts (1-4, Backspace...) from firing while typing here
    ov.addEventListener('keydown', function (e) {
      e.stopPropagation();
      if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        if (e.ctrlKey || e.metaKey || sel < 0 || !items[sel]) { if (input.value.trim()) go('/search?q=' + encodeURIComponent(input.value.trim())); }
        else go(items[sel].url);
      }
    });
    ov.addEventListener('keyup', function (e) { e.stopPropagation(); });
    list.addEventListener('mousemove', function (e) { var el = e.target.closest('.hs-it'); if (el) select(+el.dataset.i, false); });
    list.addEventListener('click', function (e) { var el = e.target.closest('.hs-it'); if (el) { e.preventDefault(); go(items[+el.dataset.i].url); } });
  }

  function go(url) { close(); location.href = url; }
  function move(d) { if (!items.length) return; select((sel + d + items.length) % items.length, true); }
  function select(i, scroll) {
    sel = i;
    [].forEach.call(list.querySelectorAll('.hs-it'), function (el) { el.classList.toggle('on', +el.dataset.i === i); });
    if (scroll) { var el = list.querySelector('.hs-it[data-i="' + i + '"]'); if (el && el.scrollIntoView) el.scrollIntoView({ block: 'nearest' }); }
  }

  function goTo(subj) {
    var l = [['Home', '/'], ['Subjects', '/subjects'], ['Mixed quiz', '/quiz'], ['Progress', '/progress'], ['My notes', '/notes'], ['Account', '/account']].map(function (x) { return { t: x[0], url: x[1], tag: '→', c: '#5f6b63', kind: 'page' }; });
    Object.keys(subj).forEach(function (k) { l.push({ t: subj[k].title, url: '/' + k + '/', tag: subj[k].code, c: subj[k].accent, kind: 'subject', p: 'Open dashboard' }); });
    return l;
  }

  function render(sections) {
    items = []; var h = '';
    sections.forEach(function (sec) {
      if (!sec.rows.length) return;
      h += '<div class="hs-sec">' + esc(sec.title) + '</div>';
      sec.rows.forEach(function (r) {
        var i = items.push(r) - 1;
        h += '<a class="hs-it" role="option" data-i="' + i + '" href="' + esc(r.url) + '"><span class="hs-tag" style="--c:' + esc(r.c || '#5f6b63') + '">' + esc(r.tag || '') + '</span><div class="hs-main"><div class="hs-h">' + (r.h || esc(r.t)) + '</div>' +
          (r.s ? '<div class="hs-s">' + r.s + '</div>' : '') + (r.p ? '<div class="hs-p">' + esc(r.p) + '</div>' : '') + '</div></a>';
      });
    });
    list.innerHTML = h || '<div class="hs-sec">No matches</div>';
    sel = items.length ? 0 : -1; if (items.length) select(0, false);
  }

  function run() {
    var q = input.value.trim(), ql = q.toLowerCase();
    lastQ = q;
    getSubjects().then(function (subj) {
      var nav = goTo(subj), secs = [];
      if (!q) {
        var lr = lastRead(), top = [];
        if (lr && lr.url) top.push({ t: 'Continue reading: ' + (lr.title || lr.url), url: lr.url + '?resume=1', tag: (subj[lr.slug] || {}).code || '↺', c: (subj[lr.slug] || {}).accent, p: (lr.secTitle ? lr.secTitle + ' · ' : '') + Math.round((lr.pct || 0) * 100) + '% through' });
        secs.push({ title: 'Jump to', rows: top.concat(nav) });
        render(secs); return;
      }
      var navHit = nav.filter(function (n) { return (n.t + ' ' + (n.tag || '')).toLowerCase().indexOf(ql) >= 0; }).slice(0, 4);
      var mine = localNotes().filter(function (n) { return ((n.note || '') + ' ' + (n.exact || '') + ' ' + (n.secTitle || '')).toLowerCase().indexOf(ql) >= 0; }).slice(0, 4).map(function (n) {
        var s = subj[(n.page.split('/')[1]) || ''] || {};
        return { t: n.exact.slice(0, 90), h: esc(n.exact.slice(0, 90)), s: n.note ? esc(n.note.slice(0, 140)) : '', url: n.page + '?hl=' + encodeURIComponent(n.id), tag: s.code || '✎', c: s.accent || '#b7791f', p: 'Your highlight' + (n.secTitle ? ' · ' + n.secTitle : '') };
      });
      render([{ title: 'Go to', rows: navHit }, { title: 'Your notes', rows: mine }]);
      if (ctl) ctl.abort();
      ctl = w.AbortController ? new AbortController() : null;
      fetch('/api/search?limit=8&q=' + encodeURIComponent(q), ctl ? { signal: ctl.signal } : {}).then(function (r) { return r.json(); }).then(function (j) {
        if (q !== lastQ) return;
        var rows = (j.results || []).map(function (r) { return { t: r.heading, h: r.heading_html, s: r.snippet, url: r.url, tag: r.code, c: r.accent, p: r.page }; });
        if (j.total > rows.length) rows.push({ t: 'See all ' + j.total + ' results', url: '/search?q=' + encodeURIComponent(q), tag: '⋯', c: '#5f6b63' });
        render([{ title: 'Go to', rows: navHit }, { title: 'Your notes', rows: mine }, { title: 'In the notes', rows: rows }]);
      }).catch(function () {});
    });
  }

  function show() {
    if (!ov) build();
    if (open) return;
    open = true; ov.classList.add('on'); input.value = ''; input.focus(); run();
    document.documentElement.dataset.hsPrevOverflow = document.documentElement.style.overflow; document.documentElement.style.overflow = 'hidden';
  }
  function close() {
    if (!ov || !open) return;
    open = false; ov.classList.remove('on'); document.documentElement.style.overflow = document.documentElement.dataset.hsPrevOverflow || '';
    if (ctl) ctl.abort();
  }

  document.addEventListener('keydown', function (e) {
    if (open) return;
    var k = e.key;
    if ((k === '/' && !typing(e.target) && !e.ctrlKey && !e.metaKey && !e.altKey) || ((k === 'k' || k === 'K') && (e.ctrlKey || e.metaKey) && !e.altKey)) { e.preventDefault(); show(); }
  }, true);
  document.addEventListener('focusin', function (e) { var t = e.target; if (t && t.id === 'nav-q') { t.blur(); show(); } });
  document.addEventListener('click', function (e) { var t = e.target && e.target.closest && e.target.closest('#nav-q,.nav-search'); if (t && !e.target.closest('button')) { e.preventDefault(); show(); } });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountFab); else mountFab();
  w.HubSearch = { open: show, close: close };
})(window);
