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
  var GLYPH = {
    none:    '<path d="M32 46V31" stroke="#fff" stroke-width="3.4" stroke-linecap="round" fill="none"/><path d="M32 34C32 24 24 22 19 24 19 32 25 37 32 34Z" fill="#fff"/><path d="M32 30C32 21 40 17 46 19 46 28 40 33 32 30Z" fill="#fff"/>',
    warrior: '<path d="M32 12 36 16.5V37H28V16.5Z" fill="#fff"/><rect x="22" y="37" width="20" height="4" rx="1.5" fill="#fff"/><rect x="30.2" y="41" width="3.6" height="8" rx="1" fill="#fff"/><circle cx="32" cy="51" r="2.6" fill="#fff"/>',
    archer:  '<path d="M23 14C39 21 39 43 23 50" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round"/><path d="M23 14V50M17 32H45" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/><path d="M47 32 40 27.5V36.5Z" fill="#fff"/>',
    wizard:  '<path d="M22 50 37 24" stroke="#fff" stroke-width="3.6" stroke-linecap="round" fill="none"/><circle cx="40" cy="19" r="6.5" fill="#fff"/><path d="M22 17 23.6 21 27.6 22.6 23.6 24.2 22 28.2 20.4 24.2 16.4 22.6 20.4 21Z" fill="#fff"/><path d="M45 36 46.2 39 49.2 40.2 46.2 41.4 45 44.4 43.8 41.4 40.8 40.2 43.8 39Z" fill="#fff"/>'
  };
  function svg(size, body, label) { return '<svg class="hi" width="' + size + '" height="' + size + '" viewBox="0 0 64 64" role="img" aria-label="' + (label || '') + '" xmlns="http://www.w3.org/2000/svg">' + body + '</svg>'; }

  /* class + tier badge; tier index 0..7 */
  function tier(cls, i, size) {
    var c = CLASSES[key(cls)], dots = '', k;
    for (k = 0; k < i; k++) dots += '<circle cx="' + (32 + (k - (i - 1) / 2) * 5.2).toFixed(1) + '" cy="58" r="1.9" fill="' + TIER_C[i] + '"/>';
    var wings = i >= 3 ? '<path d="M6 26C0 30 1 40 8 44 6 38 7 32 10 28ZM58 26C64 30 63 40 56 44 58 38 57 32 54 28Z" fill="' + TIER_C[i] + '"/>' : '';
    var crown = i >= 5 ? '<path d="M22 8 25 3 29 7 32 1 35 7 39 3 42 8Z" fill="' + TIER_C[i] + '"/>' : '';
    return svg(size || 48, wings + crown + '<circle cx="32" cy="32" r="25" fill="' + c.c + '" stroke="' + TIER_C[i] + '" stroke-width="4.5"/><circle cx="32" cy="32" r="21" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1.2"/>' + GLYPH[key(cls)] + dots, c.tiers[i] + ' tier');
  }
  function cls(c, size) { return tier(c, 0, size).replace('stroke="' + TIER_C[0] + '"', 'stroke="' + CLASSES[key(c)].d + '"'); }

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

  w.HubIcons = { CLASSES: CLASSES, TIER_C: TIER_C, TIER_SPAN: TIER_SPAN, TIERS: TIERS, LEAGUES: LEAGUES, tierIndex: tierIndex, tierInfo: tierInfo, tier: tier, cls: cls, league: league, key: key };
})(window);
