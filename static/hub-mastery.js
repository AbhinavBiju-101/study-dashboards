/* Mastery model. Replays every saved attempt (oldest first) and keeps, for each question id:
 *   n answers, c correct, streak, stab (memory half-life in days), last (ms)
 * A correct answer lengthens the half-life (x2.2, or x1.6 if you had already half-forgotten it, x0.65 on top while a past mistake is not yet recovered), a wrong one cuts it to 35% (25% on a read topic, 18% on a mastered topic).
 * Mastery now = 100 x recall x accuracy, where recall = 0.5^(days since last answer / half-life) and accuracy = (c + 0.5) / (n + 1).
 * Skipped questions are ignored. Attempts saved before stable ids existed are mapped to today's ids when the old id is unambiguous. */
(function (w) {
  'use strict';
  var DAY = 864e5;
  function recall(s, now) { return Math.pow(0.5, Math.max(0, now - s.last) / DAY / s.stab); }
  function score(s, now) { return Math.round(100 * recall(s, now) * ((s.c + 0.5) / (s.n + 1))); }
  function band(sc) { return sc >= 85 ? 'mastered' : sc >= 65 ? 'good' : sc >= 35 ? 'learning' : 'weak'; }

  /* bank = {subjects:[{slug,sections:[{id,label,n}]}], questions:[{id,s,c,l,q,o,a}]}; attempts = saved attempt objects */
  function build(attempts, bank, now) {
    now = now || Date.now();
    var byId = {}, legacy = {};
    bank.questions.forEach(function (q) {
      byId[q.id] = q;
      var lg = w.HubQid ? w.HubQid.legacy(q.s, q.q) : null;
      if (lg) legacy[lg] = lg in legacy ? null : q.id;           // null = ambiguous, cannot be mapped
    });
    var st = {}, loose = {}, sorted = attempts.slice().sort(function (a, b) { return a.ts - b.ts; });
    sorted.forEach(function (a) {
      (a.rows || []).forEach(function (r) {
        var res = r[3]; if (res !== 0 && res !== 1) return;
        var id = r[4] ? (byId[r[4]] ? r[4] : (legacy[r[4]] || null)) : null;
        if (!id) { var k = r[0] + '|' + r[1]; var l = loose[k] || (loose[k] = { n: 0, c: 0 }); l.n++; l.c += res; return; }
        var s = st[id];
        var cx = r[5] === 1 || r[5] === 2 ? r[5] : 0;                 // 0 normal, 1 notes read, 2 topic mastered (same rules as qmem_apply on the server)
        if (!s) s = st[id] = { n: 0, c: 0, streak: 0, lapses: 0, stab: res ? 2 : (cx ? 0.3 : 0.4), last: a.ts, first: a.ts };
        else {
          var rc = recall(s, a.ts), g;
          if (res) {
            g = rc < 0.5 ? 1.6 : 2.2;
            if (s.lapses > 0 && s.streak < 2) g *= 0.65;                 // a question you got wrong only recovers slowly
            if (cx === 2 && s.streak >= 2) g *= 1.25;                    // consistently right on a mastered topic: space it out further
            s.stab = Math.min(365, s.stab * g);
          } else s.stab = Math.max(0.25, s.stab * (cx === 2 ? 0.18 : cx === 1 ? 0.25 : 0.35));   // wrong on a read / mastered topic: back much sooner
        }
        s.n++; s.c += res; s.streak = res ? s.streak + 1 : 0; if (!res) s.lapses = (s.lapses || 0) + 1; s.last = a.ts;
      });
    });
    var M = { now: now, state: st, loose: loose, bank: bank, byId: byId };
    // per question, per section, per subject, overall
    var sec = {}, sub = {}, all = { total: 0, seen: 0, sum: 0, band: { mastered: 0, good: 0, learning: 0, weak: 0 }, fading: 0 };
    bank.subjects.forEach(function (s) {
      var o = sub[s.slug] = { slug: s.slug, title: s.title, code: s.code, accent: s.accent, total: 0, seen: 0, sum: 0, band: { mastered: 0, good: 0, learning: 0, weak: 0 }, fading: 0, sections: [] };
      s.sections.forEach(function (x) { sec[x.id] = { id: x.id, label: x.label, group: x.group, slug: s.slug, total: x.n, seen: 0, sum: 0, band: { mastered: 0, good: 0, learning: 0, weak: 0 }, fading: 0 }; o.sections.push(sec[x.id]); });
    });
    bank.questions.forEach(function (q) {
      var S = sec[q.c], B = sub[q.s]; if (!S || !B) return;
      S.total = S.total || 0; B.total++; all.total++;
      var s = st[q.id]; if (!s) return;
      var sc = score(s, now), b = band(sc), fade = recall(s, now) < 0.5 && (s.c + 0.5) / (s.n + 1) >= 0.6;
      [S, B, all].forEach(function (t) { t.seen++; t.sum += sc; t.band[b]++; if (fade) t.fading++; });
    });
    Object.keys(sec).forEach(function (k) { var S = sec[k]; S.total = Math.max(S.total, S.seen); S.mastery = S.seen ? Math.round(S.sum / S.seen) : null; S.syllabus = S.total ? Math.round(S.sum / S.total) : 0; });
    Object.keys(sub).forEach(function (k) { var B = sub[k]; B.mastery = B.seen ? Math.round(B.sum / B.seen) : null; B.syllabus = B.total ? Math.round(B.sum / B.total) : 0; });
    all.mastery = all.seen ? Math.round(all.sum / all.seen) : null; all.syllabus = all.total ? Math.round(all.sum / all.total) : 0;
    M.sections = sec; M.subjects = sub; M.all = all;
    M.items = Object.keys(st).filter(function (id) { return byId[id]; }).map(function (id) {
      var s = st[id]; return { id: id, q: byId[id], n: s.n, c: s.c, last: s.last, stab: s.stab, recall: recall(s, now), score: score(s, now), streak: s.streak };
    });
    return M;
  }
  /* questions you knew but are fading from memory, most urgent first */
  function fading(M, n) {
    return M.items.filter(function (x) { return x.recall < 0.5 && (x.c + 0.5) / (x.n + 1) >= 0.6; }).sort(function (a, b) { return a.recall - b.recall; }).slice(0, n || 10);
  }
  function hardest(M, n) {
    return M.items.filter(function (x) { return x.n >= 2 && x.c < x.n; }).sort(function (a, b) { return (a.c / a.n) - (b.c / b.n) || b.n - a.n; }).slice(0, n || 10);
  }
  /* weekly accuracy for the last `weeks` weeks, by hour-of-day bucket and by level */
  function trends(attempts, weeks) {
    weeks = weeks || 12;
    var now = new Date(), start = new Date(now.getFullYear(), now.getMonth(), now.getDate() - ((now.getDay() + 6) % 7) - 7 * (weeks - 1)).getTime(), wk = [], i;
    for (i = 0; i < weeks; i++) wk.push({ t: start + i * 7 * DAY, n: 0, c: 0 });
    var parts = [['Morning', 5, 12], ['Afternoon', 12, 17], ['Evening', 17, 22], ['Night', 22, 29]].map(function (p) { return { name: p[0], from: p[1], to: p[2], n: 0, c: 0 }; }), lv = {};
    attempts.forEach(function (a) {
      var d = new Date(a.ts), h = d.getHours() < 5 ? d.getHours() + 24 : d.getHours(), wi = Math.floor((a.ts - start) / (7 * DAY));
      (a.rows || []).forEach(function (r) {
        if (r[3] !== 0 && r[3] !== 1) return;
        if (wi >= 0 && wi < weeks) { wk[wi].n++; wk[wi].c += r[3]; }
        parts.forEach(function (p) { if (h >= p.from && h < p.to) { p.n++; p.c += r[3]; } });
        var l = lv[r[2]] || (lv[r[2]] = { name: r[2], n: 0, c: 0 }); l.n++; l.c += r[3];
      });
    });
    return { weeks: wk, parts: parts, levels: Object.keys(lv).map(function (k) { return lv[k]; }).filter(function (x) { return x.n >= 10; }).sort(function (a, b) { return b.n - a.n; }) };
  }
  w.HubMastery = { build: build, fading: fading, hardest: hardest, trends: trends, recall: recall, score: score, band: band };
})(typeof window !== 'undefined' ? window : globalThis);
