/* HubReadiness: for every quiz topic, did you read its notes, and what does your quiz score say about it?
 *
 *   read       you finished active reading of the notes page that covers the topic
 *   reading    you started the page but have not finished it
 *   unstudied  notes not read AND you score low (under 60% over 8+ answers): you probably have not studied it yet
 *   knows      notes not read BUT you score well (75%+ over 8+ answers): you know it from elsewhere, or have not opened the notes
 *   unread     notes not read, not enough answers to tell
 * Finishing a page = 2+ active minutes on it and scrolling at least 80% of the way down (tracked by hub-reading.js). */
(function (w) {
  'use strict';
  var MIN = 8, LOW = 0.6, HIGH = 0.75;
  function pageUrl(subj, page) { var n = page.split(':')[1]; return '/' + subj.slug + '/' + (subj.unit || 'module') + '/' + n; }
  function compute(bank) {
    var reads = Promise.race([w.HubAuth && w.HubSocial ? Promise.resolve(w.HubAuth.init && w.HubAuth.init()).then(function () { return w.HubSocial.rpc('social_page_reads', {}); }).catch(function () { return null; }) : Promise.resolve(null), new Promise(function (r) { setTimeout(function () { r(null); }, 3500); })]);
    return reads.then(function (rows) {
      var signed = !!rows, byPage = {}, S = w.HubStore.summarize(), out = { signed: signed, sec: {}, counts: { read: 0, reading: 0, unstudied: 0, knows: 0, unread: 0 } };
      (rows || []).forEach(function (r) { byPage[r.page] = r; });
      bank.subjects.forEach(function (s) {
        s.sections.forEach(function (sec) {
          var pg = sec.page && byPage[sec.page], ps = S.perSection[s.slug + '::' + sec.label] || { answered: 0, correct: 0 }, acc = ps.answered ? ps.correct / ps.answered : null, st;
          if (pg && pg.done) st = 'read';
          else if (pg && pg.secs > 0) st = 'reading';
          else st = 'unread';
          if (st !== 'read' && ps.answered >= MIN) st = acc < LOW ? 'unstudied' : acc >= HIGH ? 'knows' : st;
          out.sec[sec.id] = { st: st, page: sec.page || null, url: sec.page ? pageUrl(s, sec.page) : null, secs: pg ? pg.secs : 0, pct: pg ? pg.pct : 0, answered: ps.answered, acc: acc, label: sec.label, subject: s.title, slug: s.slug, group: sec.group };
          out.counts[st]++;
        });
      });
      return out;
    });
  }
  var NAME = { read: 'Read', reading: 'Started', unstudied: 'Not studied yet', knows: 'Scores well, notes unread', unread: 'Not read yet' };
  w.HubReadiness = { compute: compute, NAME: NAME, MIN: MIN, LOW: LOW, HIGH: HIGH };
})(window);
