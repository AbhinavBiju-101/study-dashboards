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
    q_1000: ['Thousand Club', 'Earn XP from 1,000 questions', '🏛️'], lv_10: ['Veteran', 'Reach level 10', '🎖️'], lv_20: ['Elder', 'Reach level 20', '🏅'], lv_30: ['Ascended', 'Reach level 30', '👑'], lv_41: ['Transcendent', 'Reach level 41, the Ascendant tier', '✨'], lv_46: ['Mythborn', 'Reach level 46, the Demigod tier', '🌟'],
    polymath: ['Polymath', 'Take quizzes in 5 different subjects', '🧭'], social: ['Social Butterfly', 'Have 3 friends', '🦋'], gold: ['Gold Standard', 'Reach Gold in any league', '🥇'],
    obsidian: ['Obsidian Ascendant', 'Reach Obsidian in any league', '🌑'], obsidian_day: ['Obsidian Sprinter', 'Reach Obsidian on the daily ladder', '🌘'], obsidian_week: ['Obsidian Contender', 'Reach Obsidian on the weekly ladder', '🌑'], obsidian_month: ['Obsidian Eternal', 'Reach Obsidian on the monthly ladder', '🌒'], mythic: ['Mythic', 'A hidden league above Obsidian. Few ever find the way in.', '🔮', 1], mythic_day: ['Mythic Sprinter', 'Hold a place in the hidden league on the daily ladder', '⚡', 1], mythic_week: ['Mythic Contender', 'Hold a place in the hidden league on the weekly ladder', '🌙', 1], mythic_month: ['Mythic Eternal', 'Hold a place in the hidden league on the monthly ladder', '♾️', 1], mythic_triple: ['Triple Crown', 'Be Mythic on the daily, weekly and monthly ladders at once', '👑', 1], crystal_sovereign: ['Crystal Sovereign', 'Reach the hidden league and level 30', '💎', 1], chosen: ['Chosen Path', 'Pick a class', '🧙'],
    secret_engineer: ['Blueprint', 'A hidden quest: discover the secret class', '⚙️', 1], secret_striker: ['Iron Fist', 'A hidden quest: discover the secret class', '🥊', 1] };
  [['streak_100', 'Hundred Flames', 'Reach a 100-day streak', '🔥'], ['perfectionist', 'Perfectionist', 'Score 100% on 10 quizzes of 10+ new questions', '🎯'], ['q_5000', 'Five Thousand', 'Earn XP from 5,000 questions', '🏰'],
   ['omnivore', 'Omnivore', 'Take quizzes in all 10 subjects', '🌍'], ['inner_circle', 'Inner Circle', 'Have 10 friends', '🫂'], ['night_owl', 'Night Owl', 'Earn XP from a quiz between midnight and 5 am', '🦉'],
   ['early_bird', 'Early Bird', 'Earn XP from a quiz between 5 and 7 am', '🌅'], ['marathon', 'Marathon', 'Earn XP from 100 new questions in one day', '🏃'], ['comeback', 'Comeback', 'Study again after a break of 7 days or more', '🔄'],
   ['hours_10', 'Time Well Spent', 'Spend 10 hours on quizzes', '⏳'], ['chest_1', 'Treasure Hunter', 'Open your first daily chest', '🧰'], ['chest_10', 'Vault Keeper', 'Open 10 daily chests', '🗝️'],
   ['chest_30', 'Dragon\'s Hoard', 'Open 30 daily chests', '🐉'], ['hype', 'Hype Squad', 'Send 10 cheers or nudges', '📣']].forEach(function (a) { ACH[a[0]] = [a[1], a[2], a[3]]; });
  [['rare_clover', 'Four-Leaf', '🍀'], ['rare_lucky', 'Lucky Charm', '🐴'], ['rare_stardust', 'Stardust', '✨'], ['rare_ticket', 'Golden Ticket', '🎫'], ['rare_jackpot', 'Jackpot', '🎰']].forEach(function (a) { ACH[a[0]] = [a[1], 'Found in the daily chest', a[2], 0, 1]; });
  [['duel_1', 'Into the Arena', 'Finish your first duel', '⚔️'], ['duel_win_1', 'First Blood', 'Win a duel', '🩸'], ['duel_win_5', 'Rising Blade', 'Win 5 duels', '🗡️'], ['duel_win_10', 'Duelist', 'Win 10 duels', '🤺'],
   ['duel_win_25', 'Gladiator', 'Win 25 duels', '🏟️'], ['duel_win_50', 'Warlord', 'Win 50 duels', '👹'], ['duel_regular', 'Arena Regular', 'Finish 20 duels', '🎪'], ['duel_streak_3', 'Hot Streak', 'Win 3 duels in a row', '🔥'],
   ['duel_streak_5', 'Unbroken', 'Win 5 duels in a row', '⛓️'], ['duel_ko_10', 'Knockout Artist', 'Win 10 duels by knockout', '🥊'], ['duel_untouched', 'Untouchable', 'Win a duel without losing any HP', '🛡️'],
   ['duel_phoenix', 'Phoenix', 'Win a duel after dropping to 20% HP or less', '🐦‍🔥'], ['duel_crit_10', 'Critical Mind', 'Land 10 critical hits or heals', '💥'], ['duel_medic', 'Field Medic', 'Win 25 heal rounds', '💚']].forEach(function (a) { ACH[a[0]] = [a[1], a[2], a[3]]; });
  [['rare_gauntlet', 'Iron Gauntlet', '🧤'], ['rare_ghost', 'Arena Ghost', '👻'], ['rare_warbanner', 'War Banner', '🚩']].forEach(function (a) { ACH[a[0]] = [a[1], 'Found in the daily chest', a[2], 0, 1]; });
  var ACH_ORDER = Object.keys(ACH);
  var MSG2 = { code_full: 'That code has a full waiting list (5). Ask your friend to share it again later.', reward_claimed: 'You already claimed today.', reward_not_ready: 'Earn a little more XP today first.', not_friends: 'You can only message accepted friends.', empty: 'Write something or attach a file.', too_long: 'Messages are limited to 2,000 characters.', rate_limited: 'Slow down a little. You can send 30 messages a minute.', bad_attachment: 'That attachment could not be sent.', class_locked: 'Classes unlock at level 2.', bad_class: 'Unknown class.', title_locked: 'You have not earned that title yet.', class_secret: 'That class is hidden. Find it first.', chest_not_ready: 'Earn 150 XP today to unlock the chest.', chest_opened: 'You already opened today\'s chest. A new one arrives tomorrow.', item_locked: 'You have not found that yet.', bad_item: 'Unknown item.', already_sent: 'You already sent that.', bad_kind: 'Unknown reaction.', bad_emoji: 'That emoji cannot be used.', too_many_reactions: 'You can add up to 8 reactions to a message.', pattern_locked: 'That pattern unlocks at a higher tier.', bad_pattern: 'Unknown pattern.', bad_showcase: 'Pick up to 5 different titles.', duel_not_found: 'That duel does not exist any more, or you are not in it.', duel_full: 'This duel already has two players.', duel_started: 'The duel has already started.', duel_not_ready: 'Wait for your opponent to join first.', bad_settings: 'Those duel settings are not allowed.', bad_cosmetics: 'That combination does not work. You can wear one cosmetic per slot (5 max) from your class.', bad_questions: 'The question set was not accepted. Pick between 3 and 60 questions.' };
  MSG2.arena_locked = 'You have not unlocked that arena yet.'; MSG2.code_used = 'You have already used a friend code.'; MSG2.bad_code = 'That friend code does not exist.'; MSG2.own_code = 'That is your own code.'; MSG2.bad_avatar = 'That picture is not allowed.'; MSG2.no_item = 'You do not have that item.'; MSG2.weekend_boost = 'Weekends already pay double XP, so boosters can only be used on weekdays.'; MSG2.boost_active = 'A different booster is already running. Let it finish first.'; MSG2.bad_item = 'Unknown item.'; MSG2.bonus_not_ready = 'The check-in bonus is not ready yet.'; MSG2.quest_not_done = 'That quest is not finished yet.'; MSG2.quest_claimed = 'You already claimed that reward.'; MSG2.bad_quest = 'Unknown quest.'; MSG2.breakthrough_not_ready = 'You need twice the promotion XP for a breakthrough.'; MSG2.league_top = 'You are already in the top league.'; MSG2.bad_league = 'Unknown league.';
  for (var mk in MSG2) MSG[mk] = MSG2[mk];
  /* consumables: only the daily chest drops them */
  var ITEMS = { freeze: ['Streak freeze', '🧊', 'common', 'Saves your streak if you miss a day. Used automatically.'], freeze2: ['Double freeze', '🧊', 'rare', 'Two streak freezes in one.'],
    xp2_30: ['XP ×2 · 30 min', '⚡', 'common', 'Doubles the XP you earn for 30 minutes.'], xp2_90: ['XP ×2 · 45 min', '⚡', 'rare', 'Doubles the XP you earn for 45 minutes.'],
    xp3_60: ['XP ×3 · 15 min', '🔥', 'epic', 'Triples the XP you earn for 15 minutes.'], xp3_180: ['XP ×3 · 45 min', '🔥', 'legendary', 'Triples the XP you earn for 45 minutes.'],
    lucky: ['Lucky Charm', '🍀', 'rare', 'Your next daily chest is one rarity better. Used automatically.'],
    lfreeze: ['League freeze', '🛡️', 'rare', 'Cancels one demotion. Put it on the daily, weekly or monthly league and it is used automatically.'],
    arena: ['Arena ticket', '🎟️', 'rare', 'Ten more duels can earn XP today (you can always play, but only the first five pay). Lasts until midnight.'] };
  var ITEM_ORDER = ['freeze', 'lfreeze', 'xp2_30', 'xp2_90', 'xp3_60', 'xp3_180', 'lucky', 'arena'];

  /* level + tier: tiers are bands of 5 levels; the class gives each tier its own name */
  function level(xp, cls) {
    xp = Math.max(0, xp || 0);
    var n = Math.max(1, Math.floor((1 + Math.sqrt(1 + xp / 12.5)) / 2)), lo = 50 * n * (n - 1), hi = 50 * (n + 1) * n, ti = I.tierIndex(n), t = I.tierInfo(cls, ti), nx = ti < I.TIERS - 1 ? I.tierInfo(cls, ti + 1) : null;
    return { level: n, title: t.name, tier: ti, tierInfo: t, nextTier: nx, toNextTier: nx ? nx.xp - xp : 0, lo: lo, hi: hi, into: xp - lo, span: hi - lo, need: hi - xp, pct: Math.round(100 * (xp - lo) / (hi - lo)) };
  }
  function chatUi() { try { return localStorage.getItem('hub.chatui') === 'class' ? 'class' : 'chat'; } catch (e) { return 'chat'; } }
  function setChatUi(v) { try { localStorage.setItem('hub.chatui', v); } catch (e) {} var m = cached(); if (w.HubChat && w.HubChat.restyle) w.HubChat.restyle(m); }
  function themeOn() { try { return localStorage.getItem('hub.theme') !== 'off'; } catch (e) { return true; } }
  function setThemeOn(on) { try { if (on) localStorage.removeItem('hub.theme'); else localStorage.setItem('hub.theme', 'off'); } catch (e) {} var m = cached(); applyTheme(m && m.cls ? m.cls : 'none'); }
  function applyTheme(cls) {
    cls = I.key(cls); var c = I.CLASSES[cls], shown = themeOn() ? cls : 'none';
    document.documentElement.setAttribute('data-cls', shown);
    try { if (cls === 'none') localStorage.removeItem('hub.cls'); else localStorage.setItem('hub.cls', cls); } catch (e) {}
    var mt = document.querySelector('meta[name=theme-color]'); if (mt) mt.setAttribute('content', shown === 'none' ? '#faf8f3' : c.tint);
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  /* generated profile pictures: pfp:<class>:<pose>:<view>:<tier>  or  pfp:i:<icon>:<colour 0-9> */
  var PF_ICONS = { book: 'M5 4h11a3 3 0 013 3v13H8a3 3 0 01-3-3zM8 17h11', flame: 'M12 2c1 4 6 6 6 12a6 6 0 01-12 0c0-3 2-4 3-7 1 1 2 2 3 0 0-2 0-3 0-5z', star: 'M12 2l3 7 7 .6-5.4 4.7 1.7 7.3L12 17.8 5.7 21.6l1.7-7.3L2 9.6 9 9z',
    bolt: 'M13 2L4 14h6l-1 8 9-12h-6z', shield: 'M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z', crown: 'M3 8l4 4 5-7 5 7 4-4-2 11H5z', gem: 'M6 3h12l4 6-10 13L2 9z M2 9h20 M9 3l-2 6 5 13 5-13-2-6',
    leaf: 'M20 3C9 3 4 9 4 15c0 2 1 4 2 5 1-5 4-8 9-10-4 3-6 6-7 11 8 0 14-5 12-18z', moon: 'M20 14A9 9 0 119 3a7 7 0 0011 11z', sun: 'M12 7a5 5 0 100 10 5 5 0 000-10z M12 1v3 M12 20v3 M1 12h3 M20 12h3 M4 4l2 2 M18 18l2 2 M4 20l2-2 M18 6l2-2',
    rocket: 'M12 2c4 2 6 6 6 10l-3 3H9l-3-3c0-4 2-8 6-10z M9 15l-3 4 4-1 M15 15l3 4-4-1 M12 8a1.5 1.5 0 100 3 1.5 1.5 0 000-3z', atom: 'M12 10.5a1.5 1.5 0 100 3 1.5 1.5 0 000-3z M12 4c5 0 9 3.6 9 8s-4 8-9 8-9-3.6-9-8 4-8 9-8z M5 5c3-2 9 2 13 9 M19 5c-3-2-9 2-13 9' };
  var PF_NAMES = Object.keys(PF_ICONS);
  function pfpParse(a) {
    var m = /^pfp:(warrior|archer|wizard|engineer|striker):(idle|attack|hit|win|lose):(head|bust|full):([0-9])(?::([a-z0-9_.]*))?$/.exec(a || '');
    if (m) { var C = window.HubIcons && HubIcons.CLASSES && HubIcons.CLASSES[m[1]]; return { cls: m[1], pose: m[2], view: m[3], tier: +m[4], cos: m[5] ? m[5].split('.') : [], bg: 'linear-gradient(160deg,' + (C ? C.tint : '#e8eef5') + ',' + (C ? C.c + '66' : '#cdd8e4') + ')' }; }
    m = /^pfp:i:([a-z]{2,12}):([0-9])$/.exec(a || '');
    if (m && PF_ICONS[m[1]]) return { icon: m[1], col: +m[2], bg: 'hsl(' + (m[2] * 36 + 200) % 360 + ',55%,46%)' };
    return null;
  }
  function pfp(pf, size) {
    if (pf.icon) return '<svg viewBox="0 0 24 24" width="' + Math.round(size * .62) + '" height="' + Math.round(size * .62) + '" fill="rgba(255,255,255,.22)" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + PF_ICONS[pf.icon] + '"/></svg>';
    if (!window.HubChars) return '';
    var V = { head: [100, 76, 112], bust: [100, 100, 190], full: [100, 120, 270] }[pf.view], u = size / V[2];
    var svg = HubChars.svg(pf.cls, pf.tier, pf.pose, { size: 100, id: 'pf' + pf.cls + pf.pose + pf.tier + (pf.cos || []).length, cos: pf.cos });
    return svg.replace('<svg ', '<svg style="position:absolute;max-width:none;width:' + (240 * u).toFixed(1) + 'px;height:' + (280 * u).toFixed(1) + 'px;left:' + (size / 2 - (V[0] + 20) * u).toFixed(1) + 'px;top:' + (size / 2 - (V[1] + 20) * u).toFixed(1) + 'px" ');
  }
  function avatar(p, size) {
    size = size || 36; var name = p.display_name || p.username || '?', hue = 0;
    for (var i = 0; i < (p.username || '').length; i++) hue = (hue * 31 + p.username.charCodeAt(i)) % 360;
    var ini = esc(name.trim().charAt(0).toUpperCase()), st = 'width:' + size + 'px;height:' + size + 'px;font-size:' + Math.round(size * .42) + 'px';
    var pf = pfpParse(p.avatar);
    if (pf) return '<span class="av pfp" style="' + st + ';background:' + pf.bg + ';display:inline-flex;position:relative;overflow:hidden;border-radius:50%;flex:none;vertical-align:middle">' + pfp(pf, size) + '</span>';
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
  /* stats a player can put on the card: key -> [picker label, fn(card data, user stats, earned titles) -> [value, caption]] */
  var DEFAULT_STATS = ['streak', 'best_streak', 'quizzes', 'answered', 'time', 'accuracy', 'subjects', 'titles'];
  var N = function (v) { return v == null ? '–' : Number(v).toLocaleString(); }, PC = function (a, b) { return b ? Math.round(100 * a / b) + '%' : '–'; };
  var STATS = {
    streak: ['Day streak', function (m) { return [m.streak == null ? '–' : m.streak + (m.streak === 1 ? ' day' : ' days'), 'streak']; }],
    best_streak: ['Best streak', function (m) { return [m.best_streak == null ? '–' : m.best_streak + 'd', 'best streak']; }],
    level: ['Level', function (m) { return [String(m.level || level(m.xp || 0, m.cls).level), 'level']; }],
    xp: ['Total XP', function (m) { return [m.xp == null ? '–' : N(m.xp), 'total XP']; }],
    quizzes: ['Quizzes taken', function (m, s) { return [s ? N(s.quizzes) : '–', 'quizzes']; }],
    answered: ['Questions answered', function (m, s) { return [s ? N(s.answered) : '–', 'questions']; }],
    correct: ['Correct answers', function (m, s) { return [s ? N(s.correct) : '–', 'correct']; }],
    time: ['Quiz time', function (m, s) { return [s ? dur(s.secs) : '–', 'quiz time']; }],
    accuracy: ['Accuracy', function (m, s) { return [s && s.answered ? PC(s.correct, s.answered) : '–', 'accuracy']; }],
    subjects: ['Subjects tried', function (m, s) { return [s ? String(s.subjects) : '–', 'subjects']; }],
    titles: ['Titles earned', function (m, s, t) { return [String(t.length), 'of ' + ACH_ORDER.length + ' titles']; }],
    uniq: ['Different questions met', function (m, s) { return [s && s.uniq != null ? N(s.uniq) : '–', 'unique questions']; }],
    active_days: ['Days studied', function (m, s) { return [s && s.active_days != null ? N(s.active_days) : '–', 'days studied']; }],
    best_day: ['Best day (XP)', function (m, s) { return [s && s.best_day != null ? N(s.best_day) : '–', 'best day XP']; }],
    perfect: ['Flawless quizzes', function (m, s) { return [s && s.perfect != null ? N(s.perfect) : '–', 'flawless']; }],
    chests: ['Chests opened', function (m, s) { return [s && s.chests != null ? N(s.chests) : '–', 'chests']; }],
    friends: ['Friends', function (m, s) { return [s && s.friends != null ? N(s.friends) : '–', 'friends']; }],
    duels: ['Duels played', function (m, s) { return [s && s.duels != null ? N(s.duels) : '–', 'duels played']; }],
    duel_wins: ['Duel wins', function (m, s) { return [s && s.duel_wins != null ? N(s.duel_wins) : '–', 'duel wins']; }],
    duel_rate: ['Duel win rate', function (m, s) { return [s && s.duels ? PC(s.duel_wins, s.duels) : '–', 'duel win rate']; }],
    duel_streak: ['Best duel streak', function (m, s) { return [s && s.duel_streak != null ? N(s.duel_streak) : '–', 'duel streak']; }],
    duel_kos: ['Knockouts', function (m, s) { return [s && s.duel_kos != null ? N(s.duel_kos) : '–', 'knockouts']; }],
    duel_crits: ['Critical hits', function (m, s) { return [s && s.duel_crits != null ? N(s.duel_crits) : '–', 'crits']; }],
    read_total: ['Time reading', function (m, s) { return [s && s.read_secs != null ? dur(s.read_secs) : '–', 'reading time']; }],
    read_best: ['Longest reading day', function (m, s) { return [s && s.read_best != null ? dur(s.read_best) : '–', 'longest reading day']; }]
  };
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
    var keys = (m.card_stats && m.card_stats.length ? m.card_stats : DEFAULT_STATS).filter(function (k) { return STATS[k]; }).slice(0, 8), chips = keys.map(function (k) { return STATS[k][1](m, st, titles); });
    chips.forEach(function (c, i) { o += chip(X0 + (i % 4) * 193, y + Math.floor(i / 4) * 108, c[0], c[1]); });
    y += 108 * Math.max(1, Math.ceil(chips.length / 4)) + 14;
    /* titles with labels */
    o += '<text x="' + X0 + '" y="' + y + '" font-size="15" font-weight="700" fill="#fff" fill-opacity=".7" ' + F + ' letter-spacing="2">TITLES</text>'; y += 14;
    if (!titles.length) { o += '<text x="' + X0 + '" y="' + (y + 40) + '" font-size="22" fill="#fff" fill-opacity=".7" ' + F + '>None yet</text>'; y += 64; }
    else shown.forEach(function (k, i) {
      var col = i % 5, row = Math.floor(i / 5), cx = X0 + 75 + col * 150, ty = y + row * 112, lab = wrap(ACH[k][0], 14).slice(0, 2);
      o += (k === m.title_key ? '<rect x="' + (cx - 70) + '" y="' + (ty - 4) + '" width="140" height="104" rx="16" fill="#fff" fill-opacity=".16" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>' : '') + put(I.title(k, 54), cx - 27, ty) +
        lab.map(function (ln, j) { return '<text x="' + cx + '" y="' + (ty + 76 + j * 19) + '" font-size="16" font-weight="600" fill="#fff" text-anchor="middle" ' + F + '>' + esc(ln) + '</text>'; }).join('');
      if (i === shown.length - 1) y = ty + 112;
    });
    var H = Math.max(y + 150, 860);
    /* left column */
    var lg = [['day', 'DAILY'], ['week', 'WEEKLY'], ['month', 'MONTHLY']].map(function (k, i) {
      var t = T[k[0]] || 0, x = 70 + i * 92;
      return put(I.league(t, 64, m.ranks && m.ranks[k[0]]), x - 2, 436) + '<text x="' + (x + 30) + '" y="520" font-size="13" font-weight="700" fill="#fff" fill-opacity=".8" text-anchor="middle" ' + F + '>' + k[1] + '</text><text x="' + (x + 30) + '" y="538" font-size="15" font-weight="700" fill="#fff" text-anchor="middle" ' + F + '>' + I.LEAGUES[t].n + '</text>';
    }).join('');
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" font-family="Georgia,\'Times New Roman\',serif">' +
      '<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + C.c + '"/><stop offset="1" stop-color="' + C.d + '"/></linearGradient></defs>' +
      '<rect data-layer="bg" width="' + W + '" height="' + H + '" fill="url(#cg)"/><g data-layer="pat">' + I.pattern(m.pattern || 'plain', W, H, 'c') + '</g>' + '<circle cx="1090" cy="80" r="260" fill="#fff" fill-opacity=".06"/><circle cx="160" cy="' + (H - 20) + '" r="220" fill="#fff" fill-opacity=".06"/>' +
      '<rect x="24" y="24" width="' + (W - 48) + '" height="' + (H - 48) + '" rx="30" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="3"/>' +
      put(I.tier(cls, L.tier, 250), 70, 70) + '<rect x="70" y="334" width="250" height="40" rx="20" fill="#fff" fill-opacity=".18"/><text x="195" y="362" font-size="22" font-weight="700" fill="#fff" text-anchor="middle" ' + F + '>' + esc(L.tierInfo.range.toUpperCase()) + '</text>' +
      '<text x="70" y="418" font-size="14" font-weight="700" fill="#fff" fill-opacity=".7" ' + F + ' letter-spacing="2">LEAGUES</text><g data-layer="fg">' + lg + '</g>' + o +
      (w.HubChars ? '<g data-layer="fg">' + put(w.HubChars.svg(cls, L.tier, 'idle', { size: Math.min(200, (H - 48 - 560) / 1.4), id: 'card', cos: m.cos }), 70 + (250 - Math.round(Math.min(200, (H - 48 - 560) / 1.4) * 1.2)) / 2, 556) + '</g>' : '') +
      '<g opacity=".6" transform="translate(' + (W - 330) + ' ' + (H - 120) + ')"><rect x="1.5" y="1.5" width="61" height="61" rx="14" fill="none" stroke="#fff" stroke-width="3"/><g fill="none" stroke="#fff" stroke-width="2.4"><rect x="14" y="12" width="36" height="7" rx="3.5"/><rect x="14" y="23" width="27" height="7" rx="3.5"/><rect x="14" y="34" width="32" height="7" rx="3.5"/><rect x="14" y="45" width="20" height="7" rx="3.5"/></g></g>' +
      '<g opacity=".6" fill="#fff" ' + F + ' font-weight="600"><text x="' + (W - 330 + 76) + '" y="' + (H - 92) + '" font-size="20">Study with me on</text><text x="' + (W - 330 + 76) + '" y="' + (H - 64) + '" font-size="20">Study Dashboards</text></g></svg>';
  }
  function cardPNG(svg) {
    return new Promise(function (res, rej) {
      var img = new Image();
      img.onload = function () { var c = document.createElement('canvas'); c.width = img.naturalWidth || 1200; c.height = img.naturalHeight || 720; c.getContext('2d').drawImage(img, 0, 0); c.toBlob(function (b) { b ? res(b) : rej(new Error('png')); }, 'image/png'); };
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
  var hcPin = false;
  function hcHide() { if (hcPin) return; clearTimeout(hcT); hcT = setTimeout(function () { if (hcEl) hcEl.hidden = true; hcFor = null; }, 160); }
  /* right-click (or long-press) a name in the chat: that player's card opens and stays until you click elsewhere */
  function showCardFor(el, u) {
    if (!u) return; el.setAttribute('data-user', u); hcPin = true; hcShow(el);
    if (hcEl) hcEl.style.zIndex = 2147483000;
    setTimeout(function () {
      var off = function (e) { if (e.type === 'keydown' && e.key !== 'Escape') return; if (e.type !== 'keydown' && hcEl && hcEl.contains(e.target)) return; hcPin = false; if (hcEl) hcEl.hidden = true; hcFor = null; ['mousedown', 'keydown', 'touchstart'].forEach(function (t) { document.removeEventListener(t, off, true); }); };
      ['mousedown', 'keydown', 'touchstart'].forEach(function (t) { document.addEventListener(t, off, true); });
    }, 0);
  }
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
  /* a friend code arrives as ?code=XXXX on any page: keep it until there is a profile to link it to */
  try { var qc = new URLSearchParams(location.search).get('code'); if (qc && /^[A-Za-z0-9]{4,16}$/.test(qc)) localStorage.setItem('hub.fcode', qc.toUpperCase()); } catch (e) {}
  var redeeming = false;
  function autoRedeem(m) {
    var c = null; try { c = localStorage.getItem('hub.fcode'); } catch (e) {}
    if (!c || redeeming || !m || !m.username) return; redeeming = true;
    rpc('social_redeem_code', { p_code: c }).then(function (r) { try { localStorage.removeItem('hub.fcode'); } catch (e) {} toast('🤝 Friend code applied: you are now friends with @' + r.giver + (r.status === 'queued' ? ' (waiting for a free slot)' : '. They earn a bit of your XP for a week.')); }, function (e) {
      var k = e && (e.message || e.code || ''); if (/code_used|bad_code|own_code/.test(String(k))) { try { localStorage.removeItem('hub.fcode'); } catch (x) {} } redeeming = false; });
  }
  function setMe(m) {
    memo = m; setTimeout(function () { autoRedeem(m); }, 800); memoSet = true; memoT = Date.now();
    try { if (m) localStorage.setItem(CK, JSON.stringify(m)); else localStorage.removeItem(CK); } catch (e) {}
    applyTheme(m && m.username ? m.cls : (m === undefined ? 'none' : 'none')); paint(); emit(); if (w.HubCelebrate && m) { try { w.HubCelebrate.check(m); } catch (e) {} }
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
    rpc: rpc, me: me, level: level, avatar: avatar, esc: esc, friendly: friendly, tz: tz, ACH: ACH, ACH_ORDER: ACH_ORDER, applyTheme: applyTheme, chatUi: chatUi, setChatUi: setChatUi, themeOn: themeOn, setThemeOn: setThemeOn, cardSVG: cardSVG, STATS: STATS, DEFAULT_STATS: DEFAULT_STATS, cardPNG: cardPNG,
    onchange: function (f) { listeners.push(f); }, cached: cached,
    createProfile: function (o) { return rpc('social_create_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_tz: tz(), p_share: o.share || 'basic' }).then(function (m) { setMe(m); return rpc('social_backfill').then(function (b) { return me(true).then(function (m2) { return { me: m2, awarded: (b && b.awarded) || 0 }; }); }); }); },
    updateProfile: function (o) { return rpc('social_update_profile', { p_username: o.username, p_display: o.display, p_avatar: o.avatar || '', p_discoverable: !!o.discoverable, p_share: o.share }).then(function (m) { setMe(m); return m; }); },
    friends: function () { return rpc('social_friends'); },
    find: function (u) { return rpc('social_find', { p_username: u }); },
    request: function (u) { return rpc('social_request', { p_username: u }); },
    respond: function (u, yes) { return rpc('social_respond', { p_username: u, p_accept: !!yes }); },
    remove: function (u) { return rpc('social_remove', { p_username: u }); },
    card: function (u) { return rpc('social_card', { p_username: u }); },
    cachedMe: function () { return memoSet ? memo : null; },
    friendCodes: function () { return rpc('social_friend_codes'); },
    redeemCode: function (c) { return rpc('social_redeem_code', { p_code: c }); },
    allocateFreeze: function (k) { return rpc('social_allocate_freeze', { p_kind: k }).then(function (r) { return me(true).then(function () { return r; }); }); },
    duelHistory: function () { return rpc('social_duel_history', { p_limit: 60 }); },
    setAvatar: function (a) { return rpc('social_set_avatar', { p_avatar: a || '' }).then(function (m) { return me(true).then(function () { return m; }); }); },
    setOnline: function (v) { return rpc('social_set_online', { p_show: !!v }).then(function () { return me(true); }); },
    ping: function () { return rpc('social_ping'); },
    PF_NAMES: PF_NAMES, pfpParse: pfpParse, poolInfo: poolInfo,
    leagues: function () { return rpc('social_leagues', { p_tz: tz() }); },
    setClass: function (c) { return rpc('social_set_class', { p_class: c || null }).then(function () { return me(true); }); },
    setCardStats: function (ks) { return rpc('social_set_card_stats', { p_keys: ks || [] }).then(function () { return me(true); }); },
    setCard: function (p, sc) { return rpc('social_set_card', { p_pattern: p || 'plain', p_showcase: sc || [] }).then(function () { return me(true); }); },
    setTitle: function (k) { return rpc('social_set_title', { p_key: k || null }).then(function () { return me(true); }); },
    leaderboard: function (period) { return rpc('social_leaderboard', { p_period: period, p_tz: tz() }); },
    feed: function (n) { return rpc('social_feed', { p_limit: n || 30 }); },
    rewardState: function () { return rpc('social_reward_state'); },
    rewardClaim: function () { return rpc('social_reward_claim').then(function (r) { return me(true).then(function () { return r; }); }); },
    openChest: function (tier) { return rpc('social_open_chest', { p_tier: tier || 'daily' }).then(function (r) { return me(true).then(function () { return r; }); }); },
    useItem: function (k) { return rpc('social_use_item', { p_item: k }).then(function () { return me(true); }); },
    breakthrough: function (k) { return rpc('social_breakthrough', { p_kind: k, p_tz: tz() }).then(function (r) { return me(true).then(function () { return r; }); }); },
    bonusClaim: function () { return rpc('social_bonus_claim', {}); },
    chestLog: function (before, n) { return rpc('social_chest_log', { p_before: before || null, p_limit: n || 40 }); },
    quests: function () { return rpc('social_quests', { p_tz: tz() }); },
    questEvent: function (k) { return rpc('social_quest_event', { p_kind: k }).catch(function () {}); },
    questClaim: function (id) { return rpc('social_quest_claim', { p_id: id }); },
    global: function (period, scope) { return rpc('social_global', { p_period: period, p_tz: tz(), p_scope: scope || 'league' }); },
    setGlobal: function (on) { return rpc('social_set_global', { p_on: !!on }).then(function () { return me(true); }); },
    xpLog: function (before, n) { return rpc('social_xp_log', { p_before: before || null, p_limit: n || 40 }); },
    saveLoadout: function (slot, name, ids) { return rpc('social_save_loadout', { p_slot: slot, p_name: name || null, p_ids: ids }).then(function () { return me(true); }); },
    setCos: function (ids) { return rpc('social_set_cos', { p_ids: ids || [] }).then(function () { return me(true); }); },
    setChat: function (t, b) { return rpc('social_set_chat', { p_theme: t || 'default', p_bg: b || 'none' }).then(function () { return me(true); }); },
    moments: function (u) { return rpc('social_moments', { p_with: u }); },
    cheer: function (u, act, kind) { return rpc('social_cheer', { p_to: u, p_act: act, p_kind: kind }); },
    leave: function () { return rpc('social_delete_me').then(function () { setMe(null); }); }
  };

  /* ---------- daily chest: cosmetics found in chests ---------- */
  var THEMES = { ocean: ['Ocean', '#1f6fb2', 'common'], forest: ['Forest', '#2f7d4f', 'common'], berry: ['Berry', '#a23b72', 'common'], sunset: ['Sunset', 'linear-gradient(135deg,#f2994a,#d6336c)', 'rare'],
    midnight: ['Midnight', '#1d2a55', 'rare'], mono: ['Graphite', '#3a3a3a', 'rare'], aurora: ['Aurora', 'linear-gradient(135deg,#17a589,#6c5ce7)', 'epic'], gold: ['Royal Gold', 'linear-gradient(135deg,#d4a017,#8a6508)', 'legendary'],
    steel: ['Steel', '#51607a', 'common'], crimson: ['Crimson', '#a8242f', 'rare'], ember: ['Ember', 'linear-gradient(135deg,#f2812b,#b3261e)', 'rare'], venom: ['Venom', 'linear-gradient(135deg,#2fb84a,#6b2fa8)', 'epic'], champion: ['Champion', 'linear-gradient(135deg,#ffd54a,#d4371e)', 'legendary'], mythic: ['Mythic', 'linear-gradient(135deg,#1a0d33,#6a2fc0 45%,#e04a9a 75%,#2fd0e8)', 'legendary'] };
  /* animated chat colours: [name, background, rarity, kind] — flow = drifting gradient, shine = highlight sweeping over a base colour */
  var SH = function (base) { return 'linear-gradient(105deg,transparent 38%,rgba(255,255,255,.6) 50%,transparent 62%),' + base; };
  [['rainbow', 'Rainbow Flow', 'linear-gradient(90deg,#ff5a5f,#ffb400,#7ed957,#2fb8ac,#5a7bff,#c05cff,#ff5a5f)', 'legendary', 'flow'],
   ['neon', 'Neon Pulse', 'linear-gradient(90deg,#00c6ff,#7a5cff,#ff2fb3,#7a5cff,#00c6ff)', 'epic', 'flow'],
   ['magma', 'Magma', 'linear-gradient(90deg,#7a0f0f,#ff5a1f,#ffb347,#ff5a1f,#7a0f0f)', 'epic', 'flow'],
   ['current', 'Deep Current', 'linear-gradient(90deg,#0a4a7a,#1f8fd8,#2fd0c8,#1f8fd8,#0a4a7a)', 'rare', 'flow'],
   ['candy', 'Cotton Candy', 'linear-gradient(90deg,#ff7ab8,#b98bff,#6fd3ff,#b98bff,#ff7ab8)', 'rare', 'flow'],
   ['toxic', 'Toxic Slime', 'linear-gradient(90deg,#2a7a1f,#7ed93a,#d4f23a,#7ed93a,#2a7a1f)', 'epic', 'flow'],
   ['sunrise', 'Sunrise Glow', 'linear-gradient(90deg,#d6336c,#f2994a,#ffd54a,#f2994a,#d6336c)', 'rare', 'flow'],
   ['nebula', 'Nebula', 'linear-gradient(90deg,#1a0d33,#5a2fc0,#e04a9a,#2fd0e8,#5a2fc0,#1a0d33)', 'legendary', 'flow'],
   ['glacier', 'Glacier', 'linear-gradient(90deg,#3a7ab8,#8fd8f0,#e8f8ff,#8fd8f0,#3a7ab8)', 'epic', 'flow'],
   ['gilded', 'Gilded Shimmer', SH('linear-gradient(135deg,#d4a017,#8a6508)'), 'legendary', 'shine'],
   ['chrome', 'Chrome', SH('linear-gradient(135deg,#6a7280,#3a4250)'), 'epic', 'shine'],
   ['rosegold', 'Rose Gold', SH('linear-gradient(135deg,#d98a8a,#a85a66)'), 'rare', 'shine'],
   ['emeraldshine', 'Emerald Shimmer', SH('linear-gradient(135deg,#1f9e6a,#0b5a3a)'), 'epic', 'shine']
  ].forEach(function (t) { THEMES[t[0]] = [t[1], t[2], t[3], t[4]]; });
  /* epic and legendary colours run their own layered animation (hub-anim.css, generated by tools/gen_anim.py) */
  ['neon', 'magma', 'toxic', 'glacier', 'aurora', 'venom', 'chrome', 'emeraldshine', 'rainbow', 'nebula', 'gilded', 'gold', 'champion', 'mythic'].forEach(function (k) { if (THEMES[k]) THEMES[k][3] = k; });
  var BGS = { dots: ['Dots', 'common'], paper: ['Notebook', 'common'], grid: ['Graph paper', 'common'], waves: ['Waves', 'rare'], stars: ['Stardust', 'rare'], blueprint: ['Blueprint', 'rare'], night: ['Night sky', 'epic'], shields: ['Shield wall', 'rare'], arena: ['Arena sand', 'rare'], blades: ['Crossed blades', 'epic'], colosseum: ['Colosseum', 'epic'], lava: ['Lava flow', 'legendary'], mythic: ['Mythic crystal', 'legendary'],
    rain: ['Rainfall', 'rare', 1], snow: ['Snowfall', 'rare', 1], cloudsbg: ['Drifting clouds', 'rare', 1], petals: ['Sakura fall', 'rare', 1], starfield: ['Warp stars', 'epic', 1], bubblesbg: ['Deep sea', 'epic', 1], confettibg: ['Confetti', 'epic', 1],
    fireflybg: ['Fireflies', 'epic', 1], sunsetwave: ['Sunset waves', 'epic', 1], aurorabg: ['Aurora curtain', 'legendary', 1], matrixbg: ['Code rain', 'legendary', 1], neongrid: ['Synthwave', 'legendary', 1], embersbg: ['Rising embers', 'legendary', 1] };
  var RARITY = { common: ['Common', '#6b7a70'], rare: ['Rare', '#3b7dd8'], epic: ['Epic', '#8e4fd0'], legendary: ['Legendary', '#e0a21b'] };
  var PATNAME = {}; (I.PATTERNS || []).forEach(function (p) { PATNAME[p[0]] = p[1]; });
  function chestSVG(sz, st, tier) {
    var P = tier === 'gold' ? { lid: '#e0a81c', band: '#fff0a8', body: '#c88a10', dark: '#9c6606', lock: '#fff7c9', keyh: '#7a4f04', glow: '#ffe066' } : tier === 'silver' ? { lid: '#9aa6b5', band: '#e4ebf3', body: '#7c8797', dark: '#626d7c', lock: '#f4f7fb', keyh: '#5a6472', glow: '#cfe8ff' } : { lid: '#b57c36', band: '#d9a63c', body: '#9a6a2e', dark: '#7d5421', lock: '#f1c65a', keyh: '#7a5410', glow: '#ffd24a' };
    var lid = '<path d="M14 38C14 14 82 14 82 38Z" fill="' + P.lid + '"/><rect x="30" y="20" width="6" height="18" fill="' + P.band + '"/><rect x="60" y="20" width="6" height="18" fill="' + P.band + '"/>';
    return '<svg class="chest-svg ' + st + '" width="' + sz + '" height="' + Math.round(sz * .83) + '" viewBox="0 0 96 80" aria-hidden="true">' + (st === 'ready' ? '<circle cx="48" cy="44" r="42" fill="' + P.glow + '" opacity=".3" class="chest-glow"/>' : '') +
      '<rect x="14" y="38" width="68" height="34" rx="5" fill="' + P.body + '"/><rect x="14" y="38" width="68" height="8" fill="' + P.dark + '"/><rect x="30" y="38" width="6" height="34" fill="' + P.band + '"/><rect x="60" y="38" width="6" height="34" fill="' + P.band + '"/>' +
      (st === 'open' ? '<path d="M20 38L76 38 68 6 28 6Z" fill="#fff4b8" opacity=".6"/><g transform="rotate(-62 14 38)">' + lid + '</g>' : lid + '<rect x="42" y="34" width="12" height="15" rx="2.5" fill="' + P.lock + '"/><circle cx="48" cy="41" r="2.2" fill="' + P.keyh + '"/>') + '</svg>';
  }
  function rewardInfo(r) {
    var rar = RARITY[r.rarity] || RARITY.common, k = r.key, name, kind, prev;
    if (r.kind === 'theme') { name = (THEMES[k] || [k])[0]; kind = 'Chat colour'; prev = '<span class="rw-bub"' + ((THEMES[k] || [])[3] ? ' data-an="' + THEMES[k][3] + '"' : '') + ' style="background:' + (THEMES[k] || [0, '#2f6b4f'])[1] + '">Hello!</span>'; }
    else if (r.kind === 'bg') { name = (BGS[k] || [k])[0]; kind = 'Chat background'; prev = '<span class="bgp" data-hcbg="' + esc(k) + '"></span>'; }
    else if (r.kind === 'pat') { name = PATNAME[k] || k; kind = 'Card pattern'; prev = I.patternSwatch(k, 'archer', 150); }
    else if (r.kind === 'title') { name = (ACH[k] || [k])[0]; kind = 'Title'; prev = I.title(k, 84); }
    else if (r.kind === 'cos' && w.HubCos && w.HubCos.BY[k]) { var cc = w.HubCos.BY[k]; name = cc.name; kind = 'Class cosmetic · ' + w.HubCos.SLOTS[cc.slot]; prev = w.HubChars ? w.HubChars.svg(cc.cls, 3, 'win', { size: 110, id: 'rw', cos: [k] }) : '<span style="font-size:48px">🎩</span>'; }
    else if (r.kind === 'item' && ITEMS[k]) { name = ITEMS[k][0]; kind = 'Consumable · ' + ITEMS[k][3]; prev = '<span style="font-size:54px">' + ITEMS[k][1] + '</span>'; }
    else { name = '+' + (r.xp || 60) + ' XP'; kind = 'Bonus (you have found everything!)'; prev = '<span style="font-size:48px">⭐</span>'; }
    return { name: name, kind: kind, prev: prev, rar: rar };
  }
  function chestOne(c, tier, compact) {
    var silver = tier === 'silver', nm = silver ? 'Silver chest' : 'Daily chest', st = c.opened ? 'open' : c.xp >= c.goal ? 'ready' : 'idle', pct = Math.min(100, Math.round(100 * c.xp / c.goal));
    var all = silver && c.opened, nth = silver ? ' ' + Math.min(c.n || 1, 3) + ' of 3' : ' #' + (c.n || 1);
    return '<div class="chest-card' + (compact ? ' compact' : '') + (silver ? ' silver' : '') + '"><button type="button" class="hub-chest" data-chest="' + st + '" data-tier="' + tier + '" aria-label="' + (st === 'ready' ? 'Open your ' + nm.toLowerCase() : nm) + '"' + (st === 'ready' ? '' : ' tabindex="-1"') + '>' + chestSVG(compact ? 52 : 84, st, tier) + '</button>' +
      '<div class="chest-main"><div class="chest-top"><b>' + nm + nth + '</b><span class="muted small">' + (all ? 'all 3 opened' : Math.min(c.xp, c.goal) + ' / ' + c.goal + ' XP' + (st === 'ready' ? ' · tap to open' : '')) + '</span></div>' +
      '<div class="xp-bar chest-bar" role="progressbar" aria-valuenow="' + pct + '" aria-valuemin="0" aria-valuemax="100"><i style="width:' + pct + '%"></i></div></div>' +
      '<button type="button" class="chest-i" data-pool="' + tier + '" aria-label="What can the ' + nm.toLowerCase() + ' contain?" title="What can it contain?">i</button></div>';
  }
  /* what a chest can hold: rarity odds, plus (daily only) a grid of the consumables */
  function poolInfo(tier) {
    var gold = tier === 'gold', silver = tier === 'silver' || gold, odds = gold ? [['legendary', '30%'], ['epic', '70%'], ['rare', '—'], ['common', '—']] : silver ? [['legendary', '12%'], ['epic', '30%'], ['rare', '58%'], ['common', '—']] : [['legendary', '2%'], ['epic', '8%'], ['rare', '28%'], ['common', '62%']];
    var ov = document.createElement('div'); ov.className = 'chest-ov'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Chest contents');
    var rows = odds.map(function (o) { var r = RARITY[o[0]]; return '<div class="pool-r"><span class="rar-tag" style="background:' + r[1] + '">' + r[0] + '</span><i style="--w:' + (parseFloat(o[1]) || 0) + '%;--c:' + r[1] + '"></i><b>' + o[1] + '</b></div>'; }).join('');
    var grid = silver ? '' : '<h4 style="margin:12px 0 6px">Consumables <span class="muted small">(about 1 chest in 3 holds one)</span></h4><div class="pool-grid">' + ITEM_ORDER.filter(function (k) { return k !== 'freeze2'; }).concat(['freeze2']).map(function (k) { var it = ITEMS[k], r = RARITY[it[2]]; return '<div class="pool-c" style="border-color:' + r[1] + '" title="' + esc(it[3]) + '"><span style="font-size:26px">' + it[1] + '</span><b>' + esc(it[0]) + '</b><span class="rar-tag" style="background:' + r[1] + '">' + r[0] + '</span></div>'; }).join('') + '</div>';
    ov.innerHTML = '<div class="chest-box pool-box"><h3 style="margin:0 0 4px">' + (gold ? 'Gold chest' : silver ? 'Silver chest' : 'Daily chest') + ' contents</h3><p class="muted small" style="margin:0 0 8px">' + (gold ? 'The best pool: epic or legendary only, from the same cosmetics as the silver chest. Opens on day 7 of your reward streak. ' : '') + (silver ? 'A better pool: never common. Cosmetics only (chat colours and backgrounds, card patterns, class outfits, titles).' : 'Cosmetics (chat colours and backgrounds, card patterns, class outfits, titles) or a consumable.') + ' Chance of each rarity' + (silver ? '' : ' (a streak and a Lucky Charm improve it)') + ':</p>' + rows + grid + '<button type="button" class="btn" id="pool-x" style="margin-top:12px">Close</button></div>';
    document.body.appendChild(ov);
    function close() { ov.remove(); document.removeEventListener('keydown', esck); }
    function esck(e) { if (e.key === 'Escape') close(); }
    document.addEventListener('keydown', esck); ov.onclick = function (e) { if (e.target === ov) close(); };
    ov.querySelector('#pool-x').onclick = close; ov.querySelector('#pool-x').focus();
  }
  function chestCard(m, compact) {
    return chestOne(m.chest || { goal: 150, xp: 0 }, 'daily', compact) + (m.silver ? chestOne(m.silver, 'silver', compact) : '');
  }
  function chestModal(m, done, tier) {
    var ov = document.createElement('div'); ov.className = 'chest-ov'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true'); ov.setAttribute('aria-label', 'Daily chest');
    ov.innerHTML = '<div class="chest-box"><div class="chest-stage">' + chestSVG(150, 'ready', tier).replace('chest-svg', 'chest-svg shake') + '</div><div class="chest-say">Opening…</div></div>';
    document.body.appendChild(ov);
    function close() { ov.remove(); document.removeEventListener('keydown', esck); done && done(); }
    function esck(e) { if (e.key === 'Escape') close(); }
    document.addEventListener('keydown', esck);
    var wait = new Promise(function (r) { setTimeout(r, 1300); });
    Promise.all([api.openChest(tier), wait]).then(function (x) {
      var r = x[0], info = rewardInfo(r), box = ov.querySelector('.chest-box'), eq = '';
      if (r.kind === 'theme' || r.kind === 'bg' || r.kind === 'pat' || r.kind === 'title') eq = '<button type="button" class="btn primary" id="rw-eq">' + (r.kind === 'title' ? 'Wear it' : 'Use it now') + '</button>';
      box.style.setProperty('--rc', info.rar[1]);
      box.innerHTML = '<div class="chest-stage">' + chestSVG(110, 'open', tier) + '</div><div class="rw ' + r.rarity + '"><div class="rw-prev">' + info.prev + '</div><div class="rw-rar" style="background:' + info.rar[1] + '">' + info.rar[0] + '</div><div class="rw-name">' + esc(info.name) + '</div><div class="muted small">' + esc(info.kind) + '</div></div><div class="chest-act">' + eq + '<button type="button" class="btn" id="rw-x">Close</button></div>';
      var b = box.querySelector('#rw-eq'); if (b) b.onclick = function () {
        var p = r.kind === 'theme' ? api.setChat(r.key, m.chat_bg) : r.kind === 'bg' ? api.setChat(m.chat_theme, r.key) : r.kind === 'pat' ? api.setCard(r.key, m.showcase || []) : api.setTitle(r.key);
        p.then(close, function (e) { b.textContent = friendly(e); });
      };
      box.querySelector('#rw-x').onclick = close; (b || box.querySelector('#rw-x')).focus();
    }).catch(function (e) { ov.querySelector('.chest-say').textContent = friendly(e); setTimeout(close, 2200); });
  }
  function bindChest(scope, done) {
    [].forEach.call(scope.querySelectorAll('.chest-i'), function (b) { b.onclick = function (e) { e.preventDefault(); e.stopPropagation(); poolInfo(b.dataset.pool); }; });
    [].forEach.call(scope.querySelectorAll('.hub-chest[data-chest=ready]'), function (b) { b.onclick = function (e) { e.preventDefault(); e.stopPropagation(); chestModal(memoSet ? memo : cached(), done, b.dataset.tier); }; });
  }
  var PATRAR = { blades: 'rare', shields: 'rare', arenaring: 'epic', flames: 'epic', crowns: 'legendary', topo: 'rare', bubbles: 'rare', pixels: 'epic', lightning: 'epic', galaxy: 'legendary', rain: 'rare', snowfall: 'rare', twinkle: 'rare', pulsegrid: 'rare', embers: 'epic', ripples: 'epic', drift: 'epic', sweep: 'epic', scanner: 'epic', matrix: 'epic', confetti: 'legendary', orbits: 'legendary', aurorafl: 'legendary' };
  api.PATRAR = PATRAR; api.THEMES = THEMES; api.BGS = BGS; api.RARITY = RARITY; api.chestSVG = chestSVG; api.chestCard = chestCard; api.bindChest = bindChest; api.rewardInfo = rewardInfo; api.mountQuests = mountQuests; api.mountRewardStreak = mountRewardStreak; api.mountGoldChest = mountGoldChest; api.showCardFor = showCardFor; api.QT = QT; api.rpc = rpc; api.ITEMS = ITEMS; api.ITEM_ORDER = ITEM_ORDER;
  w.HubSocial = api;


  /* ---------- daily quests + check-in bonus (home page) ---------- */
  var QT = { answer20: 'Answer 40 questions', answer50: 'Answer 100 questions', mixed: 'Finish a mixed quiz', subject: 'Finish a subject quiz', subjects2: 'Quizzes in 3 subjects', weak: 'Weak-topics quiz', acc80: 'Score 80%+', perfect: 'Perfect score', read_weak: 'Open a weak topic', read10: 'Read 20 minutes', read25: 'Read 45 minutes', pages2: 'Finish 2 notes pages', rcheck: 'Read-then-check x3', due15: 'Answer 15 due questions', due30: 'Answer 30 due questions', lecturecheck: 'Pass a lecture check', quizzes3: 'Finish 5 quizzes', subjects3: 'Quizzes in 4 subjects', uniq15: 'Meet 30 new questions', newtopic: 'Quiz 3 new topics', gchat: 'Group chat message', cheer: 'Cheer a friend', duelcrit: 'Land 3 crits', share: 'Share your invite link', weakfix: 'Fix your weak topics', weak3: 'Practise 3 weak topics', duel: 'Play a duel', duel3: 'Play 3 duels', duelwin: 'Win a duel', duelwin2: 'Win 3 duels', chat: 'Message a friend', all: 'Whole quest board cleared' };
  var QIC = { answer20: '✏️', answer50: '📚', mixed: '🔀', subject: '📘', subjects2: '🧭', weak: '🎯', acc80: '🏅', perfect: '💯', read_weak: '📖', read10: '⏱️', read25: '⏱️', pages2: '📄', rcheck: '🧠', due15: '⏳', due30: '⏳', lecturecheck: '🎓', share: '🔗', weakfix: '🩹', weak3: '🩹', duel: '⚔️', duel3: '⚔️', duelwin: '🏆', duelwin2: '🏆', chat: '💬', quizzes3: '📝', subjects3: '🌍', uniq15: '🆕', newtopic: '🧪', review: '🔎', insights: '📊', cheer: '🎉', gchat: '👥', duelcrit: '💥' };
  function timeLeft(ms) {
    var m = Math.max(0, Math.round((ms - Date.now()) / 60000)), h = Math.floor(m / 60);
    return h ? h + 'h ' + (m % 60) + 'm' : (m % 60) + 'm';
  }

  /* ---------- 7-day reward streak ---------- */
  var RS_CSS = '.rs-row{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin:12px 0}.rs-d{border:1.5px solid #d8e0db;border-radius:12px;padding:8px 2px;text-align:center;background:#fff;font-size:.78rem;position:relative}' +
    '.rs-d b{display:block;font-size:.85rem}.rs-d.done{background:#e3f4e8;border-color:#16a34a}.rs-d.now{border-color:#14532d;box-shadow:0 0 0 2px rgba(20,83,45,.25)}.rs-d svg{display:block;margin:2px auto}.rs-d .rs-n{color:#6a7a71}.rs-d .rs-i{font-size:22px;display:block;line-height:1.3}.rs-d .rs-r{display:block;font-size:.68rem;color:#4b5b52;line-height:1.15;min-height:2.3em}' +
    '@media(max-width:520px){.rs-d{font-size:.66rem;padding:6px 0}.rs-d svg{width:28px;height:auto}.rs-d b{font-size:.72rem}}';
  function rsCss() { if (!document.getElementById('rs-css')) { var st = document.createElement('style'); st.id = 'rs-css'; st.textContent = RS_CSS; document.head.appendChild(st); } }
  function itemName(k) { return (ITEMS[k] || [k])[0]; }
  /* claim today's streak reward and show what came out */
  function rewardClaimFlow(onDone, fail) {
    return api.rewardClaim().then(function (res) {
      var ov = document.createElement('div'); ov.className = 'chest-ov'; ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-modal', 'true');
      var close = function () { ov.remove(); onDone && onDone(); };
      if (res.chest && res.reward) {
        ov.innerHTML = '<div class="chest-box"><div class="chest-stage">' + chestSVG(150, 'ready', res.chest).replace('chest-svg', 'chest-svg shake') + '</div><div class="chest-say">Day ' + res.day + ': +' + res.xp + ' XP and a ' + res.chest + ' chest…</div></div>';
        document.body.appendChild(ov);
        setTimeout(function () {
          var info = rewardInfo(res.reward), bx = ov.querySelector('.chest-box'); bx.style.setProperty('--rc', info.rar[1]);
          bx.innerHTML = '<div class="chest-stage">' + chestSVG(110, 'open', res.chest) + '</div><div class="rw ' + res.reward.rarity + '"><div class="rw-prev">' + info.prev + '</div><div class="rw-rar" style="background:' + info.rar[1] + '">' + info.rar[0] + '</div><div class="rw-name">' + esc(info.name) + '</div><div class="muted small">' + esc(info.kind) + ' · +' + res.xp + ' XP</div></div><div style="margin-top:12px"><button type="button" class="btn primary" id="rw-x">Nice</button></div>';
          bx.querySelector('#rw-x').onclick = close;
        }, 1300);
      } else {
        var it = ITEMS[res.item] || ['Reward', '🎁', 'common', ''];
        ov.innerHTML = '<div class="chest-box"><div class="chest-stage" style="font-size:64px">' + it[1] + '</div><div class="rw"><div class="rw-name">Day ' + res.day + ': +' + res.xp + ' XP</div><div class="rw-name">+1 ' + esc(it[0]) + '</div><div class="muted small">' + esc(it[3] || '') + '</div></div><div style="margin-top:12px"><button type="button" class="btn primary" id="rw-x">Nice</button></div></div>';
        document.body.appendChild(ov); ov.querySelector('#rw-x').onclick = close;
      }
    }).catch(function (e) { fail && fail(e); });
  }
  function mountRewardStreak(box, onChange) {
    if (!box) return Promise.resolve();
    rsCss();
    function draw() {
      return api.rewardState().then(function (r) {
        if (!r) { box.hidden = true; return; }
        box.hidden = false;
        var days = r.days.map(function (d) {
          var done = r.claimed ? d.n <= r.next : d.n < r.next, now = !r.claimed && d.n === r.next;
          var ic = d.chest ? chestSVG(34, done ? 'open' : 'idle', d.chest) : '<span class="rs-i">' + (done ? '✅' : (ITEMS[d.item] || [0, '🎁'])[1]) + '</span>';
          var rw = d.chest ? (d.chest === 'gold' ? 'Gold chest' : 'Silver chest') : itemName(d.item);
          return '<div class="rs-d' + (done ? ' done' : '') + (now ? ' now' : '') + '"><span class="rs-n">Day ' + d.n + '</span>' + ic + '<b>+' + d.xp + ' XP</b><span class="rs-r">' + esc(rw) + '</span></div>';
        }).join('');
        var nd = r.days[r.next - 1], need = Math.max(0, r.need - r.xp_today), nm = nd.chest ? nd.chest + ' chest' : itemName(nd.item);
        var act = r.claimed ? '<span class="muted small">Claimed today. Come back tomorrow for day ' + (r.next % 7 + 1) + (r.next === 7 ? ' (a new set of rewards starts)' : '') + '.</span>'
          : r.can ? '<button type="button" class="btn primary" id="rs-go">Claim day ' + r.next + ': +' + nd.xp + ' XP + ' + esc(nm) + '</button>'
          : '<span class="muted small">Earn ' + need + ' more XP today (a short quiz or some reading) to claim day ' + r.next + '.</span>';
        box.innerHTML = '<div class="qhead"><h2>7-day reward streak</h2><span class="muted small">' + (r.streak ? r.streak + ' day' + (r.streak === 1 ? '' : 's') + ' in a row' : 'Start today') + ' · miss a day and it restarts · rewards are reshuffled every cycle</span></div><div class="rs-row">' + days + '</div><div>' + act + '</div>';
        var b = box.querySelector('#rs-go'); if (b) b.onclick = function () {
          b.disabled = true;
          rewardClaimFlow(function () { draw(); onChange && onChange(); }, function (e) { b.disabled = false; b.textContent = friendly(e); });
        };
      }).catch(function () { box.hidden = true; });
    }
    return draw();
  }
  /* home page: the gold chest (opens only on day 7 of the streak) and the free silver chest on day 3 */
  function mountGoldChest(box, onChange) {
    if (!box) return Promise.resolve();
    rsCss();
    return api.rewardState().then(function (r) {
      if (!r) { box.innerHTML = ''; return; }
      var day = r.claimed ? r.next : r.next - 1, ready = !r.claimed && r.next === 7 && r.can;
      var pct = Math.round(100 * Math.min(7, day) / 7), st = ready ? 'ready' : (r.claimed && r.next === 7 ? 'open' : 'idle');
      var msg = ready ? 'Day 7: tap to open' : r.claimed && r.next === 7 ? 'Opened today' : r.next === 7 && !r.can ? 'Earn ' + Math.max(0, r.need - r.xp_today) + ' more XP today to open it' : 'Opens on day 7 · ' + day + ' / 7';
      var free = !r.claimed && r.next === 3 && r.can;
      box.innerHTML = '<div class="chest-card compact gold"><button type="button" class="hub-chest" data-gold="' + st + '" aria-label="Gold chest"' + (ready ? '' : ' tabindex="-1"') + '>' + chestSVG(52, st, 'gold') + '</button>' +
        '<div class="chest-main"><div class="chest-top"><b>Gold chest</b><span class="muted small">' + esc(msg) + '</span></div><div class="xp-bar chest-bar"><i style="width:' + pct + '%;background:linear-gradient(90deg,#c88a10,#ffe066)"></i></div></div>' +
        '<button type="button" class="chest-i" data-pool="gold" aria-label="What can the gold chest contain?" title="What can it contain?">i</button></div>' +
        (free ? '<div class="chest-card compact silver" style="margin-top:8px"><button type="button" class="hub-chest" data-free="1" aria-label="Open free silver chest">' + chestSVG(52, 'ready', 'silver') + '</button><div class="chest-main"><div class="chest-top"><b>Free silver chest</b><span class="muted small">Streak day 3 · tap to open</span></div><span class="muted small">Does not count towards your 3 silver chests today.</span></div></div>' : '');
      var done = function () { mountGoldChest(box, onChange); onChange && onChange(); };
      box.querySelector('.chest-i').onclick = function (e) { e.preventDefault(); poolInfo('gold'); };
      var g = box.querySelector('[data-gold=ready]'); if (g) g.onclick = function () { rewardClaimFlow(done); };
      var f = box.querySelector('[data-free]'); if (f) f.onclick = function () { rewardClaimFlow(done); };
    }).catch(function () { box.innerHTML = ''; });
  }

  /* ---------- quest "Go": do the quest's next step for you (picks a random item when there is a list) ---------- */
  function rnd(a) { return a[Math.floor(Math.random() * a.length)]; }
  function shuf(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function goBank() { return fetch('/api/bank').then(function (r) { return r.json(); }); }
  function secQuiz(secs, count) { return '/quiz?' + secs.map(function (x) { return 'sec=' + encodeURIComponent(x.slug + '::' + x.label); }).join('&') + '&count=' + count + '&start=1'; }
  function sectionUrl(bank, x) {
    var s = bank.subjects.filter(function (y) { return y.slug === x.slug; })[0], n = x.page && x.page.split(':')[1];
    return s && n ? '/' + s.slug + '/' + (s.unit || 'module') + '/' + n + '#' + x.id.split(':').pop() : null;
  }
  function questGo(id) {
    var H = w.HubStore, here = function (u) { location.href = u; return true; };
    var fixed = { answer20: '/quiz?preset=quick&count=40', answer50: '/quiz?preset=quick&count=50', mixed: '/quiz?preset=quick&count=20', quizzes3: '/quiz?preset=quick&count=10', acc80: '/quiz?preset=quick&count=25', perfect: '/quiz?preset=quick&count=12',
      weak: '/quiz?preset=weak', weakfix: '/quiz?preset=weak', weak3: '/quiz?preset=weak', lecturecheck: '/lectures', share: '/social#friends',
      duel: '/duel', duel3: '/duel', duelwin: '/duel', duelwin2: '/duel', duelcrit: '/duel' };
    if (fixed[id]) return Promise.resolve(here(fixed[id]));
    if (id === 'chat' || id === 'cheer') return api.friends().then(function (f) {
      var list = (f && (f.friends || f)) || []; list = list.filter ? list.filter(function (x) { return x.username && (!x.status || x.status === 'accepted'); }) : [];
      if (!list.length) return here('/social#friends');
      if (w.HubChat && w.HubChat.open) { w.HubChat.open(rnd(list).username); return true; } return here('/social#friends');
    });
    if (id === 'gchat') return api.rpc('group_inbox').then(function (g) {
      g = g || []; if (!g.length) return here('/social#friends');
      if (w.HubChat && w.HubChat.open) { w.HubChat.open('g:' + rnd(g).id); return true; } return here('/social#friends');
    });
    return goBank().then(function (bank) {
      var S = H ? H.summarize() : { perSection: {} }, secs = [], byKey = {};
      bank.subjects.forEach(function (s) { s.sections.forEach(function (x) { var o = { id: x.id, slug: s.slug, label: x.label, page: x.page, n: x.n }; secs.push(o); byKey[s.slug + '::' + x.label] = o; }); });
      var asked = function (x) { return (S.perSection[x.slug + '::' + x.label] || { answered: 0 }).answered; };
      if (id === 'subject') return here('/' + rnd(bank.subjects).slug + '/quiz');
      if (id === 'subjects2' || id === 'subjects3') {
        var today = {}; try { H.read().attempts.forEach(function (a) { if (a.mode !== 'mixed' && H.dayKey(a.ts) === H.dayKey(Date.now())) today[a.subject] = 1; }); } catch (e) {}
        var left = bank.subjects.filter(function (s) { return !today[s.slug]; }); return here('/' + rnd(left.length ? left : bank.subjects).slug + '/quiz');
      }
      if (id === 'newtopic' || id === 'uniq15') {
        var fresh = secs.filter(function (x) { return asked(x) === 0 && x.n >= 3; });
        var pick = shuf(fresh.length >= 3 ? fresh : secs.sort(function (a, b) { return asked(a) - asked(b); }).slice(0, 12)).slice(0, id === 'newtopic' ? 3 : 4);
        return here(secQuiz(pick, id === 'newtopic' ? 15 : 30));
      }
      if (id === 'due15' || id === 'due30') {
        var seenS = secs.filter(function (x) { return asked(x) > 0; });
        return here(seenS.length ? '/quiz?qf=due&count=' + (id === 'due15' ? 20 : 35) + '&start=1' : '/quiz?preset=quick&count=20');
      }
      /* reading quests: a random weak topic's notes, otherwise an unread page */
      var targets = [];
      if (id === 'read_weak') {
        var weak = H ? H.weakSections(S, 3, 0.7) : []; weak.forEach(function (x) { var o = byKey[x.subject + '::' + x.section]; if (o && o.page) targets.push(o); });
        if (!targets.length) { return here('/quiz?preset=quick&count=15'); }
      } else {
        var rd = w.HubReadiness ? w.HubReadiness.compute(bank) : Promise.resolve(null);
        return rd.then(function (R) {
          var pool = secs.filter(function (x) { return x.page && (!R || !R.sec[x.id] || R.sec[x.id].st !== 'read'); });
          if (!pool.length) pool = secs.filter(function (x) { return x.page; });
          var o = rnd(pool); return here(sectionUrl(bank, o) || '/subjects');
        });
      }
      return here(sectionUrl(bank, rnd(targets)) || '/subjects');
    });
  }
  api.questGo = questGo;

  function mountQuests(box, onChange) {
    if (!box) return Promise.resolve();
    var timer = null;
    function draw() {
      return api.quests().then(function (q) {
        clearTimeout(timer);
        if (!q) { box.hidden = true; return; }
        box.hidden = false;
        var todo = q.quests.filter(function (x) { return !x.claimed; }).length, b = q.bonus || {}, ends = new Date(q.ends_at).getTime();
        box.innerHTML = '<div class="qhead"><h2>Daily quests</h2><span class="muted small">' + todo + ' to go · ' + timeLeft(ends) + ' left</span></div>' +
          '<div class="qrow qbonus' + (b.ready ? ' ready' : '') + '"><span class="q-ic">🎟️</span><div class="q-tx"><b>Check-in bonus</b><span class="muted small">' + (b.ready ? 'Ready to claim. Another one arrives every ' + b.every_h + ' hours.' : 'Next one in <span id="qb-t">' + timeLeft(b.next_at) + '</span>') + '</span></div>' +
            (b.ready ? '<button class="btn sm primary" data-bonus>Claim +' + b.xp + ' XP</button>' : '<span class="q-xp">+' + b.xp + ' XP</span>') + '</div>' +
          q.quests.map(function (x) {
            var pct = Math.round(100 * x.progress / x.target);
            return '<div class="qrow' + (x.claimed ? ' claimed' : '') + '"><span class="q-ic">' + (QIC[x.id] || '⭐') + '</span><div class="q-tx"><b>' + esc(x.title) + '</b><div class="xp-bar q-bar"><i style="width:' + pct + '%"></i></div><span class="muted small">' + x.progress + ' / ' + x.target + '</span></div>' +
              (x.claimed ? '<span class="q-done">✓ +' + x.xp + ' XP</span>' : x.done ? '<button class="btn sm primary" data-claim="' + x.id + '">Claim +' + x.xp + ' XP</button>' : '<button class="btn sm" data-go="' + x.id + '" title="Take me there">Go</button><span class="q-xp">+' + x.xp + ' XP</span>') + '</div>';
          }).join('') +
          '<div class="qrow qall' + (q.all.claimed ? ' claimed' : '') + '"><span class="q-ic">🎁</span><div class="q-tx"><b>Clear the whole board</b><span class="muted small">Bonus for finishing every quest today</span></div>' +
            (q.all.claimed ? '<span class="q-done">✓ +' + q.all.xp + ' XP</span>' : q.all.done ? '<button class="btn sm primary" data-claim="all">Claim +' + q.all.xp + ' XP</button>' : '<span class="q-xp">+' + q.all.xp + ' XP</span>') + '</div><div class="so-msg" id="qm" role="status"></div>';
        function after() { return me(true).then(function (m) { if (onChange) onChange(m); return draw(); }); }
        function fail(btn, e) { btn.disabled = false; var el = box.querySelector('#qm'); if (el) { el.className = 'so-msg err'; el.textContent = api.friendly(e); } }
        [].forEach.call(box.querySelectorAll('[data-claim]'), function (btn) { btn.onclick = function () { btn.disabled = true; api.questClaim(btn.dataset.claim).then(after).catch(function (e) { fail(btn, e); }); }; });
        [].forEach.call(box.querySelectorAll('[data-go]'), function (btn) { btn.onclick = function () { btn.disabled = true; btn.textContent = '…'; api.questGo(btn.dataset.go).catch(function () { btn.disabled = false; btn.textContent = 'Go'; }); }; });
        var bb = box.querySelector('[data-bonus]'); if (bb) bb.onclick = function () { bb.disabled = true; api.bonusClaim().then(after).catch(function (e) { fail(bb, e); }); };
        if (!b.ready && b.next_at) timer = setTimeout(draw, Math.min(60000, Math.max(1000, b.next_at - Date.now() + 500)));
      }).catch(function (e) { box.hidden = false; box.innerHTML = '<h2>Daily quests</h2><p class="so-msg err">' + esc(api.friendly(e)) + '</p>'; });
    }
    return draw();
  }

  /* ---------- nav chip, home card, XP toast ---------- */
  function paint() {
    var chip = document.querySelector('.nav-xp'), m = memoSet ? memo : cached();
    if (chip) {
      if (m && m.username) { chip.hidden = false; chip.textContent = 'Lv ' + level(m.xp, m.cls).level; chip.title = m.xp.toLocaleString() + ' XP'; } else chip.hidden = true;
    }
    var qc = document.getElementById('quest-card');
    if (qc) { if (!m || !m.username) qc.hidden = true; else if (!qc.dataset.mounted) { qc.dataset.mounted = '1'; mountQuests(qc, function () { paint(); }); } }
    var card = document.getElementById('xp-card');
    if (card) {
      if (!m || !m.username) { card.hidden = true; return; }
      var L = level(m.xp, m.cls), wk = (m.tiers && m.tiers.week) || 0, lg = I.LEAGUES[wk];
      card.hidden = false;
      card.innerHTML = '<a class="xp-row" href="/social" aria-label="Open friends and leagues"><span class="xp-badge">' + I.tier(m.cls, L.tier, 54) + '</span>' +
        '<div class="xp-main"><div class="xp-top"><b>Level ' + L.level + '</b> <span class="muted">' + esc(L.title) + '</span><span class="xp-league" style="--lc:' + lg.c + '"><span class="xp-lgi">' + I.league(wk, 16) + '</span>' + esc(lg.n) + ' league</span></div>' +
        '<div class="xp-bar" role="progressbar" aria-valuenow="' + L.pct + '" aria-valuemin="0" aria-valuemax="100"><i style="width:' + L.pct + '%"></i></div>' +
        '<div class="muted small">' + m.xp.toLocaleString() + ' XP · ' + L.need.toLocaleString() + ' to level ' + (L.level + 1) + ' · ' + (m.today_xp || 0) + ' today · ' + (m.week_xp || 0) + ' this week' + (m.streak ? ' · 🔥 ' + m.streak + '-day streak' : '') + '</div></div></a>';
      if (m.chest) { card.insertAdjacentHTML('beforeend', '<div class="xp-chest">' + chestCard(m, true) + '<div class="xp-gold" style="margin-top:10px"></div></div>'); bindChest(card, function () { paint(); }); mountGoldChest(card.querySelector('.xp-gold'), function () { me(true).then(function () { }); }); }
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
      if (m.chest && before.chest && !before.chest.opened && before.chest.xp < before.chest.goal && m.chest.xp >= m.chest.goal && !m.chest.opened) extra += '<div style="font-weight:700;font-size:12px;margin-top:2px">🎁 Your daily chest is ready! Open it on the home page or Profile.</div>';
      if ((m.unlocked || []).length > (before.unlocked || []).length) extra += '<div style="font-weight:700;font-size:12px;margin-top:2px">🗝 You discovered a hidden class! Check the Profile tab.</div>';
      if (gain <= 0 && !extra) return;
      toast((gain > 0 ? '+' + gain + ' XP' : '0 XP') + (up ? ' · 🎉 Level ' + level(m.xp, m.cls).level + '!' : '') + (up && !m.cls && level(m.xp).level >= 3 ? '<div style="font-size:12px;font-weight:600">Class unlocked: choose one on the Profile tab</div>' : '') + extra);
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
