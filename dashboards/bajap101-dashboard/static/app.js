/* BAJAP101 dashboard: progress ticks, expand/collapse, romaji self-test, pronunciation. All storage in try/catch. */
(function () {
  'use strict';
  var KEY = 'bajap101:studied';
  var CHK = 'bajap101:checklist';

  function load(k) { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch (e) { return {}; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode etc. */ } }

  /* ---- studied ticks (notes) + chips (dashboard) ---- */
  var studied = load(KEY);
  function refreshChips() {
    document.querySelectorAll('[data-chip-sub]').forEach(function (el) {
      var done = !!studied[el.getAttribute('data-chip-sub')];
      el.textContent = done ? 'studied' : 'not yet';
      el.classList.toggle('done', done);
    });
    document.querySelectorAll('[data-chip-topic]').forEach(function (el) {
      var ids = el.getAttribute('data-ids').split(',');
      var n = ids.filter(function (i) { return studied[i]; }).length;
      el.textContent = n + '/' + ids.length + ' studied';
      el.classList.toggle('done', n === ids.length);
    });
    document.querySelectorAll('[data-stat-studied]').forEach(function (el) {
      el.textContent = Object.keys(studied).filter(function (k) { return studied[k]; }).length;
    });
  }
  document.querySelectorAll('input[data-studied]').forEach(function (cb) {
    var id = cb.getAttribute('data-studied');
    cb.checked = !!studied[id];
    cb.addEventListener('change', function () { studied[id] = cb.checked; save(KEY, studied); });
  });
  refreshChips();

  /* ---- self-test checklist at the end of the module ---- */
  var chk = load(CHK);
  document.querySelectorAll('input[data-check]').forEach(function (cb) {
    var id = cb.getAttribute('data-check');
    cb.checked = !!chk[id];
    cb.addEventListener('change', function () { chk[id] = cb.checked; save(CHK, chk); });
  });

  /* ---- dashboard: expand / collapse all ---- */
  document.querySelectorAll('[data-expand]').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('data-expand') === 'all';
      document.querySelectorAll('.topic details').forEach(function (d) { d.open = open; });
    });
  });

  /* ---- pronunciation (Web Speech API; silently does nothing if unavailable) ---- */
  var voice = null;
  function pickVoice() {
    try {
      var vs = window.speechSynthesis.getVoices();
      voice = vs.filter(function (v) { return /^ja/i.test(v.lang); })[0] || null;
    } catch (e) { voice = null; }
  }
  if ('speechSynthesis' in window) {
    pickVoice();
    window.speechSynthesis.onvoiceschanged = pickVoice;
  }
  function say(text) {
    if (!('speechSynthesis' in window) || !text) return;
    try {
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(text);
      u.lang = 'ja-JP';
      if (voice) u.voice = voice;
      u.rate = 0.8;
      window.speechSynthesis.speak(u);
    } catch (e) { /* ignore */ }
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-say]');
    if (!t) return;
    if (t.classList.contains('kc') || t.classList.contains('wp')) t.classList.add('reveal');
    say(t.getAttribute('data-say'));
  });

  /* ---- romaji self-test mode ---- */
  var rb = document.getElementById('rom-toggle');
  if (rb) {
    rb.addEventListener('click', function () {
      var on = document.body.classList.toggle('hide-ro');
      rb.classList.toggle('on', on);
      rb.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (!on) document.querySelectorAll('.kc.reveal').forEach(function (c) { c.classList.remove('reveal'); });
    });
  }

  /* ---- vocabulary self-test mode (hide English meanings) ---- */
  var eb = document.getElementById('en-toggle');
  if (eb) {
    eb.addEventListener('click', function () {
      var on = document.body.classList.toggle('hide-en');
      eb.classList.toggle('on', on);
      eb.setAttribute('aria-pressed', on ? 'true' : 'false');
      if (!on) document.querySelectorAll('.wp.reveal').forEach(function (c) { c.classList.remove('reveal'); });
    });
  }
})();
