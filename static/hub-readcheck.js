/* Read-check: when you finish a notes page, offer 5 quick questions on it right then.
 * Wrong answers are fine (trying before checking sticks better). Attempts are mode 'readcheck';
 * rows carry context (1 = notes read, 2 = topic mastered) and your 1-5 confidence. */
(function (w) {
  'use strict';
  var o_after = null, DONE = 'hub.rcdone.v1', ov = null;
  function today() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  function seen(page) { try { return (JSON.parse(localStorage.getItem(DONE)) || {})[page] === today(); } catch (e) { return false; } }
  function mark(page) { try { var d = JSON.parse(localStorage.getItem(DONE)) || {}; Object.keys(d).forEach(function (k) { if (d[k] !== today()) delete d[k]; }); d[page] = today(); localStorage.setItem(DONE, JSON.stringify(d)); } catch (e) {} }
  function load(src, test) { return new Promise(function (res) { if (test()) return res(); var s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = res; document.head.appendChild(s); }); }
  function deps() {
    return load('/static/hub-store.js', function () { return w.HubStore; })
      .then(function () { return load('/static/hub-mastery.js', function () { return w.HubMastery; }); })
      .then(function () { return load('/static/hub-rich.js', function () { return w.HubRich; }); })
      .then(function () { return load('/static/hub-srs.js', function () { return w.HubSrs; }); });
  }
  var CSS = '.rcb{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);z-index:9000;background:#fff;border:1.5px solid #cfd8d3;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.18);padding:12px 16px;display:flex;gap:12px;align-items:center;font:14px system-ui,sans-serif;max-width:94vw}' +
    '.rcb b{color:#14532d}.rcb button{font:600 13px system-ui;border-radius:9px;padding:8px 12px;border:1.5px solid #14532d;cursor:pointer}.rcb .go{background:#14532d;color:#fff}.rcb .no{background:#fff;color:#14532d}' +
    '.rco{position:fixed;inset:0;z-index:9100;background:rgba(10,20,15,.55);display:flex;align-items:center;justify-content:center;padding:14px;font:15px/1.5 system-ui,sans-serif}' +
    '.rcc{background:#fff;border-radius:16px;max-width:640px;width:100%;max-height:92vh;overflow:auto;padding:20px 22px;box-shadow:0 20px 60px rgba(0,0,0,.35);color:#1a2b22}' +
    '.rcc h3{margin:0 0 4px;font-size:17px}.rcc .sub{color:#5a6b62;font-size:13px;margin-bottom:10px}.rcc .qt{font-weight:600;margin:10px 0}' +
    '.rcc .op{display:block;width:100%;text-align:left;margin:6px 0;padding:10px 12px;border:1.5px solid #d5dcd8;border-radius:10px;background:#fff;font:inherit;cursor:pointer}' +
    '.rcc .op:hover{border-color:#14532d}.rcc .op.ok{background:#dcfce7;border-color:#16a34a}.rcc .op.bad{background:#fee2e2;border-color:#dc2626}' +
    '.rcc .bar{height:6px;background:#e5ebe7;border-radius:4px;margin:6px 0 12px;overflow:hidden}.rcc .bar i{display:block;height:100%;background:#16a34a}' +
    '.rcc .nx,.rcc .cl{font:600 14px system-ui;border-radius:10px;padding:9px 16px;border:1.5px solid #14532d;cursor:pointer;margin-top:12px;margin-right:8px}.rcc .nx{background:#14532d;color:#fff}.rcc .cl{background:#fff;color:#14532d}' +
    '.rcc .fb{margin-top:8px;font-size:14px}.rcc .ex{color:#5a6b62;font-size:13px;margin-top:4px}';
  function css() { if (document.getElementById('rc-css')) return; var s = document.createElement('style'); s.id = 'rc-css'; s.textContent = CSS; document.head.appendChild(s); }
  function esc(s) { return w.HubRich ? w.HubRich.html(s) : String(s).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }
  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  function pick(bank, page, slug, ids, focus) {
    var secs = {}; bank.subjects.forEach(function (s) { s.sections.forEach(function (x) { if (ids ? ids.indexOf(x.id) >= 0 : x.page === page) secs[x.id] = x; }); });
    var qs = bank.questions.filter(function (q) { return secs[q.c]; });
    if (!qs.length) return [];
    var seenQ = {}; try { w.HubStore.read().attempts.forEach(function (a) { (a.rows || []).forEach(function (r) { if (r[4]) { var o = seenQ[r[4]] || (seenQ[r[4]] = { n: 0, bad: 0, ts: 0 }); o.n++; if (r[3] === 0) o.bad++; o.ts = Math.max(o.ts, a.ts); } }); }); } catch (e) {}
    qs.forEach(function (q) { var o = seenQ[q.id]; q._p = Math.random() + (o ? (o.bad ? 1.5 : 0.6) + (Date.now() - o.ts > 3 * 864e5 ? 0.5 : 0) : 1); });
    if (focus) qs.forEach(function (q) { if (q.c === focus) q._p += 10; });
    qs.sort(function (a, b) { return b._p - a._p; });
    return qs.slice(0, 5).map(function (q) { return { q: q, sec: secs[q.c] }; });
  }

  function run(page, slug, secsRead, o) {
    o = o || {};
    css();
    Promise.all([deps(), fetch('/api/bank').then(function (r) { return r.json(); })]).then(function (res) {
      var bank = res[1], items = pick(bank, page, slug, o.ids, o.focus);
      if (!items.length) return;
      var ctxOf = w.HubSrs.ctxMaker(bank, null), rows = [], i = 0, t0 = Date.now(), qStart = Date.now();
      items.forEach(function (it) { var c = ctxOf(it.q); it.ctx = (o.ids && !o.read) ? c : (c === 2 ? 2 : 1); });
      ov = document.createElement('div'); ov.className = 'rco'; document.body.appendChild(ov);
      function close() { if (ov) ov.remove(); ov = null; if (typeof o_after === 'function') { var f = o_after; o_after = null; f(); } }
      function draw() {
        if (i >= items.length) return summary();
        var it = items[i], q = it.q, conf = 0, answered = false; qStart = Date.now();
        ov.innerHTML = '<div class="rcc"><h3>' + (o.title || 'Quick check') + ' · ' + esc(it.sec.label) + '</h3><div class="sub">Question ' + (i + 1) + ' of ' + items.length + ' · fine if you miss it, trying first helps it stick</div><div class="bar"><i style="width:' + (i / items.length * 100) + '%"></i></div>' +
          '<div class="qt">' + esc(q.q) + '</div>' + (q.o || []).map(function (o, k) { return '<button class="op" data-k="' + k + '">' + esc(o) + '</button>'; }).join('') +
          w.HubSrs.pills(0) + '<div class="fb"></div><div><button class="cl">Close</button></div></div>';
        ov.querySelector('.cl').onclick = function () { finish(true); };
        ov.querySelectorAll('.cfb').forEach(function (b) { b.onclick = function () { var v = +b.getAttribute('data-conf'); conf = conf === v ? 0 : v; ov.querySelectorAll('.cfb').forEach(function (x) { var on = +x.getAttribute('data-conf') === conf; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); }); }; });
        ov.querySelectorAll('.op').forEach(function (b) {
          b.onclick = function () {
            if (answered) return; answered = true;
            var k = +b.getAttribute('data-k'), ok = k === q.a ? 1 : 0;
            ov.querySelectorAll('.op').forEach(function (x, n) { x.disabled = true; if (n === q.a) x.classList.add('ok'); else if (x === b) x.classList.add('bad'); });
            ov.querySelector('.fb').innerHTML = (ok ? '<b style="color:#16a34a">Correct.</b>' : '<b style="color:#dc2626">Not quite.</b> The answer is highlighted.') + (q.e ? '<div class="ex">' + esc(q.e) + '</div>' : '');
            var wait = Math.max(0, 4200 - (Date.now() - qStart));
            var row = { ok: ok, it: it };
            var nx = document.createElement('button'); nx.className = 'nx'; nx.textContent = i + 1 < items.length ? 'Next' : 'See result';
            nx.onclick = function () { row.conf = conf; if (conf) w.HubSrs.conf.set(q.id, conf); rows.push([bank.subjects.filter(function (s) { return s.sections.some(function (x) { return x.id === it.sec.id; }); })[0].slug, it.sec.label, q.l, ok, q.id, it.ctx, conf || 0]); i++; draw(); };
            ov.querySelector('.cl').parentNode.insertBefore(nx, ov.querySelector('.cl'));
          };
        });
      }
      function save() {
        if (!rows.length || !w.HubStore) return;
        var att = w.HubStore.record({ subject: rows[0][0], mode: o.mode || 'readcheck', secs: Math.round((Date.now() - t0) / 1000), rows: rows });
        if (att && !w.HubStore._hooked && w.HubAuth && w.HubAuth.pushAttempt) { try { w.HubAuth.pushAttempt(att); } catch (e) {} }
      }
      function finish(early) { save(); close(); }
      function summary() {
        save(); var good = rows.filter(function (r) { return r[3] === 1; }).length;
        ov.innerHTML = '<div class="rcc"><h3>' + good + ' / ' + rows.length + ' on this section</h3><div class="sub">' + (good === rows.length ? 'Solid. This one will come back later than most.' : 'Misses are scheduled to come back sooner, which is the point.') + '</div><button class="cl" id="rcx">Back to notes</button></div>';
        ov.querySelector('#rcx').onclick = close; rows = [];
      }
      draw();
    });
  }

  /* ---- per-section trigger ----
   * Every bank section on this notes page maps to a heading element (id = last part of the section id, e.g. evs:1:s3 -> #s3).
   * A section counts as finished when you have spent enough active time in it and scrolled past its end (the next section starts
   * above the lower part of the screen; for the last section, the bottom of the page). Then one prompt offers 5 questions on it. */
  var MINSEC = 20;
  function pageOf() { var m = location.pathname.match(/^\/c\/([a-z0-9]+)\/(\d+)/) || location.pathname.match(/^\/([a-z0-9]+)\/(?:week|module)\/(\d+)/); return m ? m[1] + ':' + m[2] : null; }
  function secSeen(id) { return seen('s:' + id); }
  function watch(page, bank) {
    var subj = bank.subjects.filter(function (s) { return s.sections.some(function (x) { return x.page === page; }); })[0];
    if (!subj) return;
    var secs = subj.sections.filter(function (x) { return x.page === page; }), pts = [];
    secs.forEach(function (x) { var el = document.getElementById(x.id.split(':').pop()); if (el) pts.push({ sec: x, el: el, dwell: 0, done: false }); });
    if (!pts.length) return;
    pts.sort(function (a, b) { return (a.el.getBoundingClientRect().top + scrollY) - (b.el.getBoundingClientRect().top + scrollY); });
    var last = Date.now(), lastAct = Date.now(), prompt = null;
    ['scroll', 'wheel', 'keydown', 'touchmove', 'mousemove', 'click'].forEach(function (ev) { addEventListener(ev, function () { lastAct = Date.now(); }, { passive: true }); });
    function top(p) { return p.el.getBoundingClientRect().top; }
    setInterval(function () {
      if (document.hidden || ov || prompt || Date.now() - lastAct > 45000) return;
      var vh = innerHeight, cur = -1;
      for (var i = 0; i < pts.length; i++) if (top(pts[i]) <= vh * 0.45) cur = i;
      if (cur >= 0 && !pts[cur].done) pts[cur].dwell += 2;
      pts.forEach(function (p, i) {
        if (p.done || secSeen(p.sec.id)) { p.done = true; return; }
        var nextTop = i + 1 < pts.length ? top(pts[i + 1]) : null;
        var ended = nextTop != null ? nextTop <= vh * 0.8 : (scrollY + vh >= document.documentElement.scrollHeight - 60);
        if (ended && p.dwell >= MINSEC && !prompt) { p.done = true; offer(p.sec); }
      });
    }, 2000);
    function offer(sec) {
      mark('s:' + sec.id); css();
      var b = prompt = document.createElement('div'); b.className = 'rcb';
      b.innerHTML = '<span><b>Finished “' + esc(sec.label.replace(/^W\d+ · /, '')) + '”.</b> Try 5 quick questions while it is fresh?</span><button class="go">Start</button><button class="no">Later</button>';
      document.body.appendChild(b);
      var gone = function () { b.remove(); prompt = null; };
      b.querySelector('.no').onclick = gone;
      b.querySelector('.go').onclick = function () { gone(); run(page, subj.slug, 0, { ids: neighbourhood(secs, sec), focus: sec.id, mode: 'readcheck', title: 'Quick check', read: true }); };
      setTimeout(function () { if (prompt === b) gone(); }, 40000);
    }
  }
  /* this section first; if it has fewer than 5 questions the next sections on the page top it up */
  function neighbourhood(secs, sec) {
    var i = secs.indexOf(sec), out = [sec.id];
    for (var d = 1; d < secs.length && out.length < 4; d++) { if (secs[i + d]) out.push(secs[i + d].id); if (secs[i - d]) out.push(secs[i - d].id); }
    return out;
  }
  var pg = pageOf();
  if (pg) fetch('/api/bank').then(function (r) { return r.json(); }).then(function (b) { return deps().then(function () { watch(pg, b); }); }).catch(function () {});

  w.HubReadcheck = { run: run, runSections: function (ids, mode, title, after) { o_after = after; return run(null, null, 0, { ids: ids, mode: mode, title: title }); } };
})(window);
