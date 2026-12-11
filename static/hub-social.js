/* HubSocial: XP, levels, classes, titles, leagues, friends and activity, on top of the Supabase functions in supabase/social.sql.
 * Everything here is optional: anonymous visitors, or a site without Supabase, never load or see any of it.
 * XP itself is awarded by the database when a quiz is saved; this file only reads it and shows it. */
(function (w) {
  'use strict';
  if (w.HubSocial) return;
  var CK = 'hub.social.me', memo, memoSet = false, memoT = 0, listeners = [];

  var MSG = { username_taken: 'That username is already taken.', bad_username: 'Usernames are 3–20 letters, numbers or underscores.', profile_exists: 'You already have a profile.', not_found: 'No one with that username can be found.',
    self: "That's you.", too_many_requests: 'You have too many pending requests. Wait for some to be answered.', too_many_friends: 'Friend limit reached.', not_signed_in: 'Please sign in first.', no_profile: 'Create your profile first.' };

  function friendly(e) { var m = (e && e.message) || String(e); for (var k in MSG) if (m.indexOf(k) >= 0) return MSG[k]; return /function .* does not exist|schema cache|could not find the function/i.test(m) ? 'The social database setup is missing: run supabase/social.sql in Supabase.' : m; }
  function tz() { return -new Date().getTimezoneOffset(); }

  /* ---------- pure helpers ---------- */
  var I = w.HubIcons;
  var ACH = {   // accomplishments ("titles"): key -> [name, how to earn, icon glyph]
    first_steps: ['First Steps', 'Earn XP from your first quiz', '🌱'], streak_3: ['Warming Up', 'Reach a 3-day streak', '🔥'], streak_7: ['Week Warrior', 'Reach a 7-day streak', '⚔️'],
    streak_30: ['Unbreakable', 'Reach a 30-day streak', '🛡️'], flawless: ['Flawless', 'Score 100% on a quiz of 10+ new questions', '💎'], q_100: ['Centurion', 'Earn XP from 100 different questions', '💯'],
    q_1000: ['Thousand Club', 'Earn XP from 1,000 questions', '🏛️'], lv_10: ['Veteran', 'Reach level 10', '🎖️'], lv_20: ['Elder', 'Reach level 20', '🏅'], lv_30: ['Ascended', 'Reach level 30', '👑'],
    polymath: ['Polymath', 'Take quizzes in 5 different subjects', '🧭'], social: ['Social Butterfly', 'Have 3 friends', '🦋'], gold: ['Gold Standard', 'Reach Gold in any league', '🥇'],
    obsidian: ['Obsidian Ascendant', 'Reach Obsidian in any league', '🌑'], chosen: ['Chosen Path', 'Pick a class', '🧙'],
    secret_engineer: ['Blueprint', 'A hidden quest: discover the secret class', '⚙️', 1], secret_striker: ['Iron Fist', 'A hidden quest: discover the secret class', '🥊', 1] };
  var ACH_ORDER = Object.keys(ACH);
  var MSG2 = { not_friends: 'You can only message accepted friends.', empty: 'Write something or attach a file.', too_long: 'Messages are limited to 2,000 characters.', rate_limited: 'Slow down a little. You can send 30 messages a minute.', bad_attachment: 'That attachment could not be sent.', class_locked: 'Classes unlock at level 2.', bad_class: 'Unknown class.', title_locked: 'You have not earned that title yet.', class_secret: 'That class is hidden. Find it first.', bad_emoji: 'That emoji cannot be used.', too_many_reactions: 'You can add up to 8 reactions to a message.', pattern_locked: 'That pattern unlocks at a higher tier.', bad_pattern: 'Unknown pattern.', bad_showcase: 'Pick up to 5 different titles.' };
  for (var mk in MSG2) MSG[mk] = MSG2[mk];

  /* level + tier: tiers are bands of 5 levels; the class gives each tier its own name */
  function level(xp, cls) {
    xp = Math.max(0, xp || 0);
    var n = Math.max(1, Math.floor((1 + Math.sqrt(1 + xp / 12.5)) / 2)), lo = 50 * n * (n - 1), hi = 50 * (n + 1) * n, ti = I.tierIndex(n), t = I.tierInfo(cls, ti), nx = ti < I.TIERS - 1 ? I.tierInfo(cls, ti + 1) : null;
    return { level: n, title: t.name, tier: ti, tierInfo: t, nextTier: nx, toNextTier: nx ? nx.xp - xp : 0, lo: lo, hi: hi, into: xp - lo, span: hi - lo, need: hi - xp, pct: Math.round(100 * (xp - lo) / (hi - lo)) };
  }
  function themeOn() { try { return localStorage.getItem('hub.theme') !== 'off'; } catch (e) { return true; } }
  function setThemeOn(on) { try { if (on) localStorage.removeItem('hub.theme'); else localStorage.setItem('hub.theme', 'off'); } catch (e) {} var m = cached(); applyTheme(m && m.cls ? m.cls : 'none'); }
  function applyTheme(cls) {
    cls = I.key(cls); var c = I.CLASSES[cls], shown = themeOn() ? cls : 'none';
    document.documentElement.setAttribute('data-cls', shown);
    try { if (cls === 'none') localStorage.removeItem('hub.cls'); else localStorage.setItem('hub.cls', cls); } catch (e) {}
    var mt = document.querySelector('meta[name=theme-color]'); if (mt) mt.setAttribute('content', shown === 'none' ? '#faf8f3' : c.tint);
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function avatar(p, size) {
    size = size || 36; var name = p.display_name || p.username || '?', hue = 0;
    for (var i = 0; i < (p.username || '').length; i++) hue = (hue * 31 + p.username.charCodeAt(i)) % 360;
    var ini = esc(name.trim().charAt(0).toUpperCase()), st = 'width:' + size + 'px;height:' + size + 'px;font-size:' + Math.round(size * .42) + 'px';
    if (/^https:\/\//.test(p.avatar || '')) return '<span class="av" style="' + st + ';background:hsl(' + hue + ',45%,45%)"><img src="' + esc(p.avatar) + '" alt="" referrerpolicy="no-referrer" onerror="this.remove()">' + ini + '</span>';
    return '<span class="av" style="' + st + ';background:hsl(' + hue + ',45%,45%)">' + ini + '</span>';
  }


  /* ---------- profile card (SVG -> PNG for sharing) ---------- */
  function dur(secs) { var h = secs / 3600; return h >= 10 ? Math.round(h) + ' h' : h >= 1 ? h.toFixed(1) + ' h' : Math.round(secs / 60) + ' min'; }
  function wrap(text, max) {            // word wrap by character count; very long words are broken
    var words = String(text).split(/\s+/).filter(Boolean), lines = [], cur = '';
    words.forEach(function (w0) {
      while (w0.length > max) { if (cur) { lines.push(cur); cur = ''; } lines.push(w0.slice(0, max)); w0 = w0.slice(max); }
      if (!cur) cur = w0; else if ((cur + ' ' + w0).length <= max) cur += ' ' + w0; else { lines.push(cur); cur = w0; }
    });
    if (cur) lines.push(cur);
    return lines.length ? lines : [''];
  }
  function cardSVG(m, invite) {
    var cls = I.key(m.cls), C = I.CLASSES[cls], lvN = m.level || level(m.xp || 0, cls).level, L = level(m.xp == null ? 50 * lvN * (lvN - 1) : m.xp, cls), T = m.tiers || {}, st = m.stats, W = 1200, X0 = 380, CW = 750;
    var titles = (m.titles || []).map(function (t) { return t.k; }).filter(function (k) { return ACH[k]; }), shown = (m.showcase || []).filter(function (k) { return titles.indexOf(k) >= 0; }).slice(0, 5); if (!shown.length) shown = titles.slice(-5); var worn = m.title_key && ACH[m.title_key] ? ACH[m.title_key][0] : null;
    var F = 'font-family="system-ui,sans-serif"', y = 118, o = '';
    function put(svg, x, yy) { return svg.replace('<svg ', '<svg x="' + x + '" y="' + yy + '" '); }
    function chip(x, yy, big, small) { return '<g transform="translate(' + x + ' ' + yy + ')"><rect width="172" height="92" rx="16" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".28"/><text x="18" y="46" font-size="' + (String(big).length > 8 ? 26 : 34) + '" font-weight="800" fill="#fff" ' + F + '>' + esc(big) + '</text><text x="18" y="74" font-size="18" fill="#fff" fill-opacity=".82" ' + F + '>' + esc(small) + '</text></g>'; }
    /* header: class, tier, then the (wrapped) display name */
    o += '<text x="' + X0 + '" y="' + y + '" font-size="26" fill="#fff" fill-opacity=".8" ' + F + ' letter-spacing="3">' + esc((C.n + ' · ' + L.title).toUpperCase()) + '</text>';
    var name = (m.display_name || m.username || '').trim(), fs = name.length <= 14 ? 72 : name.length <= 26 ? 54 : 42, per = Math.floor(CW / (fs * .54)), lines = wrap(name, per).slice(0, 3);
    y += fs + 4; lines.forEach(function (ln, i) { o += '<text x="' + X0 + '" y="' + y + '" font-size="' + fs + '" font-weight="700" fill="#fff">' + esc(ln) + '</text>'; if (i < lines.length - 1) y += Math.round(fs * 1.06); });
    y += 44; o += '<text x="' + X0 + '" y="' + y + '" font-size="30" fill="#fff" fill-opacity=".85" ' + F + '>@' + esc(m.username) + '</text>';
    if (worn) { y += 38; o += '<text x="' + X0 + '" y="' + y + '" font-size="26" font-style="italic" fill="#fff" fill-opacity=".9">' + esc(wrap(worn, 40)[0]) + '</text>'; }
    /* level + XP bar */
    y += 40;
    if (m.xp != null) {
      var pct = Math.max(0, Math.min(1, L.span ? L.into / L.span : 0));
      o += '<text x="' + X0 + '" y="' + (y + 22) + '" font-size="30" font-weight="800" fill="#fff" ' + F + '>Level ' + L.level + '</text><text x="' + (X0 + CW) + '" y="' + (y + 22) + '" font-size="22" fill="#fff" fill-opacity=".85" text-anchor="end" ' + F + '>' + m.xp.toLocaleString() + ' XP total · ' + L.need.toLocaleString() + ' to level ' + (L.level + 1) + '</text>' +
        '<rect x="' + X0 + '" y="' + (y + 36) + '" width="' + CW + '" height="20" rx="10" fill="#000" fill-opacity=".25"/><rect x="' + X0 + '" y="' + (y + 36) + '" width="' + Math.max(20, Math.round(CW * pct)) + '" height="20" rx="10" fill="#fff"/>' +
        '<text x="' + X0 + '" y="' + (y + 82) + '" font-size="18" fill="#fff" fill-opacity=".75" ' + F + '>' + L.into.toLocaleString() + ' / ' + L.span.toLocaleString() + ' XP into this level</text>';
      y += 108;
    } else { o += '<text x="' + X0 + '" y="' + (y + 22) + '" font-size="30" font-weight="800" fill="#fff" ' + F + '>Level ' + L.level + '</text>'; y += 56; }
    /* stats */
    var dash = function (v) { return v == null ? '–' : v; }, acc = st && st.answered ? Math.round(100 * st.correct / st.answered) + '%' : '–';
    var chips = [[dash(m.streak == null ? null : m.streak + (m.streak === 1 ? ' day' : ' days')), 'streak'], [dash(m.best_streak == null ? null : m.best_streak + 'd'), 'best streak'], [st ? String(st.quizzes) : '–', 'quizzes'], [st ? st.answered.toLocaleString() : '–', 'questions'],
      [st ? dur(st.secs) : '–', 'quiz time'], [acc, 'accuracy'], [st ? String(st.subjects) : '–', 'subjects'], [String(titles.length), 'of ' + ACH_ORDER.length + ' titles']];
    chips.forEach(function (c, i) { o += chip(X0 + (i % 4) * 193, y + Math.floor(i / 4) * 108, c[0], c[1]); });
    y += 108 * 2 + 14;
    /* titles with labels */
    o += '<text x="' + X0 + '" y="' + y + '" font-size="15" font-weight="700" fill="#fff" fill-opacity=".7" ' + F + ' letter-spacing="2">TITLES</text>'; y += 14;
    if (!titles.length) { o += '<text x="' + X0 + '" y="' + (y + 40) + '" font-size="22" fill="#fff" fill-opacity=".7" ' + F + '>None yet</text>'; y += 64; }
    else shown.forEach(function (k, i) {
      var col = i % 5, row = Math.floor(i / 5), cx = X0 + 75 + col * 150, ty = y + row * 112, lab = wrap(ACH[k][0], 14).slice(0, 2);
      o += (k === m.title_key ? '<rect x="' + (cx - 70) + '" y="' + (ty - 4) + '" width="140" height="104" rx="16" fill="#fff" fill-opacity=".16" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>' : '') + put(I.title(k, 54), cx - 27, ty) +
        lab.map(function (ln, j) { return '<text x="' + cx + '" y="' + (ty + 76 + j * 19) + '" font-size="16" font-weight="600" fill="#fff" text-anchor="middle" ' + F + '>' + esc(ln) + '</text>'; }).join('');
      if (i === shown.length - 1) y = ty + 112;
    });
    var H = Math.max(y + 56, 700);
    /* left column */
    var lg = [['day', 'DAILY'], ['week', 'WEEKLY'], ['month', 'MONTHLY']].map(function (k, i) {
      var t = T[k[0]] || 0, x = 70 + i * 92;
      return put(I.league(t, 64), x - 2, 436) + '<text x="' + (x + 30) + '" y="520" font-size="13" font-weight="700" fill="#fff" fill-opacity=".8" text-anchor="middle" ' + F + '>' + k[1] + '</text><text x="' + (x + 30) + '" y="538" font-size="15" font-weight="700" fill="#fff" text-anchor="middle" ' + F + '>' + I.LEAGUES[t].n + '</text>';
    }).join('');
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" font-family="Georgia,\'Times New Roman\',serif">' +
      '<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + C.c + '"/><stop offset="1" stop-color="' + C.d + '"/></linearGradient></defs>' +
      '<rect width="' + W + '" height="' + H + '" fill="url(#cg)"/>' + I.pattern(m.pattern || 'plain', W, H, 'c') + '<circle cx="1090" cy="80" r="260" fill="#fff" fill-opacity=".06"/><circle cx="160" cy="' + (H - 20) + '" r="220" fill="#fff" fill-opacity=".06"/>' +
      '<rect x="24" y="24" width="' + (W - 48) + '" height="' + (H - 48) + '" rx="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>' +
      put(I.tier(cls, L.tier, 250), 70, 70) + '<rect x="70" y="334" width="250" height="40" rx="20" fill="#fff" fill-opacity=".18"/><text x="195" y="362" font-size="22" font-weight="700" fill="#fff" text-anchor="middle" ' + F + '>' + esc(L.tierInfo.range.toUpperCase()) + '</text>' +
      '<text x="70" y="418" font-size="14" font-weight="700" fill="#fff" fill-opacity=".7" ' + F + ' letter-spacing="2">LEAGUES</text>' + lg + o +
      '<g opacity=".6" transform="translate(70 ' + (H - 128) + ')"><rect x="1.5" y="1.5" width="61" height="61" rx="14" fill="none" stroke="#fff" stroke-width="3"/><g fill="none" stroke="#fff" stroke-width="2.4"><rect x="14" y="12" width="36" height="7" rx="3.5"/><rect x="14" y="23" width="27" height="7" rx="3.5"/><rect x="14" y="34" width="32" height="7" rx="3.5"/><rect x="14" y="45" width="20" height="7" rx="3.5"/></g></g>' +
      '<g opacity=".6" fill="#fff" ' + F + ' font-weight="600"><text x="146" y="' + (H - 100) + '" font-size="20">Study with me on</text><text x="146" y="' + (H - 72) + '" font-size="20">Study Dashboards</text></g></svg>';
  }
  function cardPNG(svg) {
    svg = String(svg).replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g, '');
    var m = svg.match(/viewBox="0 0 (\d+) (\d+)"/), W = m ? +m[1] : 1200, H = m ? +m[2] : 720;
    function attempt(src, revoke) {
      return new Promise(function (res, rej) {
        var img = new Image();
        img.onload = function () {
          try {
            var c = document.createElement('canvas'); c.width = W; c.height = H; var x = c.getContext('2d'); x.drawImage(img, 0, 0, W, H);
            if (revoke) URL.revokeObjectURL(src);
            c.toBlob(function (b) { if (b) return res(b); try { var u = c.toDataURL('image/png'), bin = atob(u.split(',')[1]), a = new Uint8Array(bin.length); for (var k = 0; k < bin.length; k++) a[k] = bin.charCodeAt(k); res(new Blob([a], { type: 'image/png' })); } catch (e) { rej(e); } }, 'image/png');
          } catch (e) { rej(e); }
        };
        img.onerror = function () { rej(new Error('image')); };
        img.width = W; img.height = H; img.src = src;
      });
    }
    return attempt(URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml;charset=utf-8' })), true)
      .catch(function () { return attempt('data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg)))); })
      .catch(function () { return attempt('data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg)); });
  }


  /* ---------- hover cards: any element with data-user="name" shows that person's card on hover, focus or tap ---------- */
  var hcCache = {}, hcEl, hcT, hcFor;
  function hcShow(el) {
    var u = el.getAttribute('data-user'); if (!u || !state_signed()) return;
    hcFor = el;
    if (!hcEl) { hcEl = document.createElement('div'); hcEl.className = 'hc'; hcEl.setAttribute('role', 'dialog'); hcEl.hidden = true; document.body.appendChild(hcEl);
      hcEl.addEventListener('mouseenter', function () { clearTimeout(hcT); }); hcEl.addEventListener('mouseleave', hcHide); }
    var go = function (d) {
      if (hcFor !== el) return;
      hcEl.innerHTML = d ? '<div class="hc-card">' + cardSVG(d, '').replace('<svg ', '<svg class="hc-svg" ') + '</div>' + (d.relation === 'self' ? '' : d.stats ? '' : '<div class="hc-note">Friends see quiz stats too.</div>') : '<div class="hc-note">No card available.</div>';
      hcEl.hidden = false;
      var r = el.getBoundingClientRect(), w = Math.min(360, innerWidth - 16), x = Math.max(8, Math.min(r.left, innerWidth - w - 8)), h = hcEl.offsetHeight, y = r.bottom + 8;
      if (y + h > innerHeight - 8 && r.top - h - 8 > 8) y = r.top - h - 8;
      hcEl.style.cssText = 'left:' + x + 'px;top:' + Math.max(8, y) + 'px;width:' + w + 'px';
    };
    if (hcCache[u]) go(hcCache[u]); else { hcEl.innerHTML = '<div class="hc-note">Loading…</div>'; hcEl.hidden = false; hcEl.style.cssText = 'left:' + Math.max(8, el.getBoundingClientRect().left) + 'px;top:' + (el.getBoundingClientRect().bottom + 8) + 'px;width:200px';
      rpc('social_card', { p_username: u }).then(function (d) { hcCache[u] = d || null; go(d); }, function () { go(null); }); }
  }
  function hcHide() { clearTimeout(hcT); hcT = setTimeout(function () { if (hcEl) hcEl.hidden = true; hcFor = null; }, 160); }
  function state_signed() { var m = cached(); return !!(m && m.username) || memoSet && !!memo; }
  function hcInit() {
    var near = function (t) { return t && t.closest ? t.closest('[data-user]') : null; };
    document.addEventListener('mouseover', function (e) { var el = near(e.target); if (el) { clearTimeout(hcT); hcT = setTimeout(function () { hcShow(el); }, 220); } });
    document.addEventListener('mouseout', function (e) { if (near(e.target)) hcHide(); });
    document.addEventListener('focusin', function (e) { var el = near(e.target); if (el) hcShow(el); });
    document.addEventListener('focusout', function (e) { if (near(e.target)) hcHide(); });
    document.addEventListener('click', function (e) { var el = near(e.target); if (el && matchMedia('(hover:none)').matches) { e.preventDefault(); hcShow(el); } else if (hcEl && !hcEl.contains(e.target)) { hcEl.hidden = true; } });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && hcEl) hcEl.hidden = true; });
    document.addEventListener('hubattempt-pushed', function () { hcCache = {}; });
  }

  /* ---------- data ---------- */
  function rpc(name, args) {
    if (!w.HubAuth) return Promise.reject(new Error('not_signed_in'));
    return w.HubAuth.getClient().then(function (c) {
      if (!c) throw new Error('not_signed_in');
      return c.sb.rpc(name, args || {});
    }).then(function (r) { if (r.error) throw new Error(r.error.message || 'request failed'); return r.data; });
  }
  function emit() { listeners.forEach(function (f) { try { f(memo); } catch (e) {} }); document.dispatchEvent(new CustomEvent('hubsocial', { detail: memo })); }
  function setMe(m) {
    memo = m; memoSet = true; memoT = Date.now();
    try { if (m) localStorage.setItem(CK, JSON.stringify(m)); else localStorage.removeItem(CK); } catch (e) {}
    applyTheme(m && m.username ? m.cls : (m === undefined ? 'none' : 'none')); paint(); emit();
  }
  function cached() { try { return JSON.parse(localStorage.getItem(CK) || 'null'); } catch (e) { return null; } }

  /* me(): undefined = signed out / not configured, null = signed in but no profile yet, object = profile */
  function me(force) {
    if (!w.HubAuth) return Promise.resolve(undefined);
    return w.HubAuth.getClient().then(function (c) {
      if (!c) return undefined;
      if (!force && memoSet && Date.now() - memoT < 30000) return memo;
      return rpc('social_me', { p_tz: tz() }).then(function (m) { setMe(m); return m; });
    }).catch(function () { return memoSet ? memo : undefined; });
  }

  var api = {
    rpc: rpc, me: me, level: level, avatar: avatar, esc: esc, friendly: friendly, tz: tz, ACH: ACH, ACH_ORDER: ACH_ORDER, applyTheme: applyTheme, themeOn: themeOn, setThemeOn: setThemeOn, cardSVG: cardSVG, cardPNG: cardPNG,
    onchange: function (f) { listeners.push(f); },
    createProfile: function (o) { return rpc('social_create_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_tz: tz(), p_share: o.share || 'basic' }).then(function (m) { setMe(m); return rpc('social_backfill').then(function (b) { return me(true).then(function (m2) { return { me: m2, awarded: (b && b.awarded) || 0 }; }); }); }); },
    updateProfile: function (o) { return rpc('social_update_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_discoverable: !!o.discoverable, p_share: o.share }).then(function (m) { setMe(m); return m; }); },
    friends: function () { return rpc('social_friends'); },
    find: function (u) { return rpc('social_find', { p_username: u }); },
    request: function (u) { return rpc('social_request', { p_username: u }); },
    respond: function (u, yes) { return rpc('social_respond', { p_username: u, p_accept: !!yes }); },
    remove: function (u) { return rpc('social_remove', { p_username: u }); },
    card: function (u) { return rpc('social_card', { p_username: u }); },
    leagues: function () { return rpc('social_leagues', { p_tz: tz() }); },
    setClass: function (c) { return rpc('social_set_class', { p_class: c || null }).then(function () { return me(true); }); },
    setCard: function (p, sc) { return rpc('social_set_card', { p_pattern: p || 'plain', p_showcase: sc || [] }).then(function () { return me(true); }); },
    setTitle: function (k) { return rpc('social_set_title', { p_key: k || null }).then(function () { return me(true); }); },
    leaderboard: function (period) { return rpc('social_leaderboard', { p_period: period, p_tz: tz() }); },
    feed: function (n) { return rpc('social_feed', { p_limit: n || 30 }); },
    leave: function () { return rpc('social_delete_me').then(function () { setMe(null); }); }
  };
  w.HubSocial = api;

  /* ---------- nav chip, home card, XP toast ---------- */
  function paint() {
    var chip = document.querySelector('.nav-xp'), m = memoSet ? memo : cached();
    if (chip) {
      if (m && m.username) { chip.hidden = false; chip.textContent = 'Lv ' + level(m.xp, m.cls).level; chip.title = m.xp.toLocaleString() + ' XP'; } else chip.hidden = true;
    }
    var card = document.getElementById('xp-card');
    if (card) {
      if (!m || !m.username) { card.hidden = true; return; }
      var L = level(m.xp, m.cls), wk = (m.tiers && m.tiers.week) || 0, lg = I.LEAGUES[wk];
      card.hidden = false;
      card.innerHTML = '<a class="xp-row" href="/social" aria-label="Open friends and leagues"><span class="xp-badge">' + I.tier(m.cls, L.tier, 54) + '</span>' +
        '<div class="xp-main"><div class="xp-top"><b>Level ' + L.level + '</b> <span class="muted">' + esc(L.title) + '</span><span class="xp-league" style="--lc:' + lg.c + '"><span class="xp-lgi">' + I.league(wk, 16) + '</span>' + esc(lg.n) + ' league</span></div>' +
        '<div class="xp-bar" role="progressbar" aria-valuenow="' + L.pct + '" aria-valuemin="0" aria-valuemax="100"><i style="width:' + L.pct + '%"></i></div>' +
        '<div class="muted small">' + m.xp.toLocaleString() + ' XP · ' + L.need.toLocaleString() + ' to level ' + (L.level + 1) + ' · ' + (m.today_xp || 0) + ' today · ' + (m.week_xp || 0) + ' this week' + (m.streak ? ' · 🔥 ' + m.streak + '-day streak' : '') + '</div></div></a>';
    }
  }
  function toast(html) {
    var t = document.createElement('div'); t.setAttribute('role', 'status');
    t.style.cssText = 'position:fixed;left:50%;top:16px;transform:translateX(-50%);z-index:2147483300;background:#1c2420;color:#fff;border-radius:12px;padding:10px 16px;font:600 14px/1.35 system-ui,sans-serif;box-shadow:0 8px 28px rgba(0,0,0,.3);max-width:calc(100vw - 24px);text-align:center';
    t.innerHTML = html; document.body.appendChild(t); setTimeout(function () { t.style.transition = 'opacity .5s'; t.style.opacity = '0'; setTimeout(function () { t.remove(); }, 600); }, 4200);
  }
  document.addEventListener('hubattempt-pushed', function (ev) {          // a quiz was just saved to the account: show what it earned
    var before = memoSet ? memo : cached(), att = ev.detail || {};
    if (!before || !before.username) return;
    Promise.all([me(true), rpc('social_last_award', { p_attempt: att.id }).catch(function () { return null; })]).then(function (r) {
      var m = r[0], la = r[1]; if (!m) return;
      var gain = m.xp - before.xp, up = level(m.xp, m.cls).level > level(before.xp, before.cls).level, extra = '';
      if (la && la.repeats > 0) extra = '<div style="font-weight:500;font-size:12px;opacity:.85">' + la.repeats + ' question' + (la.repeats === 1 ? '' : 's') + ' already earned XP today. Come back tomorrow for those.</div>';
      var newT = (m.titles || []).filter(function (t) { return !(before.titles || []).some(function (b) { return b.k === t.k; }); });
      if (before.titles && newT.length) extra += '<div style="font-weight:600;font-size:12px;margin-top:2px">🏆 New title: ' + esc(newT.map(function (t) { return (ACH[t.k] || [t.k])[0]; }).join(', ')) + '</div>';
      if ((m.unlocked || []).length > (before.unlocked || []).length) extra += '<div style="font-weight:700;font-size:12px;margin-top:2px">🗝 You discovered a hidden class! Check the Profile tab.</div>';
      if (gain <= 0 && !extra) return;
      toast((gain > 0 ? '+' + gain + ' XP' : '0 XP') + (up ? ' · 🎉 Level ' + level(m.xp, m.cls).level + '!' : '') + (up && !m.cls && level(m.xp).level >= 2 ? '<div style="font-size:12px;font-weight:600">Class unlocked: choose one on the Profile tab</div>' : '') + extra);
    });
  });
  document.addEventListener('hubauth', function (e) {
    var s = e.detail || {};
    if (!s.user) { memo = undefined; memoSet = false; try { localStorage.removeItem(CK); } catch (x) {} applyTheme('none'); paint(); return; }
    me(false);
  });
  function start() { hcInit(); var c0 = cached(); if (c0 && c0.cls) applyTheme(c0.cls); paint(); if (w.HubAuth) { w.HubAuth.init().then(function () { if (document.querySelector('.nav-xp,#xp-card') || cached()) me(false); }); } }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})(window);
