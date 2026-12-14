/* Loaded only on a dashboard's quiz-result page (injected by the hub).
 * The dashboard's own quiz code calls window.hubRecord({secs, rows:[[section, level, ok(1|0|-1)], ...]; optional 4th element = stable question id}).
 * Pass noMarks:true for self-graded sets where the marking scheme does not apply. */
(function (w) {
  'use strict';
  var slug = (document.currentScript && document.currentScript.dataset.slug) || location.pathname.split('/')[1];
  var saved = false;
  /* Question identity: each question earns XP once per day, so every row carries a stable id (slug + hash of the stem text).
   * A dashboard may pass it explicitly as a 4th row element; otherwise it is read from the page's question array. */
  function qid(slug2, q) {      // stable id (HubQid, see hub-qid.js); falls back to the old stem-only hash if that script is missing
    var o = q.options || q.o;
    return w.HubQid ? w.HubQid.id(slug2, stem(q), Array.isArray(o) ? o : []) : slug2 + ':' + hash(stem(q));
  }
  function hash(t) { var h = 5381, i; t = String(t).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim(); for (i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0; return h.toString(36); }
  function stem(q) { if (!q) return ''; var k = ['q', 'question', 'stem', 'text', 'prompt']; for (var i = 0; i < k.length; i++) if (typeof q[k[i]] === 'string' && q[k[i]]) return q[k[i]]; return ''; }
  function findQuestions(n) {
    var tries = ['QUESTIONS', 'Q', 'QUIZ.questions', 'P', 'questions', 'quiz.questions'];
    for (var i = 0; i < tries.length; i++) {
      try { var v = (new Function('return typeof ' + tries[i].split('.')[0] + " !== 'undefined' ? " + tries[i] + ' : null'))();
            if (Array.isArray(v) && v.length === n && stem(v[0])) return v; } catch (e) {}
    }
    return null;
  }
  w.hubRecord = function (a) {
    if (saved || !w.HubStore) return;   // one quiz = one saved attempt
    saved = true;
    var src = a.rows || [], qs = findQuestions(src.length);
    var rows = src.map(function (r, i) {
      var id = r[3] || (qs && stem(qs[i]) ? qid(slug, qs[i]) : null);
      var row = [slug, String(r[0]), String(r[1]), r[2]]; if (id) row.push(id); return row;
    }), extra = {};
    if (!a.noMarks && w.HubMarking) {
      var sc = w.HubMarking.score(rows.map(function (r) { return r[3]; }));
      extra = { marks: sc.marks, max: sc.max, scheme: [sc.scheme.c, sc.scheme.w, sc.scheme.u] };
      setTimeout(function () { try { w.HubMarking.banner(rows.map(function (r) { return r[3]; })); } catch (e) {} }, 80);
    }
    var review = [];     // wrong or skipped questions with the options, so the Review log can show them later
    try {
      var ans = (function () { try { return typeof answers !== 'undefined' && Array.isArray(answers) && answers.length === src.length ? answers : null; } catch (e) { return null; } })();
      if (qs) src.forEach(function (r, i) {
        if (r[2] !== 0 && r[2] !== -1) return;
        var q = qs[i], o = q.options || q.o, a2 = q.answer != null ? q.answer : q.a, c = ans && ans[i] != null ? ans[i] : (q.ans != null ? q.ans : null);
        if (!stem(q)) return;
        review.push({ id: qid(slug, q), q: String(stem(q)).slice(0, 600), o: Array.isArray(o) ? o.map(function (x) { return String(x).slice(0, 240); }) : null, a: typeof a2 === 'number' ? a2 : null, c: typeof c === 'number' ? c : null, sec: String(r[0]), lv: String(r[1]), r: r[2] });
      });
    } catch (e) {}
    w.HubStore.record({ subject: slug, mode: 'subject', secs: a.secs, rows: rows, review: review, marks: extra.marks, max: extra.max, scheme: extra.scheme });
  };
})(window);
