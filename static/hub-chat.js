/* HubChat: a small chat window (bottom right) for messaging accepted friends, hub pages only.
 * Text supports a safe subset of Markdown; images and files go to the private Supabase Storage bucket "chat" (10 MB each).
 * Messages are fetched with polling (about every 4 s while a conversation is open, 30 s for the unread badge otherwise). */
(function (w, d) {
  'use strict';
  var S = w.HubSocial, A = w.HubAuth;
  if (!S || !A || w.HubChat) return;
  if (/^\/quiz(\/|$)|^\/[a-z0-9_-]+\/quiz(\/|$)/i.test(location.pathname)) return;   // no chat while taking a quiz (mixed quiz or a subject's quiz)
  var MAXB = 10 * 1024 * 1024, BAD = /\.(exe|msi|bat|cmd|scr|com|vbs|js|jar|ps1|apk|dmg|sh)$/i, IMG = /^image\/(png|jpe?g|gif|webp)$/;
  var st = { moments: [], look: { t: 'default', b: 'none' }, editing: null, shown: null, open: false, cur: null, inbox: [], groups: [], panel: null, msgs: [], lastId: 0, unread: 0, pending: null, timer: 0, urls: {} };
  var root, $;
  function E(x) { return S.esc(x == null ? '' : String(x)); }

  /* ---------- markdown (escape first, then a small set of patterns) ---------- */
  function inline(t) {
    var codes = [];
    t = t.replace(/`([^`\n]+)`/g, function (m, c) { codes.push(c); return '\u0001' + (codes.length - 1) + '\u0001'; });
    t = t.replace(/\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer nofollow">$1</a>')
         .replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, '$1<a href="$2" target="_blank" rel="noopener noreferrer nofollow">$2</a>')
         .replace(/\*\*([^*\n]+)\*\*/g, '<b>$1</b>').replace(/__([^_\n]+)__/g, '<b>$1</b>')
         .replace(/(^|[^\w*])\*([^*\n]+)\*(?![\w*])/g, '$1<i>$2</i>').replace(/(^|[^\w_])_([^_\n]+)_(?![\w_])/g, '$1<i>$2</i>')
         .replace(/~~([^~\n]+)~~/g, '<s>$1</s>');
    return t.replace(/\u0001(\d+)\u0001/g, function (m, i) { return '<code>' + codes[+i] + '</code>'; });
  }
  function md(src) {
    var t = E(src);     // E() neutralises & < > and quotes, so nothing typed can break out of an attribute
    var blocks = [], out = [], lines, i, list = null;
    t = t.replace(/```(?:[a-z0-9+-]*)\n?([\s\S]*?)```/g, function (m, c) { blocks.push(c.replace(/\n$/, '')); return '\u0002' + (blocks.length - 1) + '\u0002'; });
    lines = t.split('\n');
    function closeList() { if (list) { out.push('</' + list + '>'); list = null; } }
    for (i = 0; i < lines.length; i++) {
      var L = lines[i], m;
      if ((m = /^\u0002(\d+)\u0002$/.exec(L.trim()))) { closeList(); out.push('<pre><code>' + blocks[+m[1]] + '</code></pre>'); }
      else if ((m = /^\s*[-*]\s+(.*)$/.exec(L))) { if (list !== 'ul') { closeList(); out.push('<ul>'); list = 'ul'; } out.push('<li>' + inline(m[1]) + '</li>'); }
      else if ((m = /^\s*\d+[.)]\s+(.*)$/.exec(L))) { if (list !== 'ol') { closeList(); out.push('<ol>'); list = 'ol'; } out.push('<li>' + inline(m[1]) + '</li>'); }
      else if ((m = /^&gt;\s?(.*)$/.exec(L))) { closeList(); out.push('<blockquote>' + inline(m[1]) + '</blockquote>'); }
      else if ((m = /^#{1,3}\s+(.*)$/.exec(L))) { closeList(); out.push('<b>' + inline(m[1]) + '</b><br>'); }
      else { closeList(); out.push(inline(L) + (i < lines.length - 1 ? '<br>' : '')); }
    }
    closeList();
    return out.join('').replace(/\u0002(\d+)\u0002/g, function (m, k) { return '<pre><code>' + blocks[+k] + '</code></pre>'; });
  }

  /* ---------- groups: a conversation key 'g:<id>' selects a group, anything else is a friend's username ---------- */
  function gid() { return st.cur && st.cur.slice(0, 2) === 'g:' ? +st.cur.slice(2) : 0; }
  function grp(id) { return st.groups.filter(function (g) { return g.id === id; })[0]; }
  function fetchThread(u) { return u.slice(0, 2) === 'g:' ? S.rpc('group_thread', { p_id: +u.slice(2), p_limit: 60 }) : S.rpc('social_thread', { p_with: u, p_after: 0, p_limit: 60 }); }

  /* ---------- helpers ---------- */
  function client() { return A.getClient().then(function (c) { if (!c) throw new Error('not_signed_in'); return c; }); }
  function size(n) { return n >= 1048576 ? (n / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB'; }
  function when(iso) {
    var t = new Date(iso), n = new Date(), hm = t.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    return t.toDateString() === n.toDateString() ? hm : t.toLocaleDateString([], { day: 'numeric', month: 'short' }) + ' ' + hm;
  }
  function signed(path, name, dl) {
    var key = path + (dl ? '|dl' : ''), c = st.urls[key];
    if (c && c.exp > Date.now()) return Promise.resolve(c.url);
    return client().then(function (cl) { return cl.sb.storage.from('chat').createSignedUrl(path, 3600, dl ? { download: name || true } : undefined); })
      .then(function (r) { if (r.error || !r.data) throw r.error || new Error('url'); st.urls[key] = { url: r.data.signedUrl, exp: Date.now() + 3300000 }; return r.data.signedUrl; });
  }

  /* ---------- rendering ---------- */
  function mount() {
    if (root) return;
    root = d.createElement('div'); root.id = 'hc'; root.hidden = true;
    root.innerHTML = '<button class="hc-fab" type="button" aria-label="Open chat" aria-expanded="false"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/></svg><span class="hc-badge" hidden></span></button>' +
      '<section class="hc-panel" hidden aria-label="Chat"><header class="hc-head"><button type="button" class="hc-back" hidden aria-label="Back to friends">‹</button><div class="hc-title">Chat</div><button type="button" class="hc-x" aria-label="Close chat">×</button></header><div class="hc-body"></div>' +
      '<form class="hc-form" hidden><div class="hc-att" hidden></div><div class="hc-row"><label class="hc-clip" title="Attach an image or file (10 MB)"><input type="file" hidden><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.4 11.1-9.2 9.2a6 6 0 0 1-8.5-8.5l9.2-9.2a4 4 0 0 1 5.7 5.7l-9.2 9.2a2 2 0 0 1-2.8-2.8l8.5-8.5"/></svg></label><button type="button" class="hc-emo" aria-label="Emoji" title="Emoji">😊</button><textarea rows="1" maxlength="2000" placeholder="Message (Markdown works)" aria-label="Message"></textarea><button class="hc-send" type="submit" aria-label="Send"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></button></div><div class="hc-err" role="alert"></div></form></section>';
    d.body.appendChild(root);
    $ = function (s) { return root.querySelector(s); };
    $('.hc-fab').onclick = function () { toggle(!st.open); };
    bindMsgs($('.hc-body'));
    $('.hc-x').onclick = function () { toggle(false); };
    $('.hc-back').onclick = function () { closeSheet(); st.cur = null; renderAll(); refreshInbox(); };
    var f = $('.hc-form'), ta = f.querySelector('textarea'), fi = f.querySelector('input[type=file]');
    f.onsubmit = function (e) { e.preventDefault(); send(); };
    ta.addEventListener('keydown', function (e) { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); send(); } });
    ta.addEventListener('input', function () { ta.style.height = 'auto'; ta.style.height = Math.min(110, ta.scrollHeight) + 'px'; });
    f.querySelector('.hc-emo').onclick = function (e) { e.stopPropagation(); emojiPicker(f, ta, e.currentTarget); };
    fi.onchange = function () { var file = fi.files[0]; fi.value = ''; if (file) attach(file); };
    f.addEventListener('paste', function (e) { var it = (e.clipboardData || {}).files; if (it && it[0]) { e.preventDefault(); attach(it[0]); } });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && st.open) toggle(false); });
    /* right-click / long-press a friend's name to see their card */
    var who = function (t) { var el = t.closest && t.closest('[data-who],.hc-item[data-u]'); return el ? [el, el.getAttribute('data-who') || el.getAttribute('data-u')] : null; };
    d.addEventListener('contextmenu', function (e) { var x = who(e.target); if (!x || !x[1]) return; e.preventDefault(); S.showCardFor(x[0], x[1]); });
    var lp; d.addEventListener('touchstart', function (e) { var x = who(e.target); if (!x) return; lp = setTimeout(function () { S.showCardFor(x[0], x[1]); }, 600); }, { passive: true });
    ['touchend', 'touchmove', 'touchcancel'].forEach(function (ev) { d.addEventListener(ev, function () { clearTimeout(lp); }, { passive: true }); });
  }
  /* presence: online dot, "last seen" text */
  function seenTxt(o) {
    if (!o) return '';
    if (o.online) return 'Online';
    if (!o.last_seen) return '';
    var s = Math.max(0, (Date.now() - new Date(o.last_seen).getTime()) / 1000), t = new Date(o.last_seen), same = t.toDateString() === new Date().toDateString();
    if (s < 3600) return 'Last seen ' + Math.max(1, Math.round(s / 60)) + ' min ago';
    if (same) return 'Last seen today at ' + t.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    if (s < 172800 && new Date(Date.now() - 864e5).toDateString() === t.toDateString()) return 'Last seen yesterday at ' + t.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
    return 'Last seen ' + t.toLocaleDateString([], { day: 'numeric', month: 'short' }) + ' at ' + t.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  }
  function avp(o, size) { return '<span class="hc-avw">' + S.avatar(o, size) + (o && o.online ? '<i class="hc-dot" title="Online"></i>' : '') + '</span>'; }
  function paintHead() {
    var cur = st.cur, t = $('.hc-title'); if (!cur || !t) return;
    if (gid()) { t.removeAttribute('data-who'); var gg = grp(gid()) || { name: 'Group' }; t.innerHTML = '<span class="hc-gav hc-gs">👥</span> <span class="hc-tt">' + E(gg.name) + '<small class="hc-sub">' + (gg.members || 0) + ' members' + (gg.online ? ' · <b class="hc-on">' + gg.online + ' online</b>' : '') + '</small></span> <button type="button" class="hc-gi" aria-label="Group info and members" title="Members">ⓘ</button>'; $('.hc-gi').onclick = function () { groupInfo(); }; }
    else { var f = st.inbox.filter(function (x) { return x.username === cur; })[0] || { username: cur }, sn = seenTxt(f);
      t.setAttribute('data-who', f.username); t.innerHTML = avp(f, 24) + ' <span class="hc-tt">' + E(f.display_name || f.username) + (sn ? '<small class="hc-sub' + (f.online ? ' hc-on' : '') + '">' + sn + '</small>' : '') + '</span>'; }
  }
  function renderAll() {
    var cur = st.cur, body = $('.hc-body'), form = $('.hc-form');
    $('.hc-back').hidden = !cur; form.hidden = !cur;
    if (!cur) {
      $('.hc-title').textContent = 'Chat';
      body.className = 'hc-body hc-list';
      var rows = st.groups.map(function (g) { return { g: g, at: g.last_at || '' }; }).concat(st.inbox.map(function (f) { return { f: f, at: f.last_at || '' }; }));
      rows.sort(function (a, b) { return a.at < b.at ? 1 : a.at > b.at ? -1 : 0; });
      var nbar = ('Notification' in w && Notification.permission === 'default' && !localStorage.getItem('hub.notif.skip')) ? '<div class="hc-nbar">🔔 <span>Get a notification when a message arrives?</span><button type="button" class="hc-non">Turn on</button><button type="button" class="hc-noff" aria-label="Not now">✕</button></div>' : '';
      body.innerHTML = nbar + '<button type="button" class="hc-item hc-newg"><span class="hc-gav">＋</span><span class="hc-meta"><b>New group</b><small>Chat with several friends</small></span></button>' +
      (rows.length ? rows.map(function (r) {
        if (r.g) { var g = r.g, gp = g.last_at && g.last_body != null ? (g.last_kind === 'sys' ? '' : (g.last_mine ? 'You: ' : (g.last_by ? g.last_by.split(' ')[0] + ': ' : ''))) + (g.last_att && !g.last_body ? '📎 Attachment' : g.last_body) : 'No messages yet';
          return '<button type="button" class="hc-item" data-g="' + g.id + '"><span class="hc-gav">👥</span><span class="hc-meta"><b>' + E(g.name) + (g.online ? ' <span class="hc-on hc-onn">● ' + g.online + ' online</span>' : '') + '</b><small>' + E(gp) + '</small></span>' + (g.unread ? '<span class="hc-n">' + g.unread + '</span>' : '') + '</button>'; }
        var f = r.f, prev = f.last_at ? (f.last_mine ? 'You: ' : '') + (f.last_att && !f.last_body ? '📎 Attachment' : f.last_body) : 'Say hello';
        return '<button type="button" class="hc-item" data-u="' + E(f.username) + '">' + avp(f, 38) + '<span class="hc-meta"><b>' + E(f.display_name || f.username) + '</b><small>' + E(prev) + (f.online ? '' : (f.last_seen ? ' · ' + E(seenTxt(f).replace('Last seen ', '')) : '')) + '</small></span>' + (f.unread ? '<span class="hc-n">' + f.unread + '</span>' : '') + '</button>';
      }).join('') : '<p class="hc-empty">Add friends on the <a href="/social#friends">Friends tab</a> to start chatting.</p>');
      [].forEach.call(body.querySelectorAll('.hc-item[data-u]'), function (b) { b.onclick = function () { openThread(b.dataset.u); }; });
      [].forEach.call(body.querySelectorAll('.hc-item[data-g]'), function (b) { b.onclick = function () { openThread('g:' + b.dataset.g); }; });
      body.querySelector('.hc-newg').onclick = newGroup;
      var nb = body.querySelector('.hc-non'); if (nb) { nb.onclick = function () { nAsk(); }; body.querySelector('.hc-noff').onclick = function () { try { localStorage.setItem('hub.notif.skip', '1'); } catch (e) {} renderAll(); }; }
    } else {
      paintHead();
      body.className = 'hc-body hc-thread';
      body.innerHTML = '<div class="hc-msgs"></div>'; renderMsgs(true);
    }
    renderBadge();
  }
  function who() { var f = st.inbox.filter(function (x) { return x.username === st.cur; })[0] || {}; return f.display_name || f.username || 'them'; }
  function gerund(ak, d) {
    d = d || {};
    if (ak === 'level') return 'reaching level ' + d.level;
    if (ak === 'title') return 'earning the \u201c' + ((S.ACH[d.k] || [d.k])[0]) + '\u201d title';
    if (ak === 'streak') return 'a ' + d.days + '-day streak';
    if (ak === 'chest') return 'finding a ' + d.rarity + ' reward in the daily chest';
    if (ak === 'league') return 'moving up to ' + ((w.HubIcons.LEAGUES[d.tier] || {}).n || '') + ' in the ' + ({ day: 'daily', week: 'weekly', month: 'monthly' }[d.ladder] || '') + ' league';
    return 'that';
  }
  function moment(mo) {
    var d = mo.data || {}, ak = mo.kind, t = who(), line =
      ak === 'level' ? '<b>' + E(t) + '</b> reached <b>level ' + E(d.level) + '</b> 🎉' :
      ak === 'title' ? '<b>' + E(t) + '</b> earned the title <b>\u201c' + E((S.ACH[d.k] || [d.k])[0]) + '\u201d</b> 🏆' :
      ak === 'streak' ? '<b>' + E(t) + '</b> hit a <b>' + E(d.days) + '-day streak</b> 🔥' :
      ak === 'chest' ? '<b>' + E(t) + '</b> found a <b>' + E(d.rarity) + '</b> reward in the daily chest 🎁' :
      '<b>' + E(t) + '</b> moved up to <b>' + E((w.HubIcons.LEAGUES[d.tier] || {}).n) + '</b> in the ' + ({ day: 'daily', week: 'weekly', month: 'monthly' }[d.ladder] || '') + ' league ⬆';
    return '<div class="hc-mo" data-act="' + mo.id + '"><div>' + line + '</div><div class="hc-mob"><button type="button" data-k="cheer"' + (mo.cheered ? ' disabled' : '') + '>' + (mo.cheered ? '🎉 Cheered' : '🎉 Cheer') + '</button><button type="button" data-k="nudge"' + (mo.nudged ? ' disabled' : '') + '>' + (mo.nudged ? '👊 Nudged' : '👊 Nudge') + '</button></div></div>';
  }
  function cheerHTML(m) {
    var mt = m.meta || {}, g = gerund(mt.ak, mt.ad), n = who(), line;
    if (mt.k === 'nudge') line = m.mine ? '👊 You nudged <b>' + E(n) + '</b> (' + E(g) + '): keep it going!' : '👊 <b>' + E(n) + '</b> nudged you (' + E(g) + '): your move!';
    else line = m.mine ? '🎉 You cheered <b>' + E(n) + '</b> for ' + E(g) : '🎉 <b>' + E(n) + '</b> cheered you for ' + E(g);
    return '<div class="hc-sys" data-id="' + m.id + '">' + line + '<small>' + when(m.at) + '</small></div>';
  }
  function msgHTML(m) {
    if (m.kind === 'cheer') return cheerHTML(m);
    if (m.kind === 'sys') return '<div class="hc-sys" data-id="' + m.id + '">' + E(m.body) + '<small>' + when(m.at) + '</small></div>';
    var h = '';
    if (m.deleted) h = '<i class="hc-gone">Message removed</i>';
    else {
      if (m.att) {
        var a = m.att;
        if (IMG.test(a.type)) h += '<a class="hc-img" data-path="' + E(a.path) + '" data-name="' + E(a.name) + '" href="#" aria-label="Open image ' + E(a.name) + '"><span class="hc-ph">Loading image…</span></a>';
        else h += '<a class="hc-file" data-path="' + E(a.path) + '" data-name="' + E(a.name) + '" href="#" download>📎 <b>' + E(a.name) + '</b><small>' + size(a.size || 0) + '</small></a>';
      }
      if (m.body) h += '<div class="hc-md">' + md(m.body) + '</div>';
    }
    var rx = (m.reactions || []).map(function (r) { return '<button type="button" class="hc-rxp' + (r.mine ? ' me' : '') + '" data-e="' + E(r.e) + '" title="' + (r.mine ? 'Remove your reaction' : 'React with ' + E(r.e)) + '">' + E(r.e) + (r.n > 1 ? '<small>' + r.n + '</small>' : '') + '</button>'; }).join('');
    return '<div class="hc-r ' + (m.mine ? 'mine' : 'theirs') + (st.shown === m.id ? ' show' : '') + '" data-id="' + m.id + '">' + (m.from && !m.mine ? '<div class="hc-from" data-who="' + E(m.from.username) + '">' + E(m.from.display_name || m.from.username) + '</div>' : '') + '<div class="hc-m ' + (m.mine ? 'mine' : 'theirs') + '"' + theirAttr(m) + '>' + h + '</div>' + (rx ? '<div class="hc-rx">' + rx + '</div>' : '') +
      '<div class="hc-t">' + (m.deleted ? '' : '') + when(m.at) + (m.edited && !m.deleted ? ' · edited' : '') + (m.mine && !m.deleted && m.read && !gid() ? ' · seen' : '') + '</div></div>';
  }

  /* a run of 3+ friend moments in a row (a busy day) collapses into one scrollable frame with cheer-all / nudge-all */
  function digest(items) {
    var out = [], run = [];
    function flush() {
      if (run.length >= 3) {
        var todoC = run.filter(function (x) { return !x[2].cheered; }).length, todoN = run.filter(function (x) { return !x[2].nudged; }).length;
        out.push([run[0][0], '<div class="hc-dg" data-n="' + run.length + '"><div class="hc-dgh"><b>' + run.length + ' friend moments</b><span class="hc-dgb">' +
          '<button type="button" data-all="cheer"' + (todoC ? '' : ' disabled') + '>' + (todoC ? '🎉 Cheer all' : '🎉 All cheered') + '</button><button type="button" data-all="nudge"' + (todoN ? '' : ' disabled') + '>' + (todoN ? '👊 Nudge all' : '👊 All nudged') + '</button></span></div>' +
          '<div class="hc-dgl">' + run.map(function (x) { return x[1]; }).join('') + '</div></div>']);
      } else run.forEach(function (x) { out.push(x); });
      run = [];
    }
    items.forEach(function (x) { if (x[2]) run.push(x); else { flush(); out.push(x); } });
    flush(); return out;
  }
  function cheerAll(kind, btn) {
    var todo = (st.moments || []).filter(function (m) { return !(kind === 'nudge' ? m.nudged : m.cheered); }), u = st.cur;
    var n = 0; btn.disabled = true;
    (function next() {
      var m = todo.shift(); if (!m || st.cur !== u) { btn.textContent = (n ? (kind === 'nudge' ? '👊 Nudged ' : '🎉 Cheered ') + n : btn.textContent); renderMsgs(true); refreshInbox(); return; }
      S.cheer(u, m.id, kind).then(function (msg) { st.msgs.push(msg); st.lastId = Math.max(st.lastId, msg.id); m[kind === 'nudge' ? 'nudged' : 'cheered'] = true; n++; btn.textContent = '… ' + n; next(); },
        function (er) { err(S.friendly(er)); if (/already_sent/.test(String(er && er.message || er))) { m[kind === 'nudge' ? 'nudged' : 'cheered'] = true; next(); } else { btn.disabled = false; renderMsgs(true); } });
    })();
  }
  function renderMsgs(scroll) {
    var box = $('.hc-msgs'); if (!box) return;
    if (st.editing) return;
    var near = box.scrollHeight - box.scrollTop - box.clientHeight < 80 || scroll;
    var first = st.msgs.length >= 60 ? new Date(st.msgs[0].at).getTime() : 0, items = st.msgs.map(function (m) { return [new Date(m.at).getTime(), msgHTML(m)]; })
      .concat((st.moments || []).filter(function (mo) { return new Date(mo.ts).getTime() >= first; }).map(function (mo) { return [new Date(mo.ts).getTime(), moment(mo), mo]; }));
    items.sort(function (a, b) { return a[0] - b[0]; });
    items = digest(items);
    box.dataset.hcbg = st.look.b === 'none' ? '' : st.look.b;
    box.innerHTML = items.length ? items.map(function (x) { return x[1]; }).join('') : '<p class="hc-empty">No messages yet. Say hi 👋</p>';
    [].forEach.call(box.querySelectorAll('.hc-img'), function (a) {
      signed(a.dataset.path).then(function (u) { a.innerHTML = '<img src="' + E(u) + '" alt="' + E(a.dataset.name) + '" loading="lazy">'; a.href = u; a.onclick = function (ev) { ev.preventDefault(); preview({ kind: 'img', url: u, name: a.dataset.name, path: a.dataset.path }); }; if (near) box.scrollTop = box.scrollHeight; }, function () { a.innerHTML = '<span class="hc-ph">Image unavailable</span>'; });
    });
    [].forEach.call(box.querySelectorAll('.hc-file'), function (a) { a.onclick = function (e) {
      e.preventDefault(); var nm = a.dataset.name || '', kind = fileKind(nm);
      if (kind) { signed(a.dataset.path).then(function (u) { preview({ kind: kind, url: u, name: nm, path: a.dataset.path }); }, function () { a.querySelector('small').textContent = 'unavailable'; }); return; }
      signed(a.dataset.path, nm, true).then(function (u) { location.assign(u); }, function () { a.querySelector('small').textContent = 'unavailable'; }); }; });
    if (near) box.scrollTop = box.scrollHeight;
  }
  function renderBadge() {
    var n = st.inbox.concat(st.groups).reduce(function (a, f) { return a + (f.unread || 0); }, 0), b = $('.hc-badge');
    st.unread = n; b.hidden = !n; b.textContent = n > 99 ? '99+' : n;
    var t0 = d.title.replace(/^\(\d+\+?\) /, ''); d.title = n ? '(' + n + ') ' + t0 : t0;                 // tab title shows the count
    [].forEach.call(d.querySelectorAll('a[href="/social"], a[href^="/social#"]'), function (a) { if (a.closest('.topbar')) { if (n) a.setAttribute('data-unread', n > 9 ? '9+' : n); else a.removeAttribute('data-unread'); } });
    var other = st.cur ? n - (gid() ? (grp(gid()) || {}).unread || 0 : (st.inbox.filter(function (f) { return f.username === st.cur; })[0] || {}).unread || 0) : 0, bk = $('.hc-back');
    bk.innerHTML = '‹' + (other > 0 ? '<span class="hc-n hc-nb">' + other + '</span>' : '');
    $('.hc-fab').setAttribute('aria-label', n ? 'Open chat, ' + n + ' unread' : 'Open chat');
  }
  function err(t) { var e = $('.hc-err'); e.textContent = t || ''; }

  /* ---------- message actions: right-click / long-press menu, reactions, edit, delete ---------- */
  /* ---------- emoji picker (message box) ---------- */
  function emojiPicker(form, ta, btn) {
    var old = form.querySelector('.hc-epick'); if (old) { old.remove(); return; }
    var p = document.createElement('div'); p.className = 'hc-epick'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Emoji');
    p.innerHTML = EMOJI.map(function (e) { return '<button type="button" data-e="' + E(e) + '">' + E(e) + '</button>'; }).join('');
    form.appendChild(p);
    p.addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return; ev.stopPropagation();
      var s0 = ta.selectionStart == null ? ta.value.length : ta.selectionStart, s1 = ta.selectionEnd == null ? s0 : ta.selectionEnd, e = b.dataset.e;
      if (ta.value.length + e.length > 2000) return;
      ta.value = ta.value.slice(0, s0) + e + ta.value.slice(s1); ta.selectionStart = ta.selectionEnd = s0 + e.length; ta.dispatchEvent(new Event('input')); ta.focus();
    });
    function away(ev) { if (!p.contains(ev.target) && ev.target !== btn) { p.remove(); document.removeEventListener('click', away, true); } }
    setTimeout(function () { document.addEventListener('click', away, true); }, 0);
  }

  /* ---------- file previews: images, text/markdown/code and PDFs open in a near full-screen overlay ---------- */
  var TXT = /\.(md|markdown|txt|csv|tsv|json|log|py|js|ts|html?|css|xml|ya?ml|ini|c|cpp|h|java|sql|sh|tex)$/i;
  function fileKind(name) { return /\.pdf$/i.test(name) ? 'pdf' : TXT.test(name) ? 'text' : ''; }
  function preview(o) {
    var old = document.getElementById('hc-pv'); if (old) old.remove();
    var ov = document.createElement('div'); ov.id = 'hc-pv'; ov.className = 'hc-pv'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Preview of ' + o.name);
    ov.innerHTML = '<div class="hc-pvbar"><b class="hc-pvn">' + E(o.name) + '</b><span class="hc-pvs"></span><a class="hc-pvdl" href="#">Download</a><button type="button" class="hc-pvx" aria-label="Close preview">×</button></div><div class="hc-pvbody"></div>';
    var body = ov.querySelector('.hc-pvbody');
    function close() { ov.remove(); document.removeEventListener('keydown', key, true); }
    function key(e) { if (e.key === 'Escape') { e.stopPropagation(); close(); } }
    ov.querySelector('.hc-pvx').onclick = close;
    ov.addEventListener('click', function (e) { if (e.target === ov || e.target === body) close(); });
    ov.querySelector('.hc-pvdl').onclick = function (e) { e.preventDefault(); signed(o.path, o.name, true).then(function (u) { location.assign(u); }); };
    document.addEventListener('keydown', key, true); document.body.appendChild(ov); ov.querySelector('.hc-pvx').focus();
    if (o.kind === 'img') { var im = new Image(); im.alt = o.name; im.className = 'hc-pvimg'; im.src = o.url; body.appendChild(im); }
    else if (o.kind === 'pdf') { body.innerHTML = '<iframe class="hc-pvfr" title="' + E(o.name) + '"></iframe>'; body.firstChild.src = o.url; }
    else {
      body.innerHTML = '<div class="hc-pvdoc"><p class="muted">Loading…</p></div>';
      fetch(o.url).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) {
        if (b.size > 2e6) throw 1; return b.text();
      }).then(function (t) {
        var d2 = body.firstChild, md_ = /\.(md|markdown)$/i.test(o.name);
        d2.innerHTML = md_ ? '<div class="hc-md">' + md(t) + '</div>' : '<pre class="hc-pvpre">' + E(t) + '</pre>';
      }).catch(function (e) { body.firstChild.innerHTML = '<p class="muted">' + (e === 1 ? 'This file is too large to preview. Use Download.' : 'Could not load a preview. Use Download.') + '</p>'; });
    }
  }

  var QUICK = ['👍', '❤️', '😂', '😮', '😢', '🙏'];
  var EMOJI = ('😀 😃 😄 😁 😆 😅 🤣 😂 🙂 🙃 😉 😊 😇 🥰 😍 🤩 😘 😗 😚 😋 😛 😜 🤪 😝 🤑 🤗 🤭 🤫 🤔 🤐 🤨 😐 😑 😶 😏 😒 🙄 😬 😮‍💨 🤥 😌 😔 😪 🤤 😴 😷 🤒 🤕 🤢 🤮 🤧 🥵 🥶 🥴 😵 🤯 🤠 🥳 😎 🤓 🧐 😕 😟 🙁 ☹️ 😮 😯 😲 😳 🥺 😦 😧 😨 😰 😥 😢 😭 😱 😖 😣 😞 😓 😩 😫 🥱 😤 😡 😠 🤬 😈 👿 💀 ☠️ 💩 🤡 👻 👽 🤖 ' +
    '👍 👎 👌 ✌️ 🤞 🤟 🤘 🤙 👈 👉 👆 👇 ☝️ ✋ 🤚 🖐 🖖 👋 🤝 🙏 ✍️ 💪 👏 🙌 👐 🤲 🫶 🫡 🫠 🫢 🫣 ' +
    '❤️ 🧡 💛 💚 💙 💜 🖤 🤍 🤎 💔 ❤️‍🔥 💕 💞 💓 💗 💖 💘 💝 💯 💢 💥 💫 💦 💨 🔥 ✨ ⭐ 🌟 ⚡ 🎉 🎊 🎈 🎁 🏆 🥇 🥈 🥉 ' +
    '📚 📖 📝 ✏️ 🧠 💡 🔬 🧪 🧮 📐 🌍 🌱 🌳 🌊 ☀️ 🌙 ☁️ ❄️ 🍎 🍕 🍔 🍟 🍿 🍩 🍪 ☕ 🍵 🥤 🍺 ' +
    '🐶 🐱 🐭 🐹 🐰 🦊 🐻 🐼 🐨 🐯 🦁 🐸 🐵 🙈 🙉 🙊 🐔 🐧 🐦 🦉 🦋 🐝 🐢 🐙 🐬 ' +
    '✅ ❌ ❓ ❗ ‼️ ⚠️ 🚀 ✈️ 🚗 ⚽ 🏀 🎮 🎧 🎵 🎶 💻 📱 ⏰ ⌛ 📌 📎 🔒 🔑 👀 👏 🤷 🤦 🙋 💃 🕺').split(' ').filter(function (x, i, a) { return x && a.indexOf(x) === i; });
  var menu = null;
  function closeMenu() { if (menu) { menu.remove(); menu = null; } }
  function findMsg(id) { return st.msgs.filter(function (m) { return m.id === id; })[0]; }
  function react(id, e) { closeMenu(); S.rpc(gid() ? 'group_react' : 'social_react', { p_id: id, p_emoji: e }).then(function () { return fetchThread(st.cur); }).then(function (r) { if (r) { st.msgs = r; renderMsgs(false); } }, function (x) { err(S.friendly(x)); }); }
  function place(el, x, y) {
    var pr = root.getBoundingClientRect(); el.style.visibility = 'hidden'; root.appendChild(el);
    var w = el.offsetWidth, h = el.offsetHeight, vw = d.documentElement.clientWidth, vh = d.documentElement.clientHeight;
    el.style.left = Math.max(6, Math.min(x, vw - w - 6)) + 'px'; el.style.top = Math.max(6, Math.min(y, vh - h - 6)) + 'px'; el.style.visibility = '';
  }
  function openMenu(id, x, y) {
    var m = findMsg(id); if (!m || m.deleted) return; closeMenu();
    menu = d.createElement('div'); menu.className = 'hc-menu'; menu.setAttribute('role', 'menu');
    menu.innerHTML = '<div class="hc-mrow" aria-label="React">' + QUICK.map(function (e) { return '<button type="button" data-e="' + E(e) + '" aria-label="React ' + E(e) + '">' + E(e) + '</button>'; }).join('') + '<button type="button" data-more="1" aria-label="More emoji" title="More">＋</button></div>' +
      (m.body ? '<button type="button" role="menuitem" data-a="copy">Copy text</button>' : '') +
      (m.mine && (m.body || m.att) ? '<button type="button" role="menuitem" data-a="edit">Edit</button>' : '') + (m.mine ? '<button type="button" role="menuitem" data-a="delete" class="danger">Delete</button>' : '');
    place(menu, x, y);
    menu.onclick = function (ev) {
      var b = ev.target.closest('button'); if (!b) return;
      if (b.dataset.e) return react(id, b.dataset.e);
      if (b.dataset.more) { var r = menu.getBoundingClientRect(); return openPicker(id, r.left, r.top); }
      closeMenu();
      if (b.dataset.a === 'copy') { try { navigator.clipboard.writeText(m.body); } catch (e) {} }
      else if (b.dataset.a === 'edit') startEdit(id);
      else if (b.dataset.a === 'delete') { if (!confirm('Delete this message for everyone?')) return;
        S.rpc(gid() ? 'group_delete_msg' : 'social_delete_msg', { p_id: id }).then(function () { m.deleted = true; m.body = ''; m.att = null; m.reactions = []; renderMsgs(false); }, function (x) { err(S.friendly(x)); }); }
    };
  }
  function openPicker(id, x, y) {
    closeMenu(); menu = d.createElement('div'); menu.className = 'hc-menu hc-picker';
    menu.innerHTML = EMOJI.map(function (e) { return '<button type="button" data-e="' + E(e) + '">' + E(e) + '</button>'; }).join('');
    place(menu, x - 40, y - 150); menu.onclick = function (ev) { var b = ev.target.closest('button'); if (b) react(id, b.dataset.e); };
  }
  function startEdit(id) {
    var m = findMsg(id), box = $('.hc-msgs'), row = box && box.querySelector('.hc-r[data-id="' + id + '"] .hc-m'); if (!m || !row) return;
    st.editing = id; row.classList.add('editing');
    row.innerHTML = '<textarea class="hc-edit" rows="2" maxlength="2000"></textarea><div class="hc-ea"><button type="button" data-x="cancel">Cancel</button><button type="button" data-x="save">Save</button></div>';
    var ta = row.querySelector('textarea'); ta.value = m.body || ''; ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length);
    function done() { st.editing = null; renderMsgs(false); }
    function save() {
      var v = ta.value.trim(); if (v === (m.body || '')) return done();
      S.rpc(gid() ? 'group_edit_msg' : 'social_edit_msg', { p_id: id, p_body: v }).then(function () { m.body = v; m.edited = true; done(); }, function (x) { err(S.friendly(x)); });
    }
    row.onclick = function (ev) { var b = ev.target.closest('button'); if (!b) return; ev.stopPropagation(); if (b.dataset.x === 'save') save(); else done(); };
    ta.onkeydown = function (ev) { if (ev.key === 'Enter' && !ev.shiftKey && !ev.isComposing) { ev.preventDefault(); save(); } else if (ev.key === 'Escape') { ev.stopPropagation(); done(); } };
  }
  function bindMsgs(body) {
    var lp = 0, sx = 0, sy = 0, suppress = 0;
    body.addEventListener('contextmenu', function (e) { var r = e.target.closest('.hc-r'); if (!r || st.editing) return; e.preventDefault(); openMenu(+r.dataset.id, e.clientX, e.clientY); });
    body.addEventListener('touchstart', function (e) { var r = e.target.closest('.hc-r'); if (!r || st.editing || e.touches.length !== 1) return; var t = e.touches[0]; sx = t.clientX; sy = t.clientY;
      clearTimeout(lp); lp = setTimeout(function () { suppress = Date.now(); openMenu(+r.dataset.id, sx, sy); }, 480); }, { passive: true });
    body.addEventListener('touchmove', function (e) { var t = e.touches[0]; if (Math.abs(t.clientX - sx) > 8 || Math.abs(t.clientY - sy) > 8) clearTimeout(lp); }, { passive: true });
    ['touchend', 'touchcancel'].forEach(function (n) { body.addEventListener(n, function () { clearTimeout(lp); }, { passive: true }); });
    body.addEventListener('click', function (e) {
      if (Date.now() - suppress < 700) { e.preventDefault(); return; }
      var all = e.target.closest('.hc-dgb button'); if (all && !all.disabled) { cheerAll(all.dataset.all, all); return; }
      var cb = e.target.closest('.hc-mo button');
      if (cb && !cb.disabled) { var mo = cb.closest('.hc-mo'), act = +mo.dataset.act, k = cb.dataset.k; cb.disabled = true;
        S.cheer(st.cur, act, k).then(function (msg) { st.msgs.push(msg); st.lastId = Math.max(st.lastId, msg.id); var x = st.moments.filter(function (y) { return y.id === act; })[0]; if (x) x[k === 'nudge' ? 'nudged' : 'cheered'] = true; renderMsgs(true); refreshInbox(); }, function (er) { cb.disabled = false; err(S.friendly(er)); });
        return; }
      var p = e.target.closest('.hc-rxp'), r = e.target.closest('.hc-r');
      if (p && r) return react(+r.dataset.id, p.dataset.e);
      if (r && !e.target.closest('a,textarea,button')) { var id = +r.dataset.id; st.shown = st.shown === id ? null : id; [].forEach.call(body.querySelectorAll('.hc-r.show'), function (x) { x.classList.remove('show'); }); if (st.shown) r.classList.add('show'); }
    });
    d.addEventListener('pointerdown', function (e) { if (menu && !menu.contains(e.target)) closeMenu(); }, true);
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu) { e.stopPropagation(); closeMenu(); } }, true);
  }

  /* ---------- data ---------- */
  /* ---------- notifications for unread messages ---------- */
  var NK = 'hub.notif', nseen = null, swReg = null;
  function nOn() { try { return localStorage.getItem(NK) !== 'off'; } catch (e) { return true; } }
  function nCan() { return 'Notification' in w && Notification.permission === 'granted' && nOn(); }
  function nSetup() { if ('serviceWorker' in navigator && !swReg) navigator.serviceWorker.register('/sw.js').then(function (r) { swReg = r; }, function () {}); }
  function nAsk() {
    if (!('Notification' in w)) return Promise.resolve('unsupported');
    try { localStorage.setItem(NK, 'on'); } catch (e) {}
    return Promise.resolve(Notification.requestPermission()).then(function (p) { if (p === 'granted') nSetup(); renderAll(); return p; });
  }
  function nShow(title, body, who, tag) {
    var o = { body: body, tag: tag, icon: '/static/apple-touch-icon.png', badge: '/static/favicon-32.png', data: { url: '/social', who: who } };
    try { if (swReg && swReg.showNotification) return swReg.showNotification(title, o); var n = new Notification(title, o); n.onclick = function () { w.focus(); n.close(); w.HubChat && w.HubChat.open(who); }; } catch (e) {}
  }
  function notifyNew() {
    var cur = {}, first = nseen === null;
    st.inbox.forEach(function (f) { cur['u:' + f.username] = [+f.unread || 0, f.display_name || f.username, f.last_att && !f.last_body ? '📎 Attachment' : f.last_body, f.username]; });
    st.groups.forEach(function (g) { cur['g:' + g.id] = [+g.unread || 0, g.name, (g.last_by ? g.last_by.split(' ')[0] + ': ' : '') + (g.last_att && !g.last_body ? '📎 Attachment' : g.last_body || ''), 'g:' + g.id]; });
    if (!first && nCan() && (document.hidden || !st.open)) {
      Object.keys(cur).forEach(function (k) { var c = cur[k], p = nseen[k] || 0; if (c[0] > p && !(st.open && st.cur && ((k === 'u:' + st.cur) || (gid() && k === 'g:' + gid())))) nShow(c[1], c[2] || 'New message', c[3], k); });
    }
    nseen = {}; Object.keys(cur).forEach(function (k) { nseen[k] = cur[k][0]; });
  }
  if (navigator.serviceWorker) navigator.serviceWorker.addEventListener('message', function (e) { if (e.data && e.data.type === 'open-chat' && e.data.who) open(e.data.who); });
  function refreshInbox() {
    return Promise.all([S.rpc('social_inbox'), S.rpc('group_inbox').catch(function () { return st.groups; })]).then(function (x) { st.inbox = x[0] || []; st.groups = x[1] || []; notifyNew(); if (!st.cur) renderAll(); else { renderBadge(); paintHead(); } }, function () {});
  }
  function openThread(u) {
    st.cur = u; st.msgs = []; st.lastId = 0; st.pending = null; st.editing = null; st.shown = null; st.moments = []; closeMenu(); renderAll(); err('');
    var att = $('.hc-att'); att.hidden = true; att.innerHTML = '';
    fetchThread(u).then(function (r) {
      if (st.cur !== u) return;
      st.msgs = r || []; st.lastId = st.msgs.length ? st.msgs[st.msgs.length - 1].id : 0; renderMsgs(true); markRead(); if (!gid()) loadMoments(u);
      $('.hc-form textarea').focus();
    }, function (e) { err(S.friendly(e)); });
  }
  function msig(a) { return JSON.stringify((a || []).map(function (x) { return [x.id, x.cheered, x.nudged]; })); }
  function loadMoments(u) { S.moments(u).then(function (r) { if (st.cur !== u || st.editing) return; if (msig(r) !== msig(st.moments)) { st.moments = r || []; renderMsgs(false); } }, function () {}); }
  function markRead() {
    var u = st.cur; if (!u) return;
    if (gid()) { var g0 = gid(); S.rpc('group_mark_read', { p_id: g0 }).then(function () { st.groups.forEach(function (g) { if (g.id === g0) g.unread = 0; }); renderBadge(); }); return; }
    S.rpc('social_mark_read', { p_with: u }).then(function () { st.inbox.forEach(function (f) { if (f.username === u) f.unread = 0; }); renderBadge(); });
  }
  function sig(a) { return JSON.stringify(a.map(function (m) { return [m.id, m.body, m.read, m.deleted, m.edited, (m.reactions || []).map(function (r) { return r.e + r.n + r.mine; }).join()]; })); }
  function poll() {
    if (d.hidden) return;
    st.tick = (st.tick || 0) + 1;
    if (st.open && st.cur) {
      var u = st.cur;
      fetchThread(u).then(function (r) {
        if (st.cur !== u || !r || st.editing) return;
        var fresh = r.filter(function (m) { return !st.msgs.some(function (x) { return x.id === m.id; }); });
        if (st.tick % 3 === 0 && !gid()) loadMoments(u);
        if (sig(r) !== sig(st.msgs)) { st.msgs = r; st.lastId = r.length ? r[r.length - 1].id : 0; renderMsgs(false); if (fresh.some(function (m) { return !m.mine && m.kind !== 'sys'; })) markRead(); }
      }, function () {});
      if (st.tick % 4 === 0) refreshInbox();
    } else if (st.open || st.tick % 8 === 0) refreshInbox();
  }
  function attach(file) {
    if (file.size > MAXB) { err('Files are limited to 10 MB.'); return; }
    if (BAD.test(file.name)) { err('That file type is not allowed.'); return; }
    err(''); var box = $('.hc-att'); box.hidden = false; box.innerHTML = '<span>⏳ Uploading ' + E(file.name) + '…</span>'; st.pending = { uploading: true };
    client().then(function (c) {
      var safe = file.name.replace(/[^\w.\- ]+/g, '_').slice(-80), path = c.user.id + '/' + Date.now() + '_' + safe;
      return c.sb.storage.from('chat').upload(path, file, { contentType: file.type || 'application/octet-stream', upsert: false }).then(function (r) {
        if (r.error) throw r.error; st.pending = { path: path, name: file.name.slice(-120), type: file.type || '', size: file.size };
        box.innerHTML = (IMG.test(file.type) ? '🖼 ' : '📎 ') + '<b>' + E(file.name) + '</b> <small>' + size(file.size) + '</small> <button type="button" class="hc-rm" aria-label="Remove attachment">×</button>';
        box.querySelector('.hc-rm').onclick = function () { st.pending = null; box.hidden = true; box.innerHTML = ''; };
      });
    }).catch(function (e) { st.pending = null; box.hidden = true; err(/not found|bucket/i.test((e && e.message) || '') ? 'File sharing is not set up yet (the "chat" storage bucket is missing).' : 'Upload failed: ' + ((e && e.message) || 'try again')); });
  }
  function send() {
    var ta = $('.hc-form textarea'), text = ta.value.replace(/\s+$/, ''), p = st.pending;
    if (p && p.uploading) { err('Wait for the upload to finish.'); return; }
    if (!text.trim() && !p) return;
    var btn = $('.hc-send'); btn.disabled = true; err('');
    S.rpc(gid() ? 'group_send' : 'social_send', Object.assign(gid() ? { p_id: gid() } : { p_to: st.cur }, { p_body: text, p_att: p ? { path: p.path, name: p.name, type: p.type, size: p.size } : null })).then(function (r) {
      btn.disabled = false;
      ta.value = ''; ta.style.height = 'auto'; st.pending = null; var a = $('.hc-att'); a.hidden = true; a.innerHTML = '';
      if (!st.msgs.some(function (m) { return m.id === r.id; })) st.msgs.push(r); st.lastId = Math.max(st.lastId, r.id); renderMsgs(true);
      refreshInbox();
    }, function (e) { btn.disabled = false; err(S.friendly(e)); });
  }

  /* ---------- group dialogs (new group, members / add / rename / leave) ---------- */
  function sheet(html) { st.panel = d.createElement('div'); st.panel.className = 'hc-sheet'; st.panel.innerHTML = html; $('.hc-panel').appendChild(st.panel); return st.panel; }
  function closeSheet() { if (st.panel) { st.panel.remove(); st.panel = null; } }
  function friendsPick(exclude) {
    var fr = st.inbox.filter(function (f) { return exclude.indexOf(f.username) < 0; });
    return fr.length ? fr.map(function (f) { return '<label class="hc-pick"><input type="checkbox" value="' + E(f.username) + '">' + S.avatar(f, 24) + '<span>' + E(f.display_name || f.username) + '</span></label>'; }).join('') : '<p class="hc-empty">No friends to add.</p>';
  }
  function newGroup() {
    var p = sheet('<h4>New group</h4><input class="hc-gname" maxlength="40" placeholder="Group name" aria-label="Group name"><div class="hc-picks">' + friendsPick([]) + '</div><div class="hc-err2" role="alert"></div><div class="hc-sa"><button type="button" data-x="cancel">Cancel</button><button type="button" class="hc-go" data-x="go">Create</button></div>');
    p.onclick = function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.x === 'cancel') return closeSheet();
      var names = [].map.call(p.querySelectorAll('.hc-picks input:checked'), function (i) { return i.value; }), nm = p.querySelector('.hc-gname').value.trim();
      if (!nm) { p.querySelector('.hc-err2').textContent = 'Give the group a name.'; return; }
      if (!names.length) { p.querySelector('.hc-err2').textContent = 'Pick at least one friend.'; return; }
      b.disabled = true;
      S.rpc('group_create', { p_name: nm, p_members: names }).then(function (r) { closeSheet(); return refreshInbox().then(function () { openThread('g:' + r.id); }); }, function (x) { b.disabled = false; p.querySelector('.hc-err2').textContent = S.friendly(x); });
    };
    p.querySelector('.hc-gname').focus();
  }
  function groupInfo() {
    var id = gid(); if (!id) return;
    S.rpc('group_info', { p_id: id }).then(function (g) {
      var p = sheet('<h4>' + E(g.name) + ' <small class="hc-sub hc-on">' + g.members.filter(function (m) { return m.online && !m.me; }).length + ' online</small></h4><div class="hc-mem">' + g.members.map(function (m) { return '<div class="hc-mrowi">' + avp(m, 26) + '<span>' + E(m.display_name || m.username) + (m.me ? ' (you)' : '') + (m.owner ? ' <small>· owner</small>' : '') + (m.me ? '' : (seenTxt(m) ? '<small class="hc-sub' + (m.online ? ' hc-on' : '') + '">' + seenTxt(m) + '</small>' : '')) + '</span>' + (g.owner && !m.me ? '<button type="button" data-rm="' + E(m.username) + '" aria-label="Remove ' + E(m.username) + '">Remove</button>' : '') + '</div>'; }).join('') + '</div>' +
        '<details class="hc-add"><summary>Add friends</summary><div class="hc-picks">' + friendsPick(g.members.map(function (m) { return m.username; })) + '</div><button type="button" data-x="add">Add selected</button></details>' +
        '<div class="hc-ren"><input class="hc-gname" maxlength="40" value="' + E(g.name) + '" aria-label="Group name"><button type="button" data-x="ren">Rename</button></div><div class="hc-err2" role="alert"></div>' +
        '<div class="hc-sa"><button type="button" class="danger" data-x="leave">Leave group</button><button type="button" data-x="cancel">Close</button></div>');
      function done() { closeSheet(); refreshInbox().then(function () { if (grp(id)) { renderAll(); openThread('g:' + id); } else { st.cur = null; renderAll(); } }); }
      function bad(x) { p.querySelector('.hc-err2').textContent = S.friendly(x); }
      p.onclick = function (e) {
        var b = e.target.closest('button'); if (!b) return;
        if (b.dataset.rm) return S.rpc('group_remove', { p_id: id, p_username: b.dataset.rm }).then(done, bad);
        var x = b.dataset.x;
        if (x === 'cancel') closeSheet();
        else if (x === 'ren') S.rpc('group_rename', { p_id: id, p_name: p.querySelector('.hc-gname').value }).then(done, bad);
        else if (x === 'add') { var n = [].map.call(p.querySelectorAll('.hc-picks input:checked'), function (i) { return i.value; }); if (n.length) S.rpc('group_add', { p_id: id, p_usernames: n }).then(done, bad); }
        else if (x === 'leave') { if (confirm('Leave this group?')) S.rpc('group_leave', { p_id: id }).then(function () { st.cur = null; closeSheet(); refreshInbox(); }, bad); }
      };
    }, function (e) { err(S.friendly(e)); });
  }

  /* ---------- open / close ---------- */
  function toggle(on) {
    st.open = on; $('.hc-panel').hidden = !on; $('.hc-fab').setAttribute('aria-expanded', on); root.classList.toggle('open', on);
    if (on) { if (!st.cur) refreshInbox().then(renderAll); else { renderAll(); } }
  }
  function open(u) { mount(); root.hidden = false; toggle(true); if (u) { var go = function () { openThread(u); }; if (st.inbox.length) go(); else refreshInbox().then(go); } }
  /* the other player's bubbles use the chat colour THEY picked */
  function theirAttr(m) {
    if (m.mine || m.kind === 'sys') return '';
    var k = m.th || (m.from && m.from.th), T = k && S.THEMES[k];
    if (!T) return '';
    return ' data-th="' + E(k) + '" style="--hct:' + E(T[1]) + '"';
  }
  function mixLight(hex) { var n = parseInt(hex.slice(1), 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255, f = function (c) { return Math.round(c + (255 - c) * 0.78); }; return 'rgb(' + f(r) + ',' + f(g) + ',' + f(b) + ')'; }
  function look(m) {
    var T = S.THEMES[m && m.chat_theme];
    if (root) { if (T && T[3]) root.dataset.thanim = T[3]; else delete root.dataset.thanim; }
    if (root) root.style.setProperty('--hcmine', T ? T[1] : ''); if (!T && root) root.style.removeProperty('--hcmine');
    /* the whole chat chrome (button, header, send, outlines) follows the chosen chat colour unless the player prefers the class colour */
    var useChat = !!T && S.chatUi && S.chatUi() === 'chat';
    if (root) { if (useChat) root.dataset.thui = '1'; else delete root.dataset.thui; }
    if (root) {
      if (useChat) {
        var solid = (T[1].match(/#[0-9a-f]{6}/i) || ['#2f6b4f'])[0];
        root.style.setProperty('--hcbg', T[1]); root.style.setProperty('--hcb', solid); root.style.setProperty('--hcline2', mixLight(solid));
      } else { root.style.removeProperty('--hcbg'); root.style.removeProperty('--hcb'); root.style.removeProperty('--hcline2'); }
    }
    var nb = (m && m.chat_bg && S.BGS[m.chat_bg]) ? m.chat_bg : 'none';
    if (nb !== st.look.b) { st.look.b = nb; if (root && st.cur) renderMsgs(false); }
  }
  function sync(m) {
    var on = !!(m && m.username);
    if (!on) { if (root) root.hidden = true; st.open = false; return; }
    mount(); root.hidden = false; look(m);
    if ('Notification' in w && Notification.permission === 'granted') nSetup();
    if (!st.timer) { refreshInbox(); st.timer = setInterval(poll, 4000); }
    if (!st.pt) { var pg = function () { if (!d.hidden && S.ping) S.ping().then(null, function () {}); }; pg(); st.pt = setInterval(pg, 45000); }
  }
  w.HubChat = { notify: { supported: 'Notification' in w, ask: nAsk, perm: function () { return 'Notification' in w ? Notification.permission : 'unsupported'; }, on: nOn, set: function (v) { try { localStorage.setItem(NK, v ? 'on' : 'off'); } catch (e) {} if (v && 'Notification' in w && Notification.permission === 'granted') nSetup(); } }, open: open, md: md, restyle: function (m) { if (m) look(m); } };
  d.addEventListener('hubsocial', function (e) { sync(e.detail); });
  d.addEventListener('visibilitychange', function () { if (!d.hidden && root && !root.hidden) poll(); });
  var c0 = null; try { c0 = JSON.parse(localStorage.getItem('hub.social.me') || 'null'); } catch (e) {}
  if (c0 && c0.username) sync(c0);
})(window, document);
