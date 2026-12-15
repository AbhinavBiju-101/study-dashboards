/* Friend duel arena: lobby, battle screen, result. The server decides everything; this file draws it. */
(function (w) {
  var S = w.HubSocial, I = w.HubIcons, C = w.HubChars, root = document.getElementById('arena'), code = root.dataset.code;
  var E = function (t) { return String(t == null ? '' : t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var LAND = [['meadow', 'Meadow'], ['desert', 'Desert'], ['night', 'Night forest'], ['snow', 'Snowfield'], ['volcano', 'Volcano']];
  var st = null, id = null, lastEv = 0, timer = null, chan = null, busy = false, view = null, viewRes = null, picked = null, notice = '', saveT = null, lastStatus = '', fxBusy = {}, deadQ = 0, deadT = 0, deadS = 0, stageBuilt = false, pose = { host: 'idle', guest: 'idle' }, big = false, curMode = null, mqL = w.matchMedia ? w.matchMedia('(orientation: landscape) and (max-height: 520px)') : { matches: false }, cardCache = {};

  /* ---------- landscapes ---------- */
  function scene(k) {
    var g = 'x' + k, sky = {
      meadow: ['#8fd3f4', '#e7f6ff'], desert: ['#f6c177', '#fde9c4'], night: ['#0f1b3d', '#33436e'], snow: ['#b9d4ea', '#f1f7fc'], volcano: ['#3a1a1a', '#b0432b']
    }[k], ground = { meadow: ['#6bb85a', '#4a9440'], desert: ['#e0b46a', '#c99645'], night: ['#2c5a46', '#1f4132'], snow: ['#eef4f9', '#cddae6'], volcano: ['#4a3a38', '#2d2321'] }[k], o = '';
    o += '<defs><linearGradient id="' + g + 's" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + sky[0] + '"/><stop offset="1" stop-color="' + sky[1] + '"/></linearGradient></defs><rect width="1000" height="400" fill="url(#' + g + 's)"/>';
    if (k === 'meadow') o += '<circle cx="820" cy="80" r="42" fill="#fff6bf"/><g fill="#fff" opacity=".9"><ellipse cx="200" cy="80" rx="70" ry="22"/><ellipse cx="250" cy="68" rx="46" ry="20"/><ellipse cx="620" cy="60" rx="60" ry="18"/></g><path d="M0 250Q160 170 330 240T640 215T1000 245V400H0Z" fill="#7cc46a"/><path d="M0 285Q200 225 420 280T1000 270V400H0Z" fill="#5fae4f"/>';
    if (k === 'desert') o += '<circle cx="180" cy="90" r="50" fill="#fff3c9"/><path d="M0 270Q180 200 360 262T720 240T1000 270V400H0Z" fill="#edc57e"/><path d="M0 300Q240 250 520 300T1000 290V400H0Z" fill="#dfae5f"/><g fill="#5f8f4a"><rect x="780" y="200" width="16" height="80" rx="8"/><rect x="760" y="226" width="12" height="34" rx="6"/><rect x="804" y="214" width="12" height="40" rx="6"/></g>';
    if (k === 'night') { o += '<circle cx="800" cy="80" r="36" fill="#f4f1d8"/><circle cx="814" cy="72" r="30" fill="#0f1b3d" opacity=".25"/><g fill="#fff">'; for (var i = 0; i < 28; i++) o += '<circle cx="' + ((i * 137) % 1000) + '" cy="' + ((i * 53) % 190 + 10) + '" r="' + (i % 3 ? 1.2 : 2) + '" opacity=".8"/>'; o += '</g><g fill="#183326"><path d="M60 270 100 140 140 270ZM130 280 175 170 220 280ZM820 275 870 130 920 275ZM900 280 940 180 985 280Z"/></g><path d="M0 285Q300 240 600 285T1000 270V400H0Z" fill="#2c5a46"/>'; }
    if (k === 'snow') o += '<path d="M0 230 140 110 260 210 380 130 520 240 700 100 860 220 1000 150V400H0Z" fill="#c8dbea"/><path d="M140 110 100 150 140 140 170 160ZM700 100 660 150 700 140 740 160Z" fill="#fff"/><path d="M0 285Q250 240 520 285T1000 275V400H0Z" fill="#eef4f9"/><g fill="#fff" opacity=".9">' + [60, 160, 270, 380, 470, 590, 690, 790, 880, 950].map(function (x, j) { return '<circle cx="' + x + '" cy="' + (30 + (j * 37) % 200) + '" r="3"/>'; }).join('') + '</g>';
    if (k === 'volcano') o += '<path d="M300 300 470 90H540L720 300Z" fill="#2a1a1a"/><path d="M470 90Q505 120 540 90 520 60 505 30 490 60 470 90Z" fill="#ff8a3d"/><g fill="#ff9a4d" opacity=".8"><circle cx="500" cy="40" r="7"/><circle cx="470" cy="60" r="4"/><circle cx="540" cy="52" r="5"/></g><path d="M0 285Q300 260 600 290T1000 270V400H0Z" fill="#3b2c2a"/><path d="M60 330Q200 315 330 340M600 345Q760 320 940 340" stroke="#ff7a2f" stroke-width="4" fill="none" opacity=".8"/>';
    o += '<rect y="300" width="1000" height="100" fill="' + ground[0] + '"/><rect y="352" width="1000" height="48" fill="' + ground[1] + '"/>';
    return '<svg viewBox="0 0 1000 400" preserveAspectRatio="xMidYMid slice" class="dl-bg" aria-hidden="true">' + o + '</svg>';
  }

  /* ---------- small pieces ---------- */
  function msg(t) { notice = t || ''; var el = document.getElementById('dlmsg'); if (el) el.textContent = notice; }
  function fail(e) { msg(S.friendly(e)); }
  function pcard(p, side, hp, max, name) {
    if (!p) return '<div class="dl-pc dl-wait" data-side="' + side + '"><div class="dl-wh">Waiting for your opponent…</div></div>';
    var t = I.tierInfo(p.cls, p.tier || 0), k = I.key(p.cls), col = I.CLASSES[k].c || t.color, ttl = p.title_key && S.ACH[p.title_key] ? S.ACH[p.title_key][0] : '';
    var pct = max ? Math.max(0, Math.round(hp / max * 100)) : 100;
    return '<div class="dl-pc" data-side="' + side + '" style="--pc:' + col + '"><svg class="dl-pat" viewBox="0 0 400 120" preserveAspectRatio="xMidYMid slice" aria-hidden="true">' + I.pattern(p.card_pattern || 'plain', 400, 120, 'd' + side) + '</svg>' +
      '<div class="dl-pi"><span class="dl-tb">' + I.tier(p.cls, p.tier || 0, 46) + '</span><div class="dl-pn"><b>' + E(p.display_name || p.username) + '</b><span>@' + E(p.username) + '</span><span>Lv ' + (p.level || 1) + ' · ' + E(t.name) + (ttl ? ' · <i>' + E(ttl) + '</i>' : '') + '</span></div></div>' +
      (hp == null ? '' : '<div class="dl-hp" data-hp="' + side + '"><i style="width:' + pct + '%"></i><em>' + hp + ' / ' + max + '</em></div>') + '</div>';
  }
  function fmt(ms) { var s = Math.max(0, Math.ceil(ms / 1000)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }

  /* ---------- lobby ---------- */
  function lobby() {
    var s = st.settings, host = st.side === 'host', link = location.origin + '/duel/' + st.code;
    var land = LAND.map(function (l) { return '<button type="button" class="dl-land' + (s.landscape === l[0] ? ' on' : '') + '" data-land="' + l[0] + '"' + (host ? '' : ' disabled') + '><span>' + scene(l[0]) + '</span><b>' + l[1] + '</b></button>'; }).join('');
    function sel(key, vals, lab) { return '<label class="dl-fld">' + lab + '<select data-set="' + key + '"' + (host ? '' : ' disabled') + '>' + vals.map(function (v) { return '<option value="' + v[0] + '"' + (+s[key] === v[0] ? ' selected' : '') + '>' + v[1] + '</option>'; }).join('') + '</select></label>'; }
    root.innerHTML = '<div class="page-head"><p class="eyebrow">Duel lobby</p><h1>' + (host ? 'Invite your opponent.' : 'Waiting for the host.') + '</h1><p class="lede">' + st.total + ' questions. Answer first and correctly to strike (or heal). Lowest HP loses.</p></div>' +
      '<div class="dl-row">' + pcard(st.host, 'host') + '<div class="dl-vs">VS</div>' + pcard(st.guest, 'guest') + '</div>' +
      '<div class="card dl-box"><h3>Invite link</h3><div class="dl-link"><input readonly id="dlink" value="' + E(link) + '"><button class="btn" id="dcopy">Copy</button><button class="btn" id="dshare">Share</button></div><div class="muted small">Code <b>' + E(st.code) + '</b>. Your friend needs to be signed in. You can also send it to a friend in chat below.</div><div id="dfr" class="dl-fr"></div></div>' +
      '<div class="card dl-box"><h3>Arena' + (host ? '' : ' <span class="muted small">(set by the host)</span>') + '</h3><div class="dl-lands">' + land + '</div><div class="dl-sets">' +
      sel('q_time', [[10, '10 s'], [15, '15 s'], [20, '20 s'], [30, '30 s'], [45, '45 s'], [60, '60 s']], 'Time per question') +
      sel('total_time', [[120, '2 min'], [180, '3 min'], [300, '5 min'], [600, '10 min'], [900, '15 min']], 'Total timer') +
      sel('hp', [[60, '60 HP (quick)'], [100, '100 HP'], [150, '150 HP (long)']], 'Health') + '</div></div>' +
      '<div class="dl-actions">' + (host ? '<button class="btn primary" id="dstart"' + (st.guest ? '' : ' disabled') + '>' + (st.guest ? 'Start duel ⚔️' : 'Waiting for opponent…') + '</button>' : '<span class="muted">The host starts the duel when ready.</span>') + '<button class="btn" id="dleave">Leave</button></div><div id="dlmsg" class="so-msg err">' + E(notice) + '</div>';
    var $ = function (x) { return document.getElementById(x); };
    $('dcopy').onclick = function () { var i = $('dlink'); i.select(); (navigator.clipboard ? navigator.clipboard.writeText(i.value) : Promise.reject()).catch(function () { document.execCommand('copy'); }); $('dcopy').textContent = 'Copied ✓'; };
    $('dshare').onclick = function () { if (navigator.share) navigator.share({ title: 'Duel me on Study Dashboards', url: link }).catch(function () {}); else $('dcopy').click(); };
    $('dleave').onclick = function () { S.rpc('duel_leave', { p_id: id }).then(function () { location.href = '/duel'; }, fail); };
    if (host) {
      var st0 = $('dstart'); st0.onclick = function () { st0.disabled = true; S.rpc('duel_start', { p_id: id }).then(function () { poll(); ping(); }, function (e) { fail(e); st0.disabled = false; }); };
      [].forEach.call(root.querySelectorAll('[data-land]'), function (b) { b.onclick = function () { save({ landscape: b.dataset.land }); }; });
      [].forEach.call(root.querySelectorAll('[data-set]'), function (x) { x.onchange = function () { var o = {}; o[x.dataset.set] = +x.value; save(o); }; });
    }
    if (host && !st.guest) friendsBox();
  }
  function save(o) {
    var s = Object.assign({}, st.settings, o); st.settings = s;
    [].forEach.call(root.querySelectorAll('[data-land]'), function (b) { b.classList.toggle('on', b.dataset.land === s.landscape); });
    S.rpc('duel_set', { p_id: id, p_settings: s }).then(ping, fail);
  }
  function friendsBox() {
    S.friends().then(function (l) {
      var f = (l || []).filter(function (x) { return x.status === 'accepted'; }).slice(0, 8), el = document.getElementById('dfr'); if (!el || !f.length) return;
      el.innerHTML = '<span class="muted small">Send the invite to:</span> ' + f.map(function (x) { return '<button class="chip" data-inv="' + E(x.username) + '">' + E(x.display_name || x.username) + '</button>'; }).join('');
      [].forEach.call(el.querySelectorAll('[data-inv]'), function (b) { b.onclick = function () { b.disabled = true; S.rpc('social_send', { p_to: b.dataset.inv, p_body: '⚔️ Duel me! ' + location.origin + '/duel/' + st.code, p_att: null }).then(function () { b.textContent = '✓ ' + b.textContent; }, fail); }; });
    }, function () {});
  }

  /* ---------- battle ---------- */
  /* Two layouts share the same element ids. 'classic' = page layout (compact cards on top, stage, question below; full profile cards
     at the sides on wide screens). 'arena' = full-viewport battle for phones in landscape and the Fullscreen button: fighters at the
     sides, the question in the middle between them. */
  function mode() { return big || mqL.matches ? 'arena' : 'classic'; }
  function hpbar(side) { var pct = st.hp_max ? Math.max(0, Math.round((side === 'host' ? st.hp_host : st.hp_guest) / st.hp_max * 100)) : 100, hp = side === 'host' ? st.hp_host : st.hp_guest; return '<div class="dl-hp' + (pct < 30 ? ' low' : '') + '" data-hp="' + side + '"><i style="width:' + pct + '%"></i><em>' + hp + ' / ' + st.hp_max + '</em></div>'; }
    function build() {
    stageBuilt = true; curMode = mode();
    var s = st.settings, h = st.host, g = st.guest, m = curMode;
    document.documentElement.classList.toggle('dl-lock', m === 'arena');
    if (m === 'arena') {
      root.innerHTML = '<div class="dl-arena" id="dstage">' + scene(s.landscape) + '<div class="dl-fx" id="dfx"></div>' +
        '<div class="dl-ar-bar"><span class="dl-clock" id="dclock">--:--</span><span class="dl-qn" id="dqn"></span><span class="dl-ar-btns"><button class="btn" id="dfs" title="' + (big ? 'Exit full screen' : 'Full screen') + '">' + (big ? '✕ Exit' : '⛶') + '</button><button class="btn" id="dff">Forfeit</button></span></div>' +
        '<div class="dl-ar-grid"><div class="dl-ar-s">' + pcard(h, 'host', st.hp_host, st.hp_max) + '<div class="dl-f dl-fl" id="fhost"></div></div>' +
        '<div class="dl-ar-m"><div class="card dl-q" id="dq"></div><div id="dlmsg" class="so-msg err"></div></div>' +
        '<div class="dl-ar-s">' + pcard(g, 'guest', st.hp_guest, st.hp_max) + '<div class="dl-f dl-fr2" id="fguest"></div></div></div><div class="dl-cd" id="dcd" hidden></div></div>';
    } else {
      root.innerHTML = '<div class="dl-classic"><aside class="dl-fc" data-side="host"><div class="dl-cardbox" id="cardhost"></div>' + hpbar('host') + '</aside><div class="dl-main">' +
        '<div class="dl-top">' + pcard(h, 'host', st.hp_host, st.hp_max) + '<div class="dl-mid"><div class="dl-clock" id="dclock">--:--</div><div class="dl-qn" id="dqn"></div></div>' + pcard(g, 'guest', st.hp_guest, st.hp_max) + '</div>' +
        '<div class="dl-stage" id="dstage">' + scene(s.landscape) + '<div class="dl-fx" id="dfx"></div><div class="dl-f dl-fl" id="fhost"></div><div class="dl-f dl-fr2" id="fguest"></div><div class="dl-cd" id="dcd" hidden></div></div>' +
        '<div class="card dl-q" id="dq"></div><div id="dlmsg" class="so-msg err"></div><div class="dl-actions"><button class="btn" id="dfs">⛶ Full screen</button><button class="btn" id="dff">Forfeit</button></div></div>' +
        '<aside class="dl-fc" data-side="guest"><div class="dl-cardbox" id="cardguest"></div>' + hpbar('guest') + '</aside></div>';
      ['host', 'guest'].forEach(function (sd) { fullCard(sd); });
    }
    setPose('host', 'idle'); setPose('guest', 'idle');
    document.getElementById('dff').onclick = function () { if (confirm('Forfeit this duel? You lose, and no XP is given.')) S.rpc('duel_leave', { p_id: id }).then(poll, fail); };
    document.getElementById('dfs').onclick = function () { setBig(!big); };
    if (view) paintQ();
  }
  function fullCard(side) {
    var p = st[side], box = document.getElementById('card' + side); if (!p || !box) return;
    var show = function (d) { var b = document.getElementById('card' + side); if (b && d) { b.innerHTML = S.cardSVG(d, '').replace('<svg ', '<svg class="dl-cardsvg" '); b.closest('.dl-classic').classList.add('has-full'); } };
    if (cardCache[p.username]) return show(cardCache[p.username]);
    S.rpc('social_card', { p_username: p.username }).then(function (d) { if (d) { cardCache[p.username] = d; show(d); } }, function () {});
  }
  function setBig(on) {
    big = !!on; var de = document.documentElement;
    try { if (big && de.requestFullscreen && !document.fullscreenElement) de.requestFullscreen().catch(function () {}); else if (!big && document.fullscreenElement && document.exitFullscreen) document.exitFullscreen(); } catch (e) {}
    relayout();
  }
  function relayout() {
    if (!st || !stageBuilt || st.status === 'lobby' || mode() === curMode) { if (st && st.status === 'lobby') document.documentElement.classList.remove('dl-lock'); if (curMode === 'arena' && document.getElementById('dfs')) { var b = document.getElementById('dfs'); b.textContent = big ? '✕ Exit' : '⛶'; } return; }
    build(); applyQ(); if (st.status === 'done') result();
  }
  if (mqL.addEventListener) mqL.addEventListener('change', relayout); else if (mqL.addListener) mqL.addListener(relayout);
  document.addEventListener('fullscreenchange', function () { if (!document.fullscreenElement && big) { big = false; relayout(); } });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && big && !document.fullscreenElement) setBig(false); });
  function fighter(side) { var p = st[side]; return C.svg(p.cls, p.tier || 0, pose[side], { size: 220, flip: side === 'guest', id: 'f' + side, cos: p.cos }); }
  function setPose(side, p) { pose[side] = p; var el = document.getElementById('f' + side); if (el && st[side]) el.innerHTML = fighter(side); }
  function float(side, text, cls) {
    var fx = document.getElementById('dfx'); if (!fx) return; var n = document.createElement('div'); n.className = 'dl-float ' + cls + ' ' + side; n.textContent = text; fx.appendChild(n); setTimeout(function () { n.remove(); }, 1400);
  }
  function playEvents(evs) {
    evs.forEach(function (e, n) {
      setTimeout(function () {
        if (st.status === 'done' && !document.getElementById('fhost')) return;
        var A = e.side, B = A === 'host' ? 'guest' : 'host', box = document.getElementById('dstage');
        if (e.kind === 'strike') {
          var cls = st[A] && I.key(st[A].cls), ranged = cls === 'archer' || cls === 'wizard';
          setPose(A, 'attack'); box && box.classList.add('shake-' + B);
          if (ranged) shoot(A, cls);
          setTimeout(function () { setPose(B, 'hit'); float(B, (e.crit ? 'CRIT -' : '-') + e.amount, e.crit ? 'crit' : 'dmg'); }, ranged ? 260 : 120);
          setTimeout(function () { setPose(A, 'idle'); setPose(B, 'idle'); box && box.classList.remove('shake-' + B); }, 900);
        } else if (e.kind === 'heal') { setPose(A, 'win'); float(A, (e.crit ? 'CRIT +' : '+') + e.amount, 'heal'); setTimeout(function () { setPose(A, 'idle'); }, 900); }
        else float('host', 'Nobody got it', 'miss');
        hpBars(e.hp_host, e.hp_guest);
        if (viewRes != null && view && e.idx === view.idx) { viewRes = { ans: e.ans, kind: e.kind, side: e.side }; paintQ(); }
      }, n * 700);
    });
  }
  function shoot(A, cls) {
    var fx = document.getElementById('dfx'); if (!fx) return; var n = document.createElement('div'); n.className = 'dl-shot ' + A + ' ' + cls; n.textContent = cls === 'archer' ? '➳' : '✦'; fx.appendChild(n); setTimeout(function () { n.remove(); }, 700);
  }
  function hpBars(a, b) {
    [['host', a], ['guest', b]].forEach(function (x) { [].forEach.call(root.querySelectorAll('[data-hp="' + x[0] + '"]'), function (el) { el.firstChild.style.width = Math.max(0, Math.round(x[1] / st.hp_max * 100)) + '%'; el.lastChild.textContent = x[1] + ' / ' + st.hp_max; el.classList.toggle('low', x[1] / st.hp_max < .3); }); });
  }
  function paintQ() {
    var el = document.getElementById('dq'); if (!el) return;
    if (!view) { el.innerHTML = '<div class="muted" style="text-align:center;padding:14px">Get ready…</div>'; return; }
    var q = view, done = viewRes != null, kindL = q.kind === 'heal' ? '<span class="dl-k heal">💚 Heal round: first correct restores your HP</span>' : '<span class="dl-k atk">⚔️ Attack round: first correct strikes</span>';
    var locked = q.locked || (picked != null && picked.idx === q.idx && picked.wrong);
    el.innerHTML = '<div class="dl-qh">' + kindL + '<span class="muted small">' + E(q.subject || '') + (q.section ? ' · ' + E(q.section) : '') + '</span></div><div class="dl-qt">' + E(q.text) + '</div><div class="dl-bar"><i id="dbar"></i></div>' +
      '<div class="dl-opts">' + q.options.map(function (o, i) {
        var c = ''; if (done && viewRes.ans === i) c = ' right'; else if (picked && picked.idx === q.idx && picked.c === i && picked.wrong) c = ' bad';
        return '<button class="dl-opt' + c + '" data-o="' + i + '"' + (done || locked || (picked && picked.idx === q.idx && !picked.wrong) ? ' disabled' : '') + '><kbd>' + 'ABCDEF'[i] + '</kbd><span>' + E(o) + '</span></button>';
      }).join('') + '</div><div class="dl-note">' + (done ? (viewRes.kind === 'miss' ? 'Nobody got it right in time.' : (viewRes.side === st.side ? 'You were first! ' : 'Your opponent was first. ')) : locked ? 'Wrong answer. You are locked out of this one' + (q.other_locked ? ', and so is your opponent.' : '. Your opponent can still answer.') : (q.other_locked ? 'Your opponent got it wrong. Answer now!' : 'Be fast and be right.')) + '</div>';
    [].forEach.call(el.querySelectorAll('[data-o]'), function (b) { b.onclick = function () { answer(+b.dataset.o); }; });
  }
  function answer(c) {
    if (!view || viewRes != null || busy) return; busy = true; var idx = view.idx;
    picked = { idx: idx, c: c, wrong: false }; paintQ();
    S.rpc('duel_answer', { p_id: id, p_idx: idx, p_choice: c }).then(function (r) {
      busy = false;
      if (r && r.accepted && r.correct === false) { picked.wrong = true; view.locked = true; }
      else if (r && !r.accepted) { picked = null; if (r.why === 'late') msg('Too slow. That question is over.'); }
      paintQ(); poll(); ping();
    }, function (e) { busy = false; picked = null; fail(e); paintQ(); });
  }
  function applyQ() {
    var q = st.q, cd = document.getElementById('dcd'); if (!cd) return;
    deadS = q ? Date.now() + q.starts_in : 0; deadQ = q ? Date.now() + q.left : 0; deadT = Date.now() + (st.time_left || 0);
    if (q && q.text != null && (!view || view.idx !== q.idx)) { view = q; viewRes = null; picked = null; msg(''); paintQ(); }
    else if (q && view && q.idx === view.idx) { view.locked = q.locked; view.other_locked = q.other_locked; if (q.locked) paintQ(); }
    document.getElementById('dqn').textContent = 'Question ' + Math.min(st.cur + 1, st.total) + ' of ' + st.total;
  }
  function tick() {
    var cd = document.getElementById('dcd'), clock = document.getElementById('dclock'); if (!clock || st.status !== 'active') return;
    clock.textContent = fmt(deadT - Date.now()); clock.classList.toggle('low', deadT - Date.now() < 30000);
    var s = deadS - Date.now(); cd.hidden = !(s > 0 && st.q);
    if (!cd.hidden) cd.textContent = st.cur === 0 && st.q && !view ? Math.ceil(s / 1000) : 'Next…';
    var bar = document.getElementById('dbar'); if (bar && view) bar.style.width = Math.max(0, Math.min(100, (deadQ - Date.now()) / (st.settings.q_time * 1000) * 100)) + '%';
  }

  /* ---------- result ---------- */
  function result() {
    var me = st.side, w2 = st.winner, win = w2 === me, draw = w2 === 'draw', why = { ko: 'Knockout!', time: 'Time ran out: higher HP wins.', questions: 'Out of questions: higher HP wins.', forfeit: 'A player left the duel.' }[st.result] || '';
    if (!document.getElementById('fhost')) { build(); applyQ(); }
    setPose('host', w2 === 'host' ? 'win' : draw ? 'idle' : 'lose'); setPose('guest', w2 === 'guest' ? 'win' : draw ? 'idle' : 'lose'); hpBars(st.hp_host, st.hp_guest);
    var st2 = document.getElementById('dstage'); if (st2 && !document.getElementById('dres')) {
      var d = document.createElement('div'); d.id = 'dres'; d.className = 'dl-res ' + (draw ? 'draw' : win ? 'win' : 'lose');
      d.innerHTML = '<h2>' + (draw ? 'Draw' : win ? 'Victory!' : 'Defeat') + '</h2><p>' + E(why) + '</p><p class="small">' + (st.result === 'forfeit' ? 'No XP for forfeited duels.' : draw ? '+25 XP' : win ? '+40 XP' : '+15 XP') + ' (up to 5 duels a day)</p><div><a class="btn primary" href="/duel">New duel</a> <a class="btn" href="/social">Back to friends</a></div>';
      st2.appendChild(d);
    }
    msg(''); var dq = document.getElementById('dq'); if (dq) dq.hidden = true; var ff = document.getElementById('dff'); if (ff) ff.hidden = true; var fb = document.getElementById('dfs'); if (fb && curMode === 'classic') fb.hidden = true;
  }

  /* ---------- loop ---------- */
  function ping() { try { if (chan) chan.send({ type: 'broadcast', event: 'p', payload: {} }); } catch (e) {} }
  function poll() {
    if (!id) return Promise.resolve();
    return S.rpc('duel_state', { p_id: id, p_after: lastEv }).then(function (s) {
      var prev = st; st = s; var evs = s.events || []; if (evs.length) lastEv = evs[evs.length - 1].id;
      if (s.status === 'lobby') { var sig = JSON.stringify([s.settings, s.guest && s.guest.username, s.total]); if (lastStatus !== 'lobby' || sig !== (poll.sig || '')) { poll.sig = sig; lobby(); } lastStatus = 'lobby'; return; }
      if (s.status === 'cancelled') { document.documentElement.classList.remove('dl-lock'); root.innerHTML = '<div class="card"><h2>Duel cancelled</h2><p class="muted">The host closed this lobby.</p><a class="btn primary" href="/duel">Start a new duel</a></div>'; stop(); return; }
      if (lastStatus !== 'active' && lastStatus !== 'done') { stageBuilt = false; }
      if (!stageBuilt) { build(); lastEv = 0; evs = s.events; }
      lastStatus = s.status; applyQ();
      if (s.status === 'active') { if (evs.length) playEvents(evs); }
      else if (s.status === 'done') { var fin = function () { result(); stop(true); }; if (evs.length) { playEvents(evs); setTimeout(fin, evs.length * 700 + 900); } else fin(); }
    }, function (e) { if (/duel_not_found/.test(e.message || '')) { root.innerHTML = '<div class="card"><h2>Duel not found</h2><p class="muted">' + E(S.friendly(e)) + '</p><a class="btn primary" href="/duel">Back</a></div>'; stop(); } });
  }
  function stop(keepTick) { clearInterval(timer); timer = null; if (!keepTick) clearInterval(stop.tk); }
  function loop() {
    clearInterval(timer); timer = setInterval(function () { if (!document.hidden || st) poll(); }, st && st.status === 'active' ? 1000 : 2000);
  }
  function realtime() {
    w.HubAuth.getClient().then(function (c) { if (!c || !c.sb.channel) return; chan = c.sb.channel('duel:' + id, { config: { broadcast: { self: false } } }); chan.on('broadcast', { event: 'p' }, function () { poll(); }); chan.subscribe(); }).catch(function () {});
  }
  function begin() {
    S.me().then(function (m) {
      if (m === undefined) { root.innerHTML = '<div class="card"><h2>Sign in to duel</h2><p class="muted" style="margin:8px 0 14px">Duels need an account so XP and results can be tracked.</p><button class="btn primary" id="si">Sign in with Google</button></div>'; document.getElementById('si').onclick = function () { HubAuth.signIn(); return false; }; return; }
      if (m === null) { root.innerHTML = '<div class="card"><h2>Create your profile first</h2><p class="muted" style="margin:8px 0 14px">Pick a username on the Friends page, then come back to this link.</p><a class="btn primary" href="/social">Open Friends</a></div>'; return; }
      S.rpc('duel_join', { p_code: code }).then(function (r) { id = r.id || r; realtime(); poll().then(function () { loop(); }); ping(); setInterval(function () { if (st && st.status === 'active') { loop(); } }, 5000); stop.tk = setInterval(tick, 100); }, function (e) { root.innerHTML = '<div class="card"><h2>Cannot join</h2><p class="muted">' + E(S.friendly(e)) + '</p><a class="btn primary" href="/duel">Back</a></div>'; });
    });
  }
  document.addEventListener('keydown', function (e) { if (st && st.status === 'active' && view && !/input|select|textarea/i.test(e.target.tagName)) { var k = (e.key || '').toUpperCase(), i = '1234'.indexOf(k); if (i < 0) i = 'ABCD'.indexOf(k); if (i >= 0 && i < view.options.length) answer(i); } });
  HubAuth.init().then(function () { if (!begin.done) { begin.done = true; begin(); } });
})(window);
