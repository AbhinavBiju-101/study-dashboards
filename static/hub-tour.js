/* HubTour: a short guided tour that starts the first time someone signs in. Skip, back and next work at every step;
   steps move between pages and social tabs. State lives in localStorage so a page load never loses your place. */
(function (w) {
  'use strict';
  var KEY = 'hub.tour', DONE = 'hub.tour.done';
  var STEPS = [
    { c: 1, t: 'Welcome! 👋', x: 'A one-minute tour of what you can do here. You can skip it at any time, and replay it later from Socials → Settings.' },
    { p: '/', s: '.nav', t: 'Your menu', x: 'Five places: Dashboards, Analysis, Socials, Duel and Account. Click the Study Dashboards logo any time to come back to the home page. Your level and XP are on the Socials page.' },
    { p: '/dashboards', s: '.hub-tiles', t: 'Dashboards', x: 'Everything you study with: Subjects, Mixed quiz and My notes. They are also the tabs under the menu bar.' },
    { p: '/subjects', s: 'main h1, .wrap h1', t: 'Subjects & notes', x: 'Open a subject for illustrated notes and topic quizzes. Semester 1 and 2 subjects are listed separately.' },
    { p: '/quiz', s: 'main h1, .wrap h1', t: 'Mixed quiz', x: 'Mix topics from any subjects, pick levels and how many questions. Every answer earns XP.' },
    { p: '/analysis', s: '.hub-tiles', t: 'Analysis', x: 'Progress, Review and Insights live here, so you can see how you are doing in one place.' },
    { p: '/progress', s: 'main h1, .wrap h1', t: 'Progress', x: 'Streaks, accuracy and what you have covered, per subject and per topic.' },
    { p: '/review', s: 'main h1, .wrap h1', t: 'Review', x: 'Questions you got wrong come back here so you can fix them. Opening the review log also counts toward a daily quest.' },
    { p: '/insights', s: 'main h1, .wrap h1', t: 'Insights', x: 'Your weak topics and how you are improving, with a quick way to practise them.' },
    { p: '/social', tab: 'profile', s: '[role=tab][aria-selected=true], .wrap h1', t: 'Your profile', x: 'XP, level, streak, daily chests and items. At level 3 you choose a class with its own character and cosmetics.' },
    { p: '/social', tab: 'leagues', s: '#pane', t: 'Leagues', x: 'Daily, weekly and monthly ladders. Earn XP to get promoted, and use a League freeze to cancel a demotion.' },
    { p: '/social', tab: 'friends', s: '#fcode, #pane', t: 'Friends & friend codes', x: 'Add friends, chat, and share your friend code: for a week you earn 10% bonus XP on what a linked friend earns (3 links at a time, others wait in a queue).' },
    { p: '/social', tab: 'settings', s: '#pfpbox, #pane', t: 'Make it yours', x: 'Change your profile picture to a character or an icon, rename yourself, choose what friends can see, and turn on message notifications.' },
    { p: '/duel', s: 'main h1, .wrap h1, .wrap', t: 'Duels', x: 'Challenge a friend, or quick-match a stranger, in real-time question battles. New arenas unlock with your league tier and the number of duels you play.' },
    { c: 1, t: 'You are all set 🎉', x: 'Study, answer, level up. You can replay this tour any time from Socials → Settings.' }
  ];
  var el = null, i = 0, ro = null;

  function get() { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function put(o) { try { if (o) localStorage.setItem(KEY, JSON.stringify(o)); else localStorage.removeItem(KEY); } catch (e) {} }
  function uid() { try { var u = w.HubAuth && HubAuth.state().user; return u && u.id; } catch (e) { return null; } }
  function finish(skipped) {
    var u = (get() || {}).u || uid(); try { if (u) localStorage.setItem(DONE, u); } catch (e) {}
    put(null); teardown();
  }
  function teardown() { if (el) { el.remove(); el = null; } document.removeEventListener('keydown', key, true); w.removeEventListener('resize', place); }
  function key(e) { if (e.key === 'Escape') { e.preventDefault(); finish(true); } else if (e.key === 'ArrowRight') { go(1); } else if (e.key === 'ArrowLeft') { go(-1); } }
  function go(d) {
    var n = i + d; if (n < 0) return; if (n >= STEPS.length) return finish(false);
    var st = STEPS[n], cur = location.pathname.replace(/\/+$/, '') || '/';
    put({ u: (get() || {}).u || uid(), i: n });
    if (st.p && st.p !== cur) { teardown(); location.href = st.p; return; }
    show(n);
  }
  function target(st) {
    if (!st.s) return null;
    var parts = st.s.split(','), k, n;
    for (k = 0; k < parts.length; k++) { n = document.querySelector(parts[k].trim()); if (n && n.offsetParent !== null) return n; }
    return null;
  }
  function show(n) {
    i = n; var st = STEPS[n];
    if (st.tab) { var tb = document.querySelector('[role=tab][data-tab="' + st.tab + '"]'); if (tb && tb.getAttribute('aria-selected') !== 'true') tb.click(); }
    if (!el) {
      el = document.createElement('div'); el.id = 'htour'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Guided tour');
      el.innerHTML = '<div class="ht-spot"></div><div class="ht-card"></div>'; document.body.appendChild(el);
      document.addEventListener('keydown', key, true); w.addEventListener('resize', place);
    }
    var last = n === STEPS.length - 1, dots = STEPS.map(function (_, k) { return '<i' + (k === n ? ' class="on"' : '') + '></i>'; }).join('');
    el.querySelector('.ht-card').innerHTML = '<div class="ht-dots" aria-hidden="true">' + dots + '</div><h3>' + st.t + '</h3><p>' + st.x + '</p><div class="ht-btns">' +
      (last ? '' : '<button type="button" class="ht-skip">Skip tour</button>') + '<span style="flex:1"></span>' + (n > 0 ? '<button type="button" class="ht-back">Back</button>' : '') + '<button type="button" class="ht-next">' + (n === 0 ? 'Start tour' : last ? 'Finish' : 'Next') + '</button></div><div class="ht-n">Step ' + (n + 1) + ' of ' + STEPS.length + '</div>';
    var q = function (s) { return el.querySelector(s); };
    if (q('.ht-skip')) q('.ht-skip').onclick = function () { finish(true); };
    if (q('.ht-back')) q('.ht-back').onclick = function () { go(-1); };
    q('.ht-next').onclick = function () { go(1); }; q('.ht-next').focus();
    setTimeout(place, st.tab ? 350 : 60); place();
  }
  function place() {
    if (!el) return; var st = STEPS[i], card = el.querySelector('.ht-card'), spot = el.querySelector('.ht-spot'), t = target(st);
    if (!t || st.c) { spot.style.cssText = 'left:50%;top:50%;width:0;height:0'; card.style.cssText = 'left:50%;top:50%;transform:translate(-50%,-50%)'; return; }
    var r = t.getBoundingClientRect(), vh = innerHeight, vw = innerWidth;
    if (r.top < 0 || r.bottom > vh) { t.scrollIntoView({ block: 'center' }); r = t.getBoundingClientRect(); }
    var h = Math.min(r.height, vh * .6), pad = 6;
    spot.style.cssText = 'left:' + (r.left - pad) + 'px;top:' + (r.top - pad) + 'px;width:' + (r.width + pad * 2) + 'px;height:' + (h + pad * 2) + 'px';
    var cw = Math.min(380, vw - 24), left = Math.max(12, Math.min(r.left, vw - cw - 12)), below = r.top + h + pad + 16, ch = card.offsetHeight || 200;
    var top = below + ch < vh ? below : Math.max(12, r.top - ch - 16);
    if (top < 12 || (below + ch >= vh && r.top - ch - 16 < 12)) { top = Math.max(12, vh - ch - 12); }
    card.style.cssText = 'left:' + left + 'px;top:' + top + 'px;width:' + cw + 'px;transform:none';
  }
  function start(from) { put({ u: uid(), i: from || 0 }); try { localStorage.removeItem(DONE); } catch (e) {} if (STEPS[from || 0].p && STEPS[from || 0].p !== location.pathname) { location.href = STEPS[from || 0].p; return; } show(from || 0); }
  function resume() {
    var s = get(); if (!s) return false; var cur = location.pathname.replace(/\/+$/, '') || '/', st = STEPS[s.i];
    if (!st) { put(null); return false; }
    if (st.p && st.p !== cur) { return false; }
    show(s.i); return true;
  }
  function boot() {
    if (/^\/duel\//.test(location.pathname) || !w.HubAuth) return;
    HubAuth.on(function (a) {
      if (!a || !a.user || el) return;
      var done = ''; try { done = localStorage.getItem(DONE); } catch (e) {}
      var s = get();
      if (s && s.u === a.user.id) { setTimeout(resume, 400); return; }
      if (done === a.user.id) return;
      if (s && s.u !== a.user.id) put(null);
      setTimeout(function () { if (!el && !get()) { put({ u: a.user.id, i: 0 }); show(0); } }, 900);
    });
  }
  w.HubTour = { start: start, boot: boot, resume: resume };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})(window);
