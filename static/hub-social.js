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
  var MSG2 = { class_locked: 'Classes unlock at level 2.', bad_class: 'Unknown class.', title_locked: 'You have not earned that title yet.' };
  for (var mk in MSG2) MSG[mk] = MSG2[mk];

  /* level + tier: tiers are bands of 5 levels; the class gives each tier its own name */
  function level(xp, cls) {
    xp = Math.max(0, xp || 0);
    var n = Math.max(1, Math.floor((1 + Math.sqrt(1 + xp / 12.5)) / 2)), lo = 50 * n * (n - 1), hi = 50 * (n + 1) * n, ti = I.tierIndex(n), t = I.tierInfo(cls, ti), nx = ti < I.TIERS - 1 ? I.tierInfo(cls, ti + 1) : null;
    return { level: n, title: t.name, tier: ti, tierInfo: t, nextTier: nx, toNextTier: nx ? nx.xp - xp : 0, lo: lo, hi: hi, into: xp - lo, span: hi - lo, need: hi - xp, pct: Math.round(100 * (xp - lo) / (hi - lo)) };
  }
  function applyTheme(cls) {
    cls = I.key(cls); var c = I.CLASSES[cls];
    document.documentElement.setAttribute('data-cls', cls);
    try { if (cls === 'none') localStorage.removeItem('hub.cls'); else localStorage.setItem('hub.cls', cls); } catch (e) {}
    var m = document.querySelector('meta[name=theme-color]'); if (m) m.setAttribute('content', cls === 'none' ? '#faf8f3' : c.tint);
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
  function cardSVG(m, invite) {
    var cls = I.key(m.cls), C = I.CLASSES[cls], L = level(m.xp, cls), wk = (m.tiers && m.tiers.week) || 0, lg = I.LEAGUES[wk];
    var ach = (m.titles || []).length, worn = m.title_key && ACH[m.title_key] ? ACH[m.title_key][0] : null;
    function chip(x, y, big, small) { return '<g transform="translate(' + x + ' ' + y + ')"><rect width="230" height="104" rx="18" fill="#fff" fill-opacity=".14" stroke="#fff" stroke-opacity=".28"/><text x="22" y="52" font-size="44" font-weight="800" fill="#fff">' + esc(big) + '</text><text x="22" y="84" font-size="21" fill="#fff" fill-opacity=".82">' + esc(small) + '</text></g>'; }
    var badge = I.tier(cls, L.tier, 250).replace('<svg ', '<svg x="70" y="90" ');
    var lgIcon = I.league(wk, 56).replace('<svg ', '<svg x="640" y="338" ');
    var nm = (m.display_name || m.username || '').slice(0, 22);
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" font-family="Georgia,\'Times New Roman\',serif">' +
      '<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + C.c + '"/><stop offset="1" stop-color="' + C.d + '"/></linearGradient></defs>' +
      '<rect width="1200" height="630" fill="url(#cg)"/><circle cx="1090" cy="80" r="260" fill="#fff" fill-opacity=".06"/><circle cx="160" cy="620" r="220" fill="#fff" fill-opacity=".06"/>' +
      '<rect x="24" y="24" width="1152" height="582" rx="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>' +
      '<rect x="70" y="352" width="250" height="40" rx="20" fill="#fff" fill-opacity=".18"/><text x="195" y="380" font-size="22" font-weight="700" fill="#fff" text-anchor="middle" font-family="system-ui,sans-serif">' + esc(L.tierInfo.range.toUpperCase()) + '</text>' + badge +
      '<text x="380" y="140" font-size="26" fill="#fff" fill-opacity=".8" font-family="system-ui,sans-serif" letter-spacing="3">' + esc((C.n + ' · ' + L.title).toUpperCase()) + '</text>' +
      '<text x="380" y="222" font-size="76" font-weight="700" fill="#fff">' + esc(nm) + '</text>' +
      '<text x="380" y="270" font-size="32" fill="#fff" fill-opacity=".85" font-family="system-ui,sans-serif">@' + esc(m.username) + (worn ? '  ·  ' + esc(worn) : '') + '</text>' +
      chip(380, 310, 'Lv ' + L.level, (m.xp || 0).toLocaleString() + ' XP') + chip(630, 310, m.streak ? m.streak + (m.streak === 1 ? ' day' : ' days') : '0', 'best ' + (m.best_streak || 0) + ' · streak') + chip(880, 310, String(ach), 'of ' + ACH_ORDER.length + ' titles') +
      '<g transform="translate(380 440)"><rect width="480" height="64" rx="32" fill="#fff" fill-opacity=".14"/><text x="82" y="42" font-size="28" fill="#fff" font-family="system-ui,sans-serif" font-weight="700">' + esc(lg.n) + ' league · weekly</text></g>' +
      lgIcon.replace('x="640" y="338"', 'x="384" y="436"') +
      '<text x="70" y="560" font-size="28" fill="#fff" font-family="system-ui,sans-serif" font-weight="600">Study with me on Study Dashboards</text>' +
      '<text x="70" y="596" font-size="24" fill="#fff" fill-opacity=".8" font-family="system-ui,sans-serif">' + esc(invite.replace(/^https?:\/\//, '')) + '</text></svg>';
  }
  function cardPNG(svg) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () { var c = document.createElement('canvas'); c.width = 1200; c.height = 630; c.getContext('2d').drawImage(img, 0, 0); c.toBlob(function (b) { b ? res(b) : rej(new Error('png')); }, 'image/png'); };
      img.onerror = function () { rej(new Error('png')); };
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    });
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
    me: me, level: level, avatar: avatar, esc: esc, friendly: friendly, tz: tz, ACH: ACH, ACH_ORDER: ACH_ORDER, applyTheme: applyTheme, cardSVG: cardSVG, cardPNG: cardPNG,
    onchange: function (f) { listeners.push(f); },
    createProfile: function (o) { return rpc('social_create_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_tz: tz(), p_share: o.share || 'basic' }).then(function (m) { setMe(m); return rpc('social_backfill').then(function (b) { return me(true).then(function (m2) { return { me: m2, awarded: (b && b.awarded) || 0 }; }); }); }); },
    updateProfile: function (o) { return rpc('social_update_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_discoverable: !!o.discoverable, p_share: o.share }).then(function (m) { setMe(m); return m; }); },
    friends: function () { return rpc('social_friends'); },
    find: function (u) { return rpc('social_find', { p_username: u }); },
    request: function (u) { return rpc('social_request', { p_username: u }); },
    respond: function (u, yes) { return rpc('social_respond', { p_username: u, p_accept: !!yes }); },
    remove: function (u) { return rpc('social_remove', { p_username: u }); },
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
  function start() { var c0 = cached(); if (c0 && c0.cls) applyTheme(c0.cls); paint(); if (w.HubAuth) { w.HubAuth.init().then(function () { if (document.querySelector('.nav-xp,#xp-card') || cached()) me(false); }); } }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})(window);
