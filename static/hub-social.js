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
    obsidian: ['Obsidian Ascendant', 'Reach Obsidian in any league', '🌑'], chosen: ['Chosen Path', 'Pick a class', '🧙'] };
  var ACH_ORDER = Object.keys(ACH);
  var MSG2 = { not_friends: 'You can only message accepted friends.', empty: 'Write something or attach a file.', too_long: 'Messages are limited to 2,000 characters.', rate_limited: 'Slow down a little. You can send 30 messages a minute.', bad_attachment: 'That attachment could not be sent.', class_locked: 'Classes unlock at level 2.', bad_class: 'Unknown class.', title_locked: 'You have not earned that title yet.' };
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
  function cardSVG(m, invite) {
    var cls = I.key(m.cls), C = I.CLASSES[cls], L = level(m.xp == null ? 50 * (m.level || 1) * ((m.level || 1) - 1) : m.xp, cls), T = m.tiers || {}, st = m.stats, W = 1200, H = 720;
    var titles = (m.titles || []).map(function (t) { return t.k; }).filter(function (k) { return ACH[k]; }), worn = m.title_key && ACH[m.title_key] ? ACH[m.title_key][0] : null;
    function chip(x, y, big, small) { return '<g transform="translate(' + x + ' ' + y + ')"><rect width="172" height="92" rx="16" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".28"/><text x="18" y="46" font-size="34" font-weight="800" fill="#fff" font-family="system-ui,sans-serif">' + esc(big) + '</text><text x="18" y="74" font-size="18" fill="#fff" fill-opacity=".82" font-family="system-ui,sans-serif">' + esc(small) + '</text></g>'; }
    function put(svg, x, y) { return svg.replace('<svg ', '<svg x="' + x + '" y="' + y + '" '); }
    var dash = function (v) { return v == null ? '–' : v; };
    var acc = st && st.answered ? Math.round(100 * st.correct / st.answered) + '%' : '–';
    var lg = [['day', 'DAILY'], ['week', 'WEEKLY'], ['month', 'MONTHLY']].map(function (k, i) {
      var t = T[k[0]] || 0, x = 70 + i * 92;
      return put(I.league(t, 64), x - 2, 436) + '<text x="' + (x + 30) + '" y="520" font-size="13" font-weight="700" fill="#fff" fill-opacity=".8" text-anchor="middle" font-family="system-ui,sans-serif">' + k[1] + '</text><text x="' + (x + 30) + '" y="538" font-size="15" font-weight="700" fill="#fff" text-anchor="middle" font-family="system-ui,sans-serif">' + I.LEAGUES[t].n + '</text>';
    }).join('');
    var shown = titles.slice(0, 10), ti = shown.map(function (k, i) { return put(I.title(k, 52), 380 + i * 68, 566) + (k === m.title_key ? '<rect x="' + (378 + i * 68) + '" y="564" width="56" height="56" rx="28" fill="none" stroke="#fff" stroke-width="3"/>' : ''); }).join('') +
      (titles.length > 10 ? '<text x="' + (380 + 10 * 68) + '" y="602" font-size="22" font-weight="700" fill="#fff" font-family="system-ui,sans-serif">+' + (titles.length - 10) + '</text>' : '');
    var nm = (m.display_name || m.username || '').slice(0, 22);
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" font-family="Georgia,\'Times New Roman\',serif">' +
      '<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + C.c + '"/><stop offset="1" stop-color="' + C.d + '"/></linearGradient></defs>' +
      '<rect width="' + W + '" height="' + H + '" fill="url(#cg)"/><circle cx="1090" cy="80" r="260" fill="#fff" fill-opacity=".06"/><circle cx="160" cy="700" r="220" fill="#fff" fill-opacity=".06"/>' +
      '<rect x="24" y="24" width="1152" height="672" rx="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>' +
      put(I.tier(cls, L.tier, 250), 70, 70) + '<rect x="70" y="334" width="250" height="40" rx="20" fill="#fff" fill-opacity=".18"/><text x="195" y="362" font-size="22" font-weight="700" fill="#fff" text-anchor="middle" font-family="system-ui,sans-serif">' + esc(L.tierInfo.range.toUpperCase()) + '</text>' +
      '<text x="70" y="418" font-size="14" font-weight="700" fill="#fff" fill-opacity=".7" font-family="system-ui,sans-serif" letter-spacing="2">LEAGUES</text>' + lg +
      '<text x="380" y="124" font-size="26" fill="#fff" fill-opacity=".8" font-family="system-ui,sans-serif" letter-spacing="3">' + esc((C.n + ' · ' + L.title).toUpperCase()) + '</text>' +
      '<text x="380" y="204" font-size="74" font-weight="700" fill="#fff">' + esc(nm) + '</text>' +
      '<text x="380" y="252" font-size="30" fill="#fff" fill-opacity=".85" font-family="system-ui,sans-serif">@' + esc(m.username) + (worn ? '  ·  ' + esc(worn) : '') + '</text>' +
      chip(380, 284, 'Lv ' + (m.level || L.level), m.xp == null ? 'level' : m.xp.toLocaleString() + ' XP') + chip(572, 284, dash(m.streak == null ? null : m.streak + (m.streak === 1 ? ' day' : ' days')), 'streak') +
      chip(764, 284, st ? String(st.quizzes) : '–', 'quizzes') + chip(956, 284, st ? st.answered.toLocaleString() : '–', 'questions') +
      chip(380, 392, st ? dur(st.secs) : '–', 'quiz time') + chip(572, 392, acc, 'accuracy') + chip(764, 392, dash(m.best_streak), 'best streak') + chip(956, 392, String(titles.length), 'of ' + ACH_ORDER.length + ' titles') +
      '<text x="380" y="548" font-size="14" font-weight="700" fill="#fff" fill-opacity=".7" font-family="system-ui,sans-serif" letter-spacing="2">TITLES</text>' + (titles.length ? ti : '<text x="380" y="600" font-size="22" fill="#fff" fill-opacity=".7" font-family="system-ui,sans-serif">None yet</text>') +
      (invite ? '<text x="70" y="650" font-size="24" fill="#fff" font-family="system-ui,sans-serif" font-weight="600">Study with me on Study Dashboards</text><text x="70" y="682" font-size="20" fill="#fff" fill-opacity=".8" font-family="system-ui,sans-serif">' + esc(invite.replace(/^https?:\/\//, '')) + '</text>' : '') + '</svg>';
  }
  function cardPNG(svg) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () { var c = document.createElement('canvas'); c.width = 1200; c.height = 720; c.getContext('2d').drawImage(img, 0, 0); c.toBlob(function (b) { b ? res(b) : rej(new Error('png')); }, 'image/png'); };
      img.onerror = function () { rej(new Error('png')); };
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    });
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
