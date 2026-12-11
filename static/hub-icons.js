/* HubIcons: classes, tiers and league icons as inline SVG (no images, no network), plus the data behind them.
 * Tiers are bands of 5 levels (Lv 1-5, 6-10, ... 36+). Each class names every tier differently; the badge shows the class glyph
 * inside a ring whose colour and dots grow with the tier. Leagues are six gem/medal icons. */
(function (w) {
  'use strict';
  if (w.HubIcons) return;
  var CLASSES = {
    none:    { n: 'Novice',  c: '#2f6b4f', d: '#1f4a36', tint: '#f3efe3', blurb: 'Choose a class at level 2.', tiers: ['Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice'] },
    warrior: { n: 'Warrior', c: '#b23a30', d: '#7d2219', tint: '#fbefec', blurb: 'Steady and relentless. Wins by showing up every day.', tiers: ['Recruit', 'Fighter', 'Knight', 'Champion', 'Warlord', 'Paladin', 'Titan', 'Immortal'] },
    archer:  { n: 'Archer',  c: '#2c7d52', d: '#1b5236', tint: '#edf6f0', blurb: 'Precise and patient. Aims for accuracy over volume.', tiers: ['Scout', 'Hunter', 'Ranger', 'Sharpshooter', 'Windrunner', 'Warden', 'Deadeye', 'Phantom'] },
    wizard:  { n: 'Wizard',  c: '#5b47b8', d: '#3b2c85', tint: '#f1eefb', blurb: 'Curious and clever. Collects knowledge across every subject.', tiers: ['Apprentice', 'Mage', 'Sorcerer', 'Enchanter', 'Archmage', 'Warlock', 'Sage', 'Arcane Lord'] }
  };
  var TIER_C = ['#9a9486', '#b0763f', '#8a96a6', '#d0a232', '#2f9fb0', '#4a78d6', '#9a5cc8', '#e8742c'];
  var TIER_SPAN = 5, TIERS = 8;
  var LEAGUES = [{ n: 'Bronze', c: '#b0763f', d: '#7a4b22' }, { n: 'Silver', c: '#9aa5b3', d: '#66717f' }, { n: 'Gold', c: '#d4a62f', d: '#98700f' },
                 { n: 'Platinum', c: '#35a3b3', d: '#1d6f7c' }, { n: 'Diamond', c: '#4f7fe0', d: '#2a4fa6' }, { n: 'Obsidian', c: '#4a3a6e', d: '#1d1530' }];

  function key(c) { return CLASSES[c] ? c : 'none'; }
  function tierIndex(level) { return Math.min(TIERS - 1, Math.floor((Math.max(1, level) - 1) / TIER_SPAN)); }
  function tierInfo(cls, i) {
    var c = CLASSES[key(cls)], lo = i * TIER_SPAN + 1, hi = i === TIERS - 1 ? null : (i + 1) * TIER_SPAN;
    return { i: i, name: c.tiers[i], lo: lo, hi: hi, xp: 50 * lo * (lo - 1), ring: TIER_C[i], color: c.c, range: hi ? 'Lv ' + lo + '–' + hi : 'Lv ' + lo + '+' };
  }
  var F = '#fff';
  function sword(sc) { return '<g transform="translate(32 32) scale(' + sc + ') translate(-32 -32)"><path d="M32 8 36 13V38H28V13Z" fill="#fff"/><rect x="21" y="38" width="22" height="4.2" rx="1.6" fill="#fff"/><rect x="30.2" y="42" width="3.6" height="9" rx="1" fill="#fff"/><circle cx="32" cy="53" r="2.8" fill="#fff"/></g>'; }
  function wingsOf(i, c) { var h = i >= 6 ? 1 : 0; return '<path d="M8 28C-2 24 -1 40 9 46 6 40 8 34 12 31ZM56 28C66 24 65 40 55 46 58 40 56 34 52 31Z" fill="' + c + '"/>' + (h ? '<path d="M7 20C-3 14 -4 34 8 40 4 32 6 26 11 24ZM57 20C67 14 68 34 56 40 60 32 58 26 53 24Z" fill="' + c + '" opacity=".75"/>' : ''); }
  function burst(r1, r2, n) { var p = [], k, a, r; for (k = 0; k < n * 2; k++) { a = Math.PI * k / n - Math.PI / 2; r = k % 2 ? r2 : r1; p.push((32 + r * Math.cos(a)).toFixed(1) + ' ' + (32 + r * Math.sin(a)).toFixed(1)); } return 'M' + p.join('L') + 'Z'; }
  var GL = {
    none: ['<path d="M32 46V31" stroke="#fff" stroke-width="3.4" stroke-linecap="round" fill="none"/><path d="M32 34C32 24 24 22 19 24 19 32 25 37 32 34Z" fill="#fff"/><path d="M32 30C32 21 40 17 46 19 46 28 40 33 32 30Z" fill="#fff"/>'],
    warrior: [
      '<path d="M32 12 35.4 19V35H28.6V19Z" fill="#fff"/><rect x="24" y="35" width="16" height="3.4" rx="1.3" fill="#fff"/><rect x="30.3" y="38.4" width="3.4" height="8" rx="1" fill="#fff"/>',
      sword(.95),
      '<g transform="rotate(38 32 32)">' + sword(.9) + '</g><g transform="rotate(-38 32 32)">' + sword(.9) + '</g>',
      '<path d="M32 9 49 15V31C49 42 42 49 32 54 22 49 15 42 15 31V15Z" fill="#fff"/><path d="M32 17V45M22 28H42" stroke="K" stroke-width="4.6" stroke-linecap="round"/>',
      '<path d="M32 6C36 8 38 12 37 16H27C26 12 28 8 32 6Z" fill="#fff"/><path d="M17 46V31C17 22 23 17 32 17S47 22 47 31V46H40V40H24V46Z" fill="#fff"/><path d="M23 31H41" stroke="K" stroke-width="4" stroke-linecap="round"/>',
      '<rect x="30.4" y="9" width="3.4" height="46" rx="1.4" fill="#fff"/><path d="M34 13C47 11 52 22 47 33 43 29 39 28 34 29Z" fill="#fff"/><path d="M30 17C24 16 21 20 22 25 25 23 27 23 30 24Z" fill="#fff"/>',
      wingsOf(0, '#fff').replace(/M8 28C-2 24 -1 40 9 46 6 40 8 34 12 31Z/, 'M14 24C4 22 5 38 15 44 12 38 14 32 18 29Z').replace(/M56 28C66 24 65 40 55 46 58 40 56 34 52 31Z/, 'M50 24C60 22 59 38 49 44 52 38 50 32 46 29Z') + sword(.82),
      '<path d="M20 15 23 9 28 13 32 6 36 13 41 9 44 15Z" fill="#fff"/><g transform="translate(32 40) scale(.62) translate(-32 -32)"><path d="M32 8 36 13V38H28V13Z" fill="#fff"/><rect x="21" y="38" width="22" height="4.2" rx="1.6" fill="#fff"/><rect x="30.2" y="42" width="3.6" height="9" fill="#fff"/></g><path d="M15 50C9 44 13 36 18 32 18 38 22 40 22 46 22 49 18 52 15 50ZM49 50C55 44 51 36 46 32 46 38 42 40 42 46 42 49 46 52 49 50Z" fill="#fff"/>'],
    archer: [
      '<path d="M19 45 40 24" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/><path d="M46 18 33 21 43 31Z" fill="#fff"/><path d="M19 45 15 41M22 48 18 44" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>',
      '<path d="M24 11C42 20 42 44 24 53" stroke="#fff" stroke-width="3.6" fill="none" stroke-linecap="round"/><path d="M24 11V53" stroke="#fff" stroke-width="1.8"/>',
      '<path d="M23 14C39 21 39 43 23 50" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M23 14V50M16 32H46" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/><path d="M49 32 41 27V37Z" fill="#fff"/>',
      '<circle cx="32" cy="32" r="19" fill="none" stroke="#fff" stroke-width="3"/><circle cx="32" cy="32" r="11" fill="none" stroke="#fff" stroke-width="3"/><circle cx="32" cy="32" r="3.6" fill="#fff"/><path d="M32 32 51 13" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/><path d="M52 12 45 14 50 19Z" fill="#fff"/>',
      '<path d="M32 9C20 9 14 19 14 31V50H24V43C28 45 36 45 40 43V50H50V31C50 19 44 9 32 9Z" fill="#fff"/><path d="M23 29C26 25 38 25 41 29V37C38 41 26 41 23 37Z" fill="K"/>',
      '<path d="M44 8C30 12 20 24 17 44L14 56 20 50C36 48 47 35 48 18Z" fill="#fff"/><path d="M20 52C28 38 34 28 44 16" stroke="K" stroke-width="2.4" fill="none" stroke-linecap="round"/>',
      '<path d="M6 32C14 20 24 15 32 15S50 20 58 32C50 44 40 49 32 49S14 44 6 32Z" fill="#fff"/><circle cx="32" cy="32" r="9.5" fill="K"/><circle cx="32" cy="32" r="3.6" fill="#fff"/><path d="M32 4V12M32 52V60M4 32H12M52 32H60" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>',
      '<path d="M32 9C20 9 14 19 14 31V52L22 46 27 52 32 46 37 52 42 46 50 52V31C50 19 44 9 32 9Z" fill="#fff"/><path d="M22 29 28 33 22 36ZM42 29 36 33 42 36Z" fill="K"/><path d="M32 0 33.6 3.6 37 4.4 33.6 5.4 32 9 30.4 5.4 27 4.4 30.4 3.6Z" fill="#fff"/>'],
    wizard: [
      '<path d="M20 48 38 22" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/><path d="M42 12 44 18 50 20 44 22 42 28 40 22 34 20 40 18Z" fill="#fff"/><circle cx="23" cy="20" r="2" fill="#fff"/><circle cx="48" cy="38" r="1.8" fill="#fff"/>',
      '<path d="M22 52 37 24" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><circle cx="40" cy="19" r="7" fill="#fff"/><path d="M22 14 23.6 18 27.6 19.6 23.6 21.2 22 25.2 20.4 21.2 16.4 19.6 20.4 18Z" fill="#fff"/><path d="M45 38 46.2 41 49.2 42.2 46.2 43.4 45 46.4 43.8 43.4 40.8 42.2 43.8 41Z" fill="#fff"/>',
      '<path d="M10 17C20 14 28 15 32 20 36 15 44 14 54 17V47C44 44 36 45 32 50 28 45 20 44 10 47Z" fill="#fff"/><path d="M32 20V50" stroke="K" stroke-width="2.4"/><path d="M38 27H48M38 33H48M16 27H26M16 33H26" stroke="K" stroke-width="2" stroke-linecap="round"/>',
      '<path d="M32 4C36 18 40 30 46 42H18C24 30 28 18 32 4Z" fill="#fff"/><path d="M8 46C8 41 56 41 56 46 56 52 8 52 8 46Z" fill="#fff"/><path d="M23 37H41" stroke="K" stroke-width="3"/><path d="M32 22 33.2 25 36 26 33.2 27 32 30 30.8 27 28 26 30.8 25Z" fill="K"/>',
      '<circle cx="32" cy="29" r="19" fill="#fff"/><path d="M16 52H48L44 46H20Z" fill="#fff"/><path d="M22 24C24 17 30 14 36 15" stroke="K" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M38 32 39.4 36 43.4 37.4 39.4 38.8 38 42.8 36.6 38.8 32.6 37.4 36.6 36Z" fill="K"/>',
      '<path d="M32 6C34 18 48 22 48 38 48 48 41 56 32 56S16 48 16 38C16 30 20 26 24 20 25 27 29 28 31 25 33 20 31 12 32 6Z" fill="#fff"/><path d="M32 56C27 56 24 52 24 47 24 41 29 39 32 33 35 39 40 41 40 47 40 52 37 56 32 56Z" fill="K"/>',
      '<path d="M42 9A23 23 0 1 0 55 42 18 18 0 1 1 42 9Z" fill="#fff"/><path d="M47 14 48.6 18.4 53 20 48.6 21.6 47 26 45.4 21.6 41 20 45.4 18.4Z" fill="#fff"/>',
      '<path d="' + burst(27, 11, 8) + '" fill="#fff"/><circle cx="32" cy="32" r="8" fill="K"/><circle cx="32" cy="32" r="3.4" fill="#fff"/>']
  };
  function frame(i, c, d, t) {
    var sw = 'stroke="' + t + '" stroke-width="4" stroke-linejoin="round"', o = '';
    if (i === 0) o = '<circle cx="32" cy="32" r="25" fill="' + c + '" ' + sw + '/>';
    else if (i === 1) o = '<circle cx="32" cy="32" r="27" fill="none" stroke="' + t + '" stroke-width="1.6"/><circle cx="32" cy="32" r="23" fill="' + c + '" ' + sw + '/>';
    else if (i === 2) o = '<path d="M32 4 56 18V46L32 60 8 46V18Z" fill="' + c + '" ' + sw + '/>';
    else if (i === 3) o = '<path d="M32 3 56 11V32C56 46 46 55 32 61 18 55 8 46 8 32V11Z" fill="' + c + '" ' + sw + '/>';
    else if (i === 4) o = wingsOf(4, t) + '<path d="M32 3 56 11V32C56 46 46 55 32 61 18 55 8 46 8 32V11Z" fill="' + c + '" ' + sw + '/>';
    else if (i === 5) o = '<path d="' + burst(29, 25, 12) + '" fill="' + c + '" ' + sw + '/><path d="M22 7 25 1 29 5 32 -1 35 5 39 1 42 7Z" fill="' + t + '"/>';
    else if (i === 6) o = wingsOf(6, t) + '<path d="' + burst(29, 25, 12) + '" fill="' + c + '" ' + sw + '/><path d="M22 7 25 1 29 5 32 -1 35 5 39 1 42 7Z" fill="' + t + '"/>';
    else o = '<circle cx="32" cy="32" r="31" fill="none" stroke="' + t + '" stroke-width="1.4" stroke-dasharray="3 3"/>' + wingsOf(7, t) + '<path d="' + burst(29, 24, 14) + '" fill="' + c + '" stroke="' + t + '" stroke-width="4" stroke-linejoin="round"/><path d="M20 8 24 0 28 5 32 -3 36 5 40 0 44 8Z" fill="' + t + '"/><circle cx="32" cy="58" r="2.6" fill="#fff"/><circle cx="19" cy="52" r="2" fill="#fff" opacity=".8"/><circle cx="45" cy="52" r="2" fill="#fff" opacity=".8"/>';
    return o + (i > 0 && i < 5 ? '<circle cx="32" cy="32" r="' + (i === 1 ? 19 : 0) + '" fill="none" stroke="#fff" stroke-opacity=".28"/>' : '');
  }
  function svg(size, body, label, vb) { return '<svg class="hi" width="' + size + '" height="' + size + '" viewBox="' + (vb || '0 0 64 64') + '" role="img" aria-label="' + (label || '') + '" xmlns="http://www.w3.org/2000/svg">' + body + '</svg>'; }

  /* class + tier badge; tier index 0..7: the frame grows (ring, hexagon, shield, wings, burst, crown, aura) and the emblem changes every tier */
  function tier(cls, i, size) {
    var k = key(cls), C = CLASSES[k], t = TIER_C[i], g = (GL[k][k === 'none' ? 0 : i] || '').replace(/"K"/g, '"' + C.d + '"').replace(/stroke="K"/g, 'stroke="' + C.d + '"').replace(/fill="K"/g, 'fill="' + C.d + '"');
    return svg(size || 48, '<g>' + frame(i, C.c, C.d, t) + '<g transform="translate(32 33) scale(.72) translate(-32 -32)">' + g + '</g></g>', C.tiers[i] + ' tier', '-6 -6 76 76');
  }
  function cls(c, size) { return tier(c, 0, size); }

  /* titles (accomplishments): a coloured disc with a glyph */
  var TG = {
    first_steps: ['#4f9a5a', '<path d="M32 48V32" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M32 36C32 25 23 22 17 25 17 34 24 39 32 36Z" fill="#fff"/><path d="M32 31C32 21 41 17 48 20 48 29 41 34 32 31Z" fill="#fff"/>'],
    streak_3: ['#e0852b', '<path d="M32 12C34 22 44 26 44 38 44 46 38 52 32 52S20 46 20 38C20 32 24 29 26 24 27 30 30 30 31 27 32 22 31 17 32 12Z" fill="#fff"/>'],
    streak_7: ['#d0572b', '<path d="M32 10C35 21 47 26 47 39 47 48 40 54 32 54S17 48 17 39C17 32 21 28 24 22 25 29 29 29 30 26 31 20 30 15 32 10Z" fill="#fff"/><path d="M32 54C27 54 24 50 24 46 24 41 29 39 32 34 35 39 40 41 40 46 40 50 37 54 32 54Z" fill="#d0572b"/>'],
    streak_30: ['#3b6ea8', '<path d="M32 10 49 16V31C49 42 42 49 32 54 22 49 15 42 15 31V16Z" fill="#fff"/><path d="M24 32 30 38 41 25" stroke="#3b6ea8" stroke-width="4.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'],
    flawless: ['#2f95a8', '<path d="M20 12H44L54 26 32 54 10 26Z" fill="#fff"/><path d="M10 26H54M20 12 26 26 32 54 38 26 44 12" stroke="#2f95a8" stroke-width="2" fill="none"/>'],
    q_100: ['#7a5cc2', '<text x="32" y="40" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="24" fill="#fff">100</text>'],
    q_1000: ['#5a3e9c', '<text x="32" y="40" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="25" fill="#fff">1K</text>'],
    lv_10: ['#8a8f99', '<path d="M18 30 32 18 46 30M18 44 32 32 46 44" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'],
    lv_20: ['#c4952a', '<path d="M18 24 32 12 46 24M18 36 32 24 46 36M18 48 32 36 46 48" stroke="#fff" stroke-width="4.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'],
    lv_30: ['#d4a62f', '<path d="M14 46 17 22 26 32 32 16 38 32 47 22 50 46Z" fill="#fff"/><rect x="14" y="48" width="36" height="5" rx="2" fill="#fff"/>'],
    polymath: ['#2c8f86', '<circle cx="32" cy="32" r="19" fill="none" stroke="#fff" stroke-width="3.4"/><path d="M32 17 38 32 32 47 26 32Z" fill="#fff"/><circle cx="32" cy="32" r="3" fill="#2c8f86"/>'],
    social: ['#d1618a', '<circle cx="24" cy="25" r="7" fill="#fff"/><circle cx="41" cy="27" r="6" fill="#fff"/><path d="M10 50C10 40 17 36 24 36S38 40 38 50ZM36 50C36 43 40 39 44 39 51 39 54 44 54 50Z" fill="#fff"/>'],
    gold: ['#d4a62f', '<path d="M32 8 37.5 24H54L40.5 34 46 50 32 40 18 50 23.5 34 10 24H26.5Z" fill="#fff"/>'],
    obsidian: ['#2b2145', '<path d="M32 8 47 22 44 46 32 56 20 46 17 22Z" fill="#9b7fe0"/><path d="M32 8V56M17 22 44 46M47 22 20 46" stroke="#2b2145" stroke-opacity=".5" stroke-width="1.6"/>'],
    chosen: ['#5b47b8', '<path d="M20 50 40 26" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M44 10 46.2 16 52 18 46.2 20 44 26 41.8 20 36 18 41.8 16Z" fill="#fff"/>']
  };
  function title(k, size) { var g = TG[k] || TG.gold; return svg(size || 40, '<circle cx="32" cy="32" r="29" fill="' + g[0] + '" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>' + g[1], k); }

  /* leagues 0..5 */
  function league(i, size) {
    var L = LEAGUES[Math.max(0, Math.min(5, i))], c = L.c, d = L.d, body;
    if (i <= 2) {
      var chev = '', n = i + 1, y0 = 27 - (n - 1) * 3.5 - 2;
      for (var k = 0; k < n; k++) { var y = y0 + k * 7; chev += '<path d="M24 ' + (y + 4) + 'L32 ' + y + ' 40 ' + (y + 4) + '" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'; }
      body = '<path d="M20 38 14 60 24 55 32 62 40 55 50 60 44 38Z" fill="' + d + '"/><circle cx="32" cy="27" r="22" fill="' + c + '" stroke="' + d + '" stroke-width="3"/><circle cx="32" cy="27" r="17" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"/>' + chev;
    } else if (i === 3) {
      body = '<path d="M32 4 56 18V46L32 60 8 46V18Z" fill="' + c + '" stroke="' + d + '" stroke-width="3" stroke-linejoin="round"/><path d="M32 4V60M8 18 56 46M56 18 8 46" stroke="#fff" stroke-opacity=".38" stroke-width="1.6"/><path d="M32 16 46 24V40L32 48 18 40V24Z" fill="#fff" fill-opacity=".3"/>';
    } else if (i === 4) {
      body = '<path d="M17 8H47L60 24 32 60 4 24Z" fill="' + c + '" stroke="' + d + '" stroke-width="3" stroke-linejoin="round"/><path d="M4 24H60M17 8 24 24 32 60 40 24 47 8M24 24 32 8 40 24" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" fill="none" stroke-linejoin="round"/><path d="M12 22 22 10" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-opacity=".8"/>';
    } else {
      body = '<path d="M32 2 49 18 46 46 32 62 18 46 15 18Z" fill="' + c + '" stroke="#9b7fe0" stroke-width="3" stroke-linejoin="round"/><path d="M32 2V62M15 18 46 46M49 18 18 46M15 18H49" stroke="#9b7fe0" stroke-opacity=".6" stroke-width="1.5"/><path d="M32 14 40 24 32 50 24 24Z" fill="#9b7fe0" fill-opacity=".45"/><path d="M22 14 26 8" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-opacity=".7"/>';
    }
    return svg(size || 48, body, L.n + ' league');
  }

  w.HubIcons = { CLASSES: CLASSES, TIER_C: TIER_C, TIER_SPAN: TIER_SPAN, TIERS: TIERS, LEAGUES: LEAGUES, tierIndex: tierIndex, tierInfo: tierInfo, tier: tier, title: title, cls: cls, league: league, key: key };
})(window);
