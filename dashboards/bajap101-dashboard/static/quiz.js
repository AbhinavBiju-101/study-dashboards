(function () {
  var B = window.QB, Q = B.questions, S = B.structure;
  var $ = function (id) { return document.getElementById(id); };
  var fs = $('f-set'), fm = $('f-mod'), ft = $('f-topic'), fu = $('f-sub'), fl = $('f-lv'), fn = $('f-n'), shuf = $('f-shuf');
  var modUrl = function (n) { return window.QB_MOD.replace(/1$/, n); };
  var run = [], i = 0, score = 0, log = [];
  var titles = {};
  S.forEach(function (m) { m.topics.forEach(function (t) { titles[t.id] = t.title; t.subs.forEach(function (s) { titles[s.id] = s.title; }); }); });

  function opts(sel, items, first) {
    sel.innerHTML = '';
    var o = document.createElement('option'); o.value = ''; o.textContent = first; sel.appendChild(o);
    items.forEach(function (x) { var e = document.createElement('option'); e.value = x.id; e.textContent = x.title; sel.appendChild(e); });
  }
  function fillTopics() {
    var m = +fm.value, ts = [];
    S.forEach(function (x) { if (!m || x.n === m) ts = ts.concat(x.topics); });
    opts(ft, ts, 'All topics'); fillSubs();
  }
  function fillSubs() {
    var m = +fm.value, t = ft.value, ss = [];
    S.forEach(function (x) { if (!m || x.n === m) x.topics.forEach(function (tp) { if (!t || tp.id === t) ss = ss.concat(tp.subs); }); });
    opts(fu, ss, 'All subtopics'); count();
  }
  function pool() {
    var s = +fs.value, m = +fm.value, t = ft.value, u = fu.value, l = fl.value;
    return Q.filter(function (q) { return (!s || q.set === s) && (!m || q.m === m) && (!t || q.t === t) && (!u || q.s === u) && (!l || q.lv === l); });
  }
  function count() { $('qb-match').textContent = pool().length + ' questions match'; }
  fm.onchange = fillTopics; ft.onchange = fillSubs;
  [fs, fu, fl].forEach(function (e) { e.onchange = count; });
  fillTopics();

  function shuffle(a) { for (var k = a.length - 1; k > 0; k--) { var j = Math.floor(Math.random() * (k + 1)); var t = a[k]; a[k] = a[j]; a[j] = t; } return a; }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }

  $('qb-start').onclick = function () {
    var p = pool(); if (!p.length) return;
    if (shuf.checked) shuffle(p);
    var n = +fn.value; run = n ? p.slice(0, n) : p;
    i = 0; score = 0; log = [];
    $('qb-end').hidden = true; $('qb-run').hidden = false; show();
    $('qb-run').scrollIntoView();
  };

  function show() {
    var q = run[i], card = $('qb-card');
    card.innerHTML = '';
    $('qb-pos').textContent = 'Question ' + (i + 1) + ' of ' + run.length;
    $('qb-score').textContent = 'Score ' + score;
    var meta = el('div', 'qb-meta');
    meta.appendChild(el('span', 'tag', 'Set ' + q.set));
    meta.appendChild(el('span', 'tag lv-' + q.lv, q.lv));
    meta.appendChild(el('span', 'qb-where', 'M' + q.m + ' · ' + titles[q.s]));
    card.appendChild(meta);
    card.appendChild(el('p', 'qb-q', q.q));
    var list = el('div', 'qb-opts'), fb = el('div', 'qb-fb'); fb.hidden = true;
    q.o.forEach(function (t, k) {
      var b = el('button', 'qb-opt'); b.type = 'button';
      b.appendChild(el('b', null, 'ABCD'[k] + '. ')); b.appendChild(document.createTextNode(t));
      b.onclick = function () {
        if (card.getAttribute('data-done')) return;
        card.setAttribute('data-done', '1');
        var ok = k === q.a; if (ok) score++;
        log.push({ q: q, ok: ok });
        Array.prototype.forEach.call(list.children, function (c, j) { c.disabled = true; if (j === q.a) c.classList.add('right'); else if (j === k) c.classList.add('wrong'); });
        fb.hidden = false; fb.innerHTML = '';
        fb.appendChild(el('p', ok ? 'ok' : 'no', ok ? 'Correct.' : 'Not quite. The answer is ' + 'ABCD'[q.a] + '.'));
        fb.appendChild(el('p', 'qb-ref', 'From the notes: ' + q.ref));
        var a = el('a', null, 'Open this subtopic in Module ' + q.m + ' →'); a.href = modUrl(q.m) + '#' + q.s;
        fb.appendChild(a);
        $('qb-score').textContent = 'Score ' + score;
        var nx = $('qb-next'); nx.hidden = false; nx.textContent = i + 1 < run.length ? 'Next' : 'Finish';
      };
      list.appendChild(b);
    });
    card.removeAttribute('data-done');
    card.appendChild(list); card.appendChild(fb);
    $('qb-next').hidden = true;
  }
  $('qb-next').onclick = function () {
    if (i + 1 < run.length) { i++; show(); return; }
    finish();
  };

  function finish() {
    $('qb-run').hidden = true;
    var e = $('qb-end'); e.hidden = false; e.innerHTML = '';
    e.appendChild(el('h2', null, 'Score: ' + score + ' / ' + run.length + ' (' + Math.round(100 * score / run.length) + '%)'));
    var by = {};
    log.forEach(function (x) { var l = x.q.lv; by[l] = by[l] || [0, 0]; by[l][1]++; if (x.ok) by[l][0]++; });
    var ul = el('ul');
    ['Remember', 'Understand', 'Apply', 'Analyze', 'Evaluate', 'Create'].forEach(function (l) { if (by[l]) ul.appendChild(el('li', null, l + ': ' + by[l][0] + ' / ' + by[l][1])); });
    e.appendChild(ul);
    var miss = log.filter(function (x) { return !x.ok; });
    if (miss.length) {
      e.appendChild(el('h3', null, 'Revise these subtopics'));
      var seen = {}, ul2 = el('ul');
      miss.forEach(function (x) {
        if (seen[x.q.s]) return; seen[x.q.s] = 1;
        var li = el('li'), a = el('a', null, 'Module ' + x.q.m + ': ' + titles[x.q.s]); a.href = modUrl(x.q.m) + '#' + x.q.s; li.appendChild(a); ul2.appendChild(li);
      });
      e.appendChild(ul2);
      var rb = el('button', 'btn', 'Retry missed questions'); rb.type = 'button';
      rb.onclick = function () { run = shuffle(miss.map(function (x) { return x.q; })); i = 0; score = 0; log = []; e.hidden = true; $('qb-run').hidden = false; show(); };
      e.appendChild(rb);
    }
    e.scrollIntoView();
  }
})();
