/* Shared helpers for spaced review:
 *   HubSrs.conf      per-question confidence (1 = guessing ... 5 = certain), kept on this device; it never affects XP or mastery, it only helps review
 *   HubSrs.ctxFor    answer-row context for XP + scheduling: 0 normal, 1 notes read, 2 topic mastered (see qmem_apply in supabase/social.sql)
 *   HubSrs.bank()    the question bank (cached) */
(function (w) {
  'use strict';
  var KEY = 'hub.conf.v1', LABEL = ['', 'Guessing', 'Unsure', 'Maybe', 'Fairly sure', 'Certain'];
  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }
  var conf = {
    get: function (id) { var v = load()[id]; return v ? v[0] : 0; },
    all: load,
    set: function (id, v) {
      if (!id) return; var d = load();
      if (!v) delete d[id]; else d[id] = [v, Date.now()];
      var ks = Object.keys(d); if (ks.length > 4000) ks.sort(function (a, b) { return d[a][1] - d[b][1]; }).slice(0, ks.length - 4000).forEach(function (k) { delete d[k]; });
      try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {}
    },
    label: function (v) { return LABEL[v] || 'Unrated'; }
  };
  /* the five confidence buttons; onPick(v) is called with 1..5 (tapping the chosen level again clears it) */
  function pills(cur) {
    return '<div class="cfx" role="group" aria-label="How sure are you?"><span class="muted small">How sure?</span>' + [1, 2, 3, 4, 5].map(function (v) {
      return '<button type="button" class="cfb' + (cur === v ? ' on' : '') + '" data-conf="' + v + '" title="' + LABEL[v] + '" aria-pressed="' + (cur === v) + '">' + v + '</button>'; }).join('') + '<span class="muted small cfl">' + (cur ? LABEL[cur] : 'optional') + '</span></div>';
  }
  var CSS = '.cfx{display:flex;align-items:center;gap:6px;margin:10px 0 2px;flex-wrap:wrap}.cfb{width:32px;height:32px;border-radius:50%;border:1.5px solid var(--line,#d5dcd8);background:var(--card,#fff);font:700 13px system-ui;cursor:pointer;color:inherit}.cfb:hover{border-color:#6f9a86}.cfb.on{background:#2f6f55;color:#fff;border-color:#2f6f55}.cfl{margin-left:4px}';
  try { var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st); } catch (e) {}
  var bp = null;
  function bank() { return bp || (bp = fetch('/api/bank').then(function (r) { return r.json(); })); }
  /* returns fn(question) -> 0|1|2 for the current moment */
  function ctxMaker(BANK, RD) {
    var M = null; try { if (w.HubMastery && w.HubStore) M = w.HubMastery.build(w.HubStore.read().attempts, BANK); } catch (e) {}
    return function (q) {
      var m = M && M.sections && M.sections[q.c];
      if (m && m.mastery >= 85 && m.seen >= 5) return 2;
      return RD && RD.sec && RD.sec[q.c] && RD.sec[q.c].st === 'read' ? 1 : 0;
    };
  }
  w.HubSrs = { conf: conf, pills: pills, bank: bank, ctxMaker: ctxMaker, LABEL: LABEL };
})(window);
