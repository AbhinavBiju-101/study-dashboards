/* HubIcons: classes, tiers and league icons as inline SVG (no images, no network), plus the data behind them.
 * Tiers are bands of 5 levels (Lv 1-5, 6-10, ... 36+). Each class names every tier differently; the badge shows the class glyph
 * inside a ring whose colour and dots grow with the tier. Leagues are six gem/medal icons. */
(function (w) {
  'use strict';
  if (w.HubIcons) return;
  var CLASSES = {
    none:    { n: 'Novice',  c: '#2f6b4f', d: '#1f4a36', tint: '#f3efe3', blurb: 'Choose a class at level 3.', tiers: ['Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice', 'Novice'] },
    warrior: { n: 'Warrior', c: '#b23a30', d: '#7d2219', tint: '#fbefec', blurb: 'Steady and relentless. Wins by showing up every day.', tiers: ['Recruit', 'Fighter', 'Knight', 'Champion', 'Warlord', 'Paladin', 'Titan', 'Immortal', 'Ascendant', 'Demigod'] },
    archer:  { n: 'Archer',  c: '#2c7d52', d: '#1b5236', tint: '#edf6f0', blurb: 'Precise and patient. Aims for accuracy over volume.', tiers: ['Scout', 'Hunter', 'Ranger', 'Sharpshooter', 'Windrunner', 'Warden', 'Deadeye', 'Phantom', 'Starpiercer', 'Celestial Hunter'] },
    engineer: { n: 'Engineer', c: '#2a6f97', d: '#184a68', tint: '#ecf4f9', blurb: 'Builds systems. Constructs, energy and technology.', tiers: ['Tinkerer', 'Mechanic', 'Technician', 'Machinist', 'Artificer', 'Architect', 'Mastermind', 'Singularity', 'Prime Architect', 'Omega Engine'] },
    striker: { n: 'Striker', c: '#c4571a', d: '#8a3a0c', tint: '#fbf0e8', blurb: 'Martial artist. Fists, feet and discipline.', tiers: ['Sparrer', 'Puncher', 'Brawler', 'Kickboxer', 'Black Belt', 'Sensei', 'Grandmaster', 'Fist of Legend', 'Living Legend', 'Mythic Fist'] },
    wizard:  { n: 'Wizard',  c: '#5b47b8', d: '#3b2c85', tint: '#f1eefb', blurb: 'Curious and clever. Collects knowledge across every subject.', tiers: ['Apprentice', 'Mage', 'Sorcerer', 'Enchanter', 'Archmage', 'Warlock', 'Sage', 'Arcane Lord', 'Archon', 'Eternal Sage'] }
  };
  var CLASS_LIST = ['warrior', 'archer', 'wizard', 'engineer', 'striker'];
  var TIER_C = ['#9a9486', '#b0763f', '#8a96a6', '#d0a232', '#2f9fb0', '#4a78d6', '#9a5cc8', '#e8742c', '#d94f8a', '#2bc4d6'];
  var TIER_SPAN = 5, TIERS = 10;
  var LEAGUES = [{ n: 'Bronze', c: '#b0763f', d: '#7a4b22' }, { n: 'Silver', c: '#9aa5b3', d: '#66717f' }, { n: 'Gold', c: '#d4a62f', d: '#98700f' },
                 { n: 'Platinum', c: '#35a3b3', d: '#1d6f7c' }, { n: 'Diamond', c: '#4f7fe0', d: '#2a4fa6' }, { n: 'Obsidian', c: '#4a3a6e', d: '#1d1530' }, { n: 'Mythic', c: '#9b5cf0', d: '#2a1250' }];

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
  function fist(f, l) { return '<rect x="17" y="21" width="30" height="26" rx="8" fill="' + f + '"/><path d="M26 21V31M32 21V31M38 21V31" stroke="' + l + '" stroke-width="2.2" stroke-linecap="round"/><path d="M17 36C10 36 10 28 17 27" stroke="' + f + '" stroke-width="5" fill="none" stroke-linecap="round"/><rect x="21" y="47" width="22" height="8" rx="2.4" fill="' + f + '"/>'; }
  var FIST = fist('#fff', 'K');
  function gear(R, n, hole, fill) { var o = '<circle cx="32" cy="32" r="' + (R - 4) + '" fill="' + fill + '"/>', k; for (k = 0; k < n; k++) o += '<rect x="28.6" y="' + (32 - R - 1) + '" width="6.8" height="9" rx="1.4" fill="' + fill + '" transform="rotate(' + (k * 360 / n) + ' 32 32)"/>'; return o + (hole ? '<circle cx="32" cy="32" r="' + hole + '" fill="K"/>' : ''); }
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
    engineer: [
      '<path d="M44 12C37 12 33 18 35 24L16 43C13 46 13 50 16 52 19 55 23 54 26 51L45 32C51 33 56 28 54 21L48 27 42 25 40 19 46 13Z" fill="#fff"/>',
      gear(24, 8, 7, '#fff'),
      '<rect x="19" y="19" width="26" height="26" rx="4" fill="#fff"/><rect x="25" y="25" width="14" height="14" rx="2" fill="K"/><path d="M25 12V19M32 12V19M39 12V19M25 45V52M32 45V52M39 45V52M12 25H19M12 32H19M12 39H19M45 25H52M45 32H52M45 39H52" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>',
      '<path d="M37 6 17 35H29L25 58 47 27H34Z" fill="#fff"/>',
      '<rect x="15" y="20" width="34" height="28" rx="7" fill="#fff"/><circle cx="25" cy="33" r="4.4" fill="K"/><circle cx="39" cy="33" r="4.4" fill="K"/><path d="M26 42H38" stroke="K" stroke-width="2.6" stroke-linecap="round"/><path d="M32 20V12" stroke="#fff" stroke-width="3" stroke-linecap="round"/><circle cx="32" cy="10" r="3.4" fill="#fff"/><rect x="10" y="29" width="5" height="9" rx="2" fill="#fff"/><rect x="49" y="29" width="5" height="9" rx="2" fill="#fff"/>',
      '<ellipse cx="32" cy="32" rx="23" ry="9" fill="none" stroke="#fff" stroke-width="2.6"/><ellipse cx="32" cy="32" rx="23" ry="9" transform="rotate(60 32 32)" fill="none" stroke="#fff" stroke-width="2.6"/><ellipse cx="32" cy="32" rx="23" ry="9" transform="rotate(120 32 32)" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="32" cy="32" r="5.2" fill="#fff"/>',
      '<rect x="24" y="24" width="16" height="16" rx="4" fill="#fff"/><path d="M24 28 14 18M40 28 50 18M24 36 14 46M40 36 50 46" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/><circle cx="12" cy="16" r="6" fill="none" stroke="#fff" stroke-width="3"/><circle cx="52" cy="16" r="6" fill="none" stroke="#fff" stroke-width="3"/><circle cx="12" cy="48" r="6" fill="none" stroke="#fff" stroke-width="3"/><circle cx="52" cy="48" r="6" fill="none" stroke="#fff" stroke-width="3"/><circle cx="32" cy="32" r="3" fill="K"/>',
      gear(26, 10, 0, '#fff') + '<path d="M35 15 23 35H31L28 50 41 29H33Z" fill="K"/>'],
    striker: [
      FIST,
      '<path d="M20 15C34 8 49 14 49 28V36C49 42 45 44 41 44H27C23 44 20 41 20 36Z" fill="#fff"/><rect x="24" y="45" width="19" height="11" rx="2.4" fill="#fff"/><path d="M20 29C13 29 13 40 22 40" stroke="K" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M26 49H41" stroke="K" stroke-width="2"/>',
      '<path d="M12 50 34 30 41 37 19 57Z" fill="#fff"/><path d="M34 30 49 20 54 28 41 37Z" fill="#fff"/><path d="M8 34H22M10 41H20M6 27H18" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".8"/>',
      '<path d="M32 4 36 18 50 12 42 25 58 28 43 34 52 48 36 42 32 58 28 42 12 48 21 34 6 28 22 25 14 12 28 18Z" fill="#fff" opacity=".95"/><g transform="translate(32 32) scale(.46) translate(-32 -32)">' + fist('K', '#fff') + '</g>',
      '<path d="M10 24 54 40V47L10 31Z" fill="#fff"/><path d="M10 40 54 24V31L10 47Z" fill="#fff" opacity=".85"/><rect x="25" y="26" width="14" height="14" rx="3" fill="K" transform="rotate(8 32 33)"/><path d="M54 40 58 52 52 50ZM54 24 58 12 52 14Z" fill="#fff"/>',
      '<g transform="translate(30 32) scale(.7) translate(-32 -32)">' + FIST + '</g><path d="M46 14C54 20 54 38 46 44M52 8C64 18 64 40 52 50" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>',
      '<g transform="translate(32 40) scale(.66) translate(-32 -32)">' + FIST + '</g><path d="M32 4C34 12 42 14 42 21 42 26 38 29 32 29S22 26 22 21C22 17 25 15 26 11 27 15 29 15 30 13 31 10 31 7 32 4Z" fill="#fff"/>',
      '<circle cx="32" cy="32" r="22" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/><g transform="translate(32 33) scale(.6) translate(-32 -32)">' + FIST + '</g><path d="M32 2V10M32 54V62M2 32H10M54 32H62M11 11 17 17M53 11 47 17M11 53 17 47M53 53 47 47" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/>'],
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
    else o = (i >= 8 ? '<circle cx="32" cy="32" r="34" fill="none" stroke="' + t + '" stroke-width="1.2" stroke-dasharray="2 4"/>' + (i >= 9 ? '<circle cx="32" cy="32" r="37" fill="none" stroke="' + t + '" stroke-width="1" stroke-dasharray="6 3"/>' : '') : '') + '<circle cx="32" cy="32" r="31" fill="none" stroke="' + t + '" stroke-width="1.4" stroke-dasharray="3 3"/>' + wingsOf(7, t) + '<path d="' + burst(29, 24, 14) + '" fill="' + c + '" stroke="' + t + '" stroke-width="4" stroke-linejoin="round"/><path d="M20 8 24 0 28 5 32 -3 36 5 40 0 44 8Z" fill="' + t + '"/><circle cx="32" cy="58" r="2.6" fill="#fff"/><circle cx="19" cy="52" r="2" fill="#fff" opacity=".8"/><circle cx="45" cy="52" r="2" fill="#fff" opacity=".8"/>';
    return o + (i > 0 && i < 5 ? '<circle cx="32" cy="32" r="' + (i === 1 ? 19 : 0) + '" fill="none" stroke="#fff" stroke-opacity=".28"/>' : '');
  }
  function svg(size, body, label, vb) { return '<svg class="hi" width="' + size + '" height="' + size + '" viewBox="' + (vb || '0 0 64 64') + '" role="img" aria-label="' + (label || '') + '" xmlns="http://www.w3.org/2000/svg">' + body + '</svg>'; }

  /* class + tier badge; tier index 0..7: the frame grows (ring, hexagon, shield, wings, burst, crown, aura) and the emblem changes every tier */
  function tier(cls, i, size) {
    var k = key(cls), C = CLASSES[k], t = TIER_C[i], g = (GL[k][k === 'none' ? 0 : Math.min(i, 7)] || '').replace(/"K"/g, '"' + C.d + '"').replace(/stroke="K"/g, 'stroke="' + C.d + '"').replace(/fill="K"/g, 'fill="' + C.d + '"');
    return svg(size || 48, '<g>' + frame(i, C.c, C.d, t) + '<g transform="translate(32 33) scale(.72) translate(-32 -32)">' + g + '</g></g>', C.tiers[i] + ' tier', '-6 -6 76 76');
  }
  function cls(c, size) { return tier(c, 0, size); }

  /* titles (accomplishments): a coloured disc with a glyph */
  var TG = {
    streak_100: ['#b8321f', '<path d="M32 9C35 18 44 22 44 31 44 37 40 41 36 43 38 39 36 36 34 34 33 37 30 37 29 33 25 36 22 40 22 44 20 41 20 37 22 31 25 24 31 20 32 9Z" fill="#fff"/><text x="32" y="55" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="16" fill="#fff">100</text>'],
    perfectionist: ['#b03a6a', '<circle cx="32" cy="32" r="20" fill="none" stroke="#fff" stroke-width="4"/><circle cx="32" cy="32" r="11" fill="none" stroke="#fff" stroke-width="4"/><circle cx="32" cy="32" r="3.5" fill="#fff"/>'],
    q_5000: ['#3d2a78', '<text x="32" y="40" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="800" font-size="24" fill="#fff">5K</text>'],
    omnivore: ['#2d7d8f', '<circle cx="32" cy="32" r="19" fill="none" stroke="#fff" stroke-width="3.5"/><ellipse cx="32" cy="32" rx="8" ry="19" fill="none" stroke="#fff" stroke-width="3"/><path d="M13 32H51M16 22H48M16 42H48" stroke="#fff" stroke-width="3"/>'],
    inner_circle: ['#c0627a', '<circle cx="32" cy="22" r="7" fill="#fff"/><circle cx="20" cy="41" r="7" fill="#fff"/><circle cx="44" cy="41" r="7" fill="#fff"/><path d="M32 22 20 41H44Z" fill="none" stroke="#fff" stroke-width="2.5"/>'],
    night_owl: ['#3a3f8f', '<path d="M40 13A20 20 0 1 0 51 40 16 16 0 0 1 40 13Z" fill="#fff"/><path d="M47 14 48.4 18 52 19.4 48.4 20.8 47 25 45.6 20.8 42 19.4 45.6 18Z" fill="#fff"/>'],
    early_bird: ['#e0a22b', '<circle cx="32" cy="38" r="11" fill="#fff"/><path d="M32 10V19M12 38H21M43 38H52M18 24 24 30M46 24 40 30" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M12 50H52" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'],
    marathon: ['#c05050', '<circle cx="32" cy="35" r="17" fill="none" stroke="#fff" stroke-width="4"/><path d="M32 35V24M32 35 40 40M27 12H37" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'],
    comeback: ['#3a8f7a', '<path d="M46 24A18 18 0 1 0 50 36" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M52 14V28H38Z" fill="#fff"/>'],
    hours_10: ['#6a7a3a', '<path d="M20 12H44M20 52H44" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M23 14H41L32 31Z" fill="#fff"/><path d="M23 50H41L32 33Z" fill="#fff"/>'],
    chest_1: ['#a8742a', '<rect x="14" y="29" width="36" height="21" rx="3" fill="#fff"/><path d="M14 31C14 17 50 17 50 31Z" fill="#fff"/><rect x="28.5" y="30" width="7" height="9" rx="1.5" fill="#a8742a"/><path d="M14 31H50" stroke="#a8742a" stroke-width="2"/>'],
    chest_10: ['#8a5a1f', '<rect x="14" y="29" width="36" height="21" rx="3" fill="#fff"/><path d="M14 31C14 17 50 17 50 31Z" fill="#fff"/><rect x="28.5" y="30" width="7" height="9" rx="1.5" fill="#8a5a1f"/><path d="M14 31H50" stroke="#8a5a1f" stroke-width="2"/>'],
    chest_30: ['#6b4310', '<rect x="14" y="29" width="36" height="21" rx="3" fill="#fff"/><path d="M14 31C14 17 50 17 50 31Z" fill="#fff"/><rect x="28.5" y="30" width="7" height="9" rx="1.5" fill="#6b4310"/><path d="M14 31H50" stroke="#6b4310" stroke-width="2"/>'],
    hype: ['#d4573a', '<path d="M15 26H25L45 15V49L25 38H15Z" fill="#fff"/><path d="M20 38 24 51H30L28 40" fill="#fff"/><path d="M50 24Q54 32 50 40" stroke="#fff" stroke-width="3.5" fill="none" stroke-linecap="round"/>'],
    duel_1: ['#5a6b86', '<path d="M18 46 42 22M46 46 22 22" stroke="#fff" stroke-width="5" stroke-linecap="round"/><path d="M40 18H48V26M24 18H16V26" stroke="#fff" stroke-width="3.5" fill="none"/>'],
    duel_win_1: ['#b3261e', '<path d="M32 10C40 22 48 28 48 38A16 16 0 0 1 16 38C16 28 24 22 32 10Z" fill="#fff"/>'],
    duel_win_5: ['#6b7a90', '<path d="M32 8 38 38H26ZM22 40H42V45H22ZM29 45H35V54H29Z" fill="#fff"/>'],
    duel_win_10: ['#3f5aa8', '<path d="M18 48 40 24M46 48 24 24" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="32" cy="18" r="6" fill="#fff"/>'],
    duel_win_25: ['#a8742a', '<path d="M12 50V26L32 14 52 26V50M20 50V30M32 50V22M44 50V30M10 50H54" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>'],
    duel_win_50: ['#5c1f1f', '<path d="M14 20 22 30 32 14 42 30 50 20V40C50 50 42 54 32 54 22 54 14 50 14 40Z" fill="#fff"/><circle cx="26" cy="38" r="3" fill="#5c1f1f"/><circle cx="38" cy="38" r="3" fill="#5c1f1f"/>'],
    duel_regular: ['#4f7f6e', '<path d="M10 44 32 14 54 44Z" fill="#fff"/><path d="M32 14V6M32 6 42 9 32 12" stroke="#fff" stroke-width="3" fill="none"/>'],
    duel_streak_3: ['#d4572a', '<path d="M32 9C35 18 44 22 44 31 44 37 40 41 36 43 38 39 36 36 34 34 33 37 30 37 29 33 25 36 22 40 22 44 20 41 20 37 22 31 25 24 31 20 32 9Z" fill="#fff"/>'],
    duel_streak_5: ['#3a3f4f', '<circle cx="22" cy="32" r="9" fill="none" stroke="#fff" stroke-width="5"/><circle cx="42" cy="32" r="9" fill="none" stroke="#fff" stroke-width="5"/>'],
    duel_ko_10: ['#a33a2a', '<circle cx="30" cy="34" r="14" fill="#fff"/><rect x="40" y="24" width="12" height="20" rx="5" fill="#fff"/><path d="M14 22 22 28M16 14 24 22" stroke="#fff" stroke-width="3.5"/>'],
    duel_untouched: ['#2f6fb2', '<path d="M32 8 52 16V32C52 44 42 52 32 56 22 52 12 44 12 32V16Z" fill="#fff"/><path d="M24 32 30 38 41 26" stroke="#2f6fb2" stroke-width="4.5" fill="none" stroke-linecap="round"/>'],
    duel_phoenix: ['#d4572a', '<path d="M32 10 38 24 54 20 44 32 50 48 32 40 14 48 20 32 10 20 26 24Z" fill="#fff"/>'],
    duel_crit_10: ['#c8921a', '<path d="M32 6 38 24 58 22 42 34 50 54 32 42 14 54 22 34 6 22 26 24Z" fill="#fff"/>'],
    duel_medic: ['#2f9a5a', '<path d="M26 12H38V26H52V38H38V52H26V38H12V26H26Z" fill="#fff"/>'],
    rare_gauntlet: ['#56627a', '<path d="M20 52V32L16 22 22 18 26 26V14H32V26V12H38V26V16H44V30L48 26 52 30 44 44V52Z" fill="#fff"/>'],
    rare_ghost: ['#6b6fa8', '<path d="M16 52V30C16 18 24 10 32 10S48 18 48 30V52L42 46 36 52 32 46 28 52 22 46Z" fill="#fff"/><circle cx="26" cy="30" r="3.5" fill="#6b6fa8"/><circle cx="38" cy="30" r="3.5" fill="#6b6fa8"/>'],
    rare_warbanner: ['#a8242f', '<path d="M18 8V56M18 12H50L42 24 50 36H18" stroke="#fff" stroke-width="4" fill="#fff"/>'],
    rare_clover: ['#2f8f4a', '<circle cx="26" cy="25" r="9" fill="#fff"/><circle cx="38" cy="25" r="9" fill="#fff"/><circle cx="26" cy="37" r="9" fill="#fff"/><circle cx="38" cy="37" r="9" fill="#fff"/><path d="M32 40Q33 50 40 54" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>'],
    rare_lucky: ['#4a6fc0', '<path d="M20 50V30A12 12 0 0 1 44 30V50" stroke="#fff" stroke-width="8" fill="none"/><circle cx="20" cy="38" r="2" fill="#4a6fc0"/><circle cx="44" cy="38" r="2" fill="#4a6fc0"/><circle cx="20" cy="46" r="2" fill="#4a6fc0"/><circle cx="44" cy="46" r="2" fill="#4a6fc0"/>'],
    rare_stardust: ['#7a4fc0', '<path d="M30 10 35 26 51 31 35 36 30 52 25 36 9 31 25 26Z" fill="#fff"/><path d="M48 10 50 15 55 17 50 19 48 24 46 19 41 17 46 15Z" fill="#fff"/>'],
    rare_ticket: ['#d4a017', '<path d="M10 22H54V28A4 4 0 0 0 54 36V42H10V36A4 4 0 0 0 10 28Z" fill="#fff"/><path d="M32 25 34 30 39 30.5 35.5 34 36.5 39 32 36.5 27.5 39 28.5 34 25 30.5 30 30Z" fill="#d4a017"/>'],
    rare_jackpot: ['#a37a0a', '<text x="32" y="40" text-anchor="middle" font-family="Georgia,serif" font-weight="800" font-size="22" fill="#fff">777</text><path d="M12 18H52M12 46H52" stroke="#fff" stroke-width="2.5"/>'],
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
    obsidian_day: ['#2b2145', '<path d="M32 8 47 22 44 46 32 56 20 46 17 22Z" fill="#9b7fe0"/><path d="M32 8V56M17 22 44 46M47 22 20 46" stroke="#2b2145" stroke-opacity=".5" stroke-width="1.6"/>' + '<path d="M46 8 50 16 58 18 50 20 46 28 42 20 34 18 42 16Z" fill="#ffd35a"/>'],
    obsidian_week: ['#2b2145', '<path d="M32 8 47 22 44 46 32 56 20 46 17 22Z" fill="#9b7fe0"/><path d="M32 8V56M17 22 44 46M47 22 20 46" stroke="#2b2145" stroke-opacity=".5" stroke-width="1.6"/>' + '<circle cx="48" cy="16" r="5" fill="#e9dcff"/>'],
    obsidian_month: ['#2b2145', '<path d="M32 8 47 22 44 46 32 56 20 46 17 22Z" fill="#9b7fe0"/><path d="M32 8V56M17 22 44 46M47 22 20 46" stroke="#2b2145" stroke-opacity=".5" stroke-width="1.6"/>' + '<path d="M10 56H54" stroke="#2fd0e8" stroke-width="4" stroke-linecap="round"/>'],
    mythic: ['#2a1250', '<path d="M32 8 42 19 40 42 32 55 24 42 22 19Z" fill="#7d5cff" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/><path d="M32 8 42 19 32 25Z" fill="#ff5fb0"/><path d="M22 19 32 25 28 40 24 42Z" fill="#2fd0e8"/><path d="M42 19 32 25 36 40 40 42Z" fill="#b040e8"/><path d="M14 24Q9 30 12 38 17 34 21 33M50 24Q55 30 52 38 47 34 43 33" fill="#e9dcff" opacity=".85"/>'],
    mythic_day: ['#2a1250', '<path d="M36 8 20 34h10l-4 22 18-28H34Z" fill="#ffd35a" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/>'],
    mythic_week: ['#2a1250', '<path d="M40 12A20 20 0 1 0 44 44 16 16 0 0 1 40 12Z" fill="#e9dcff"/><circle cx="46" cy="18" r="3" fill="#ff5fb0"/>'],
    mythic_month: ['#2a1250', '<path d="M32 32C32 22 18 20 18 32S32 42 32 32 46 22 46 32 32 42 32 32Z" fill="none" stroke="#2fd0e8" stroke-width="5" stroke-linejoin="round"/>'],
    mythic_triple: ['#2a1250', '<path d="M12 46 14 22 24 32 32 14 40 32 50 22 52 46Z" fill="#ffd35a" stroke="#fff" stroke-width="1.4"/><circle cx="14" cy="21" r="3" fill="#ff5fb0"/><circle cx="32" cy="13" r="3" fill="#2fd0e8"/><circle cx="50" cy="21" r="3" fill="#b040e8"/>'],
    crystal_sovereign: ['#2a1250', '<path d="M32 6 46 22 32 58 18 22Z" fill="#9b5cf0" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/><path d="M18 22H46M32 6V58" stroke="#fff" stroke-opacity=".5"/><path d="M22 12 26 8 30 12 26 16Z" fill="#ffd35a"/>'],
    secret_engineer: ['#2a6f97', gear(24, 8, 8, '#fff').replace(/"K"/g, '"#2a6f97"')],
    secret_striker: ['#c4571a', '<g transform="translate(32 33) scale(.9) translate(-32 -32)">' + fist('#fff', '#c4571a') + '</g>'],
    chosen: ['#5b47b8', '<path d="M20 50 40 26" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M44 10 46.2 16 52 18 46.2 20 44 26 41.8 20 36 18 41.8 16Z" fill="#fff"/>']
  };
  function title(k, size) { var g = TG[k] || TG.gold; return svg(size || 40, '<circle cx="32" cy="32" r="29" fill="' + g[0] + '" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>' + g[1], k); }

  /* ---------- card background patterns (new ones unlock with each tier) ---------- */
  var PATTERNS = [['plain', 'Plain', 0], ['dots', 'Dots', 0], ['grid', 'Grid', 0], ['diagonal', 'Stripes', 0], ['waves', 'Waves', 0], ['honeycomb', 'Honeycomb', 1], ['chevrons', 'Chevrons', 2], ['scales', 'Scales', 3], ['stars', 'Stars', 4], ['circuit', 'Circuit', 5], ['rays', 'Rays', 6], ['aurora', 'Aurora', 7], ['topo', 'Contours', 99], ['bubbles', 'Bubbles', 99], ['pixels', 'Pixels', 99], ['lightning', 'Storm', 99], ['galaxy', 'Galaxy', 99], ['blades', 'Crossed blades', 99], ['shields', 'Shields', 99], ['arenaring', 'Arena', 99], ['flames', 'Flames', 99], ['crowns', 'Crowns', 99], ['crystal', 'Crystal', 99]];
  function hexP(cx, cy, r) { var p = [], k; for (k = 0; k < 6; k++) p.push((cx + r * Math.cos(k * Math.PI / 3)).toFixed(1) + ' ' + (cy + r * Math.sin(k * Math.PI / 3)).toFixed(1)); return 'M' + p.join('L') + 'Z'; }
  function pattern(id, w, h, uid) {
    var u = 'pt' + (uid || ''), L = 'fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="1.6"', LW = function (sw) { return 'fill="none" stroke="#fff" stroke-opacity=".13" stroke-width="' + sw + '"'; }, tile = function (tw, th, inner) { return '<defs><pattern id="' + u + '" width="' + tw + '" height="' + th + '" patternUnits="userSpaceOnUse">' + inner + '</pattern></defs><rect width="' + w + '" height="' + h + '" fill="url(#' + u + ')"/>'; }, k, o;
    switch (id) {
      case 'dots': return tile(30, 30, '<circle cx="15" cy="15" r="2.4" fill="#fff" fill-opacity=".17"/>');
      case 'grid': return tile(44, 44, '<path d="M44 0H0V44" ' + L + '/>');
      case 'diagonal': return tile(26, 26, '<path d="M-13 13 13 -13M0 26 26 0M13 39 39 13" stroke="#fff" stroke-opacity=".07" stroke-width="6" fill="none"/>');
      case 'waves': return tile(80, 26, '<path d="M0 13Q20 0 40 13T80 13" ' + LW(2.2) + '/>');
      case 'honeycomb': return tile(60, 69.28, [[0, 0], [60, 0], [0, 69.28], [60, 69.28], [30, 34.64]].map(function (c) { return '<path d="' + hexP(c[0], c[1], 20) + '" ' + L + '/>'; }).join(''));
      case 'chevrons': return tile(48, 28, '<path d="M0 14 24 0 48 14M0 28 24 14 48 28" ' + LW(2.4) + '/>');
      case 'scales': return tile(44, 44, [[22, 22], [0, 0], [44, 0], [0, 44], [44, 44]].map(function (c) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="22" ' + L + '/>'; }).join(''));
      case 'stars': return tile(72, 72, '<path d="M18 9 20.2 15.8 27 18 20.2 20.2 18 27 15.8 20.2 9 18 15.8 15.8Z" fill="#fff" fill-opacity=".2"/><path d="M54 49 55.6 54.4 61 56 55.6 57.6 54 63 52.4 57.6 47 56 52.4 54.4Z" fill="#fff" fill-opacity=".15"/>');
      case 'circuit': return tile(96, 96, '<path d="M0 24H40V56H96M24 0V16H64V96M0 80H16V70H36" ' + L + '/><circle cx="40" cy="24" r="3.4" fill="#fff" fill-opacity=".2"/><circle cx="40" cy="56" r="3.4" fill="#fff" fill-opacity=".2"/><circle cx="64" cy="16" r="3.4" fill="#fff" fill-opacity=".2"/><circle cx="36" cy="70" r="3.4" fill="#fff" fill-opacity=".2"/>');
      case 'rays': o = ''; for (k = 0; k < 18; k += 2) { var a0 = Math.PI * (.5 + k / 36), a1 = Math.PI * (.5 + (k + 1) / 36), R = Math.max(w, h) * 2, cx = w * .86; o += '<path d="M' + cx + ' 0L' + (cx + R * Math.cos(a0)).toFixed(0) + ' ' + (R * Math.sin(a0)).toFixed(0) + 'L' + (cx + R * Math.cos(a1)).toFixed(0) + ' ' + (R * Math.sin(a1)).toFixed(0) + 'Z" fill="#fff" fill-opacity=".07"/>'; } return o;
      case 'aurora': return '<path d="M0 ' + h * .5 + 'C' + w * .25 + ' ' + h * .25 + ' ' + w * .5 + ' ' + h * .75 + ' ' + w + ' ' + h * .38 + 'V' + h * .55 + 'C' + w * .5 + ' ' + h * .95 + ' ' + w * .25 + ' ' + h * .45 + ' 0 ' + h * .72 + 'Z" fill="#fff" fill-opacity=".09"/><path d="M0 ' + h * .72 + 'C' + w * .3 + ' ' + h * .5 + ' ' + w * .6 + ' ' + h * .98 + ' ' + w + ' ' + h * .62 + 'V' + h * .74 + 'C' + w * .6 + ' ' + h * 1.05 + ' ' + w * .3 + ' ' + h * .62 + ' 0 ' + h * .86 + 'Z" fill="#fff" fill-opacity=".07"/><path d="M0 ' + h * .22 + 'C' + w * .3 + ' ' + h * .05 + ' ' + w * .6 + ' ' + h * .4 + ' ' + w + ' ' + h * .12 + 'V' + h * .22 + 'C' + w * .6 + ' ' + h * .5 + ' ' + w * .3 + ' ' + h * .15 + ' 0 ' + h * .3 + 'Z" fill="#fff" fill-opacity=".06"/>';
      case 'topo': return tile(180, 130, [[1, 0], [.7, 0], [.42, 0]].map(function (c) { return '<path transform="translate(90 65) scale(' + c[0] + ') translate(-90 -65)" d="M24 64C24 30 80 14 116 34S168 84 126 104 26 100 24 64Z" ' + LW(1.6) + '/>'; }).join(''));
      case 'bubbles': return tile(120, 120, '<circle cx="28" cy="30" r="16" ' + LW(2) + '/><circle cx="82" cy="24" r="8" fill="#fff" fill-opacity=".1"/><circle cx="92" cy="80" r="22" ' + LW(2) + '/><circle cx="34" cy="90" r="10" fill="#fff" fill-opacity=".09"/><circle cx="64" cy="58" r="4" fill="#fff" fill-opacity=".16"/>');
      case 'pixels': return tile(48, 48, '<rect x="0" y="0" width="24" height="24" fill="#fff" fill-opacity=".09"/><rect x="24" y="24" width="24" height="24" fill="#fff" fill-opacity=".06"/><rect x="24" y="0" width="12" height="12" fill="#fff" fill-opacity=".12"/>');
      case 'lightning': return tile(130, 130, '<path d="M66 8 40 64H60L50 122 92 54H70Z" fill="#fff" fill-opacity=".1"/><path d="M112 20 104 40H114L110 60 126 34H116Z" fill="#fff" fill-opacity=".07"/>');
      case 'galaxy': o = ''; for (k = 0; k < 90; k++) { var gx = (Math.sin(k * 12.9898) * 43758.5453 % 1 + 1) % 1, gy = (Math.sin(k * 78.233 + 1) * 24634.6345 % 1 + 1) % 1; o += '<circle cx="' + (gx * w).toFixed(0) + '" cy="' + (gy * h).toFixed(0) + '" r="' + (k % 7 === 0 ? 2.8 : 1.4) + '" fill="#fff" fill-opacity="' + (k % 7 === 0 ? .4 : .22) + '"/>'; }
        return '<ellipse cx="' + w * .62 + '" cy="' + h * .45 + '" rx="' + w * .42 + '" ry="' + h * .16 + '" transform="rotate(-24 ' + w * .62 + ' ' + h * .45 + ')" fill="#fff" fill-opacity=".07"/><ellipse cx="' + w * .62 + '" cy="' + h * .45 + '" rx="' + w * .26 + '" ry="' + h * .09 + '" transform="rotate(-24 ' + w * .62 + ' ' + h * .45 + ')" fill="#fff" fill-opacity=".08"/>' + o;
      case 'blades': return tile(90, 90, '<path d="M20 20 70 70M70 20 20 70" ' + LW(3) + '/><path d="M16 28 28 16M62 74 74 62M16 62 28 74M62 16 74 28" ' + LW(3) + '/>');
      case 'shields': return tile(70, 84, '<path d="M35 8 62 18V42C62 58 48 68 35 74 22 68 8 58 8 42V18Z" ' + LW(2.4) + '/><path d="M35 22V60M20 38H50" ' + LW(1.6) + '/>');
      case 'arenaring': o = ''; for (k = 1; k <= 6; k++) o += '<circle cx="' + w * .5 + '" cy="' + h * 1.1 + '" r="' + (k * Math.max(w, h) * .13) + '" ' + LW(k % 2 ? 2.4 : 1.4) + '/>'; return o;
      case 'flames': return tile(80, 80, '<path d="M40 8C46 22 62 28 62 46 62 58 52 68 40 70 28 68 18 58 18 46 18 38 24 32 28 26 30 32 34 34 36 30 40 24 40 8 40 8Z" fill="#fff" fill-opacity=".09"/><path d="M40 40C43 46 50 48 50 56 50 62 45 66 40 66 35 66 30 62 30 56 30 50 37 46 40 40Z" fill="#fff" fill-opacity=".1"/>');
      case 'crystal': return tile(70, 80, '<path d="M35 4 50 22 46 58 35 76 24 58 20 22Z" '+L+'/><path d="M20 22H50M35 4V76M24 58 35 22 46 58" '+LW(1.2)+'/><path d="M8 40Q2 46 6 54M62 40Q68 46 64 54" '+LW(2)+'/>');
      case 'crowns': return tile(84, 64, '<path d="M14 46 18 20 32 34 42 14 52 34 66 20 70 46Z" fill="#fff" fill-opacity=".1"/><path d="M14 52H70" ' + LW(2.6) + '/>');
      default: return w_anim(id, w, h);
    }
  }
  function w_anim(id, w, h) { var x = window.HubIcons; return x && x.animPattern ? x.animPattern(id, w, h) : ''; }
  function patternSwatch(id, cls, w) { var C = CLASSES[key(cls)]; return '<svg class="pt-sw" width="' + w + '" height="' + Math.round(w * .6) + '" viewBox="0 0 1200 720" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="sg' + id + '" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="' + C.c + '"/><stop offset="1" stop-color="' + C.d + '"/></linearGradient></defs><rect width="1200" height="720" fill="url(#sg' + id + ')"/>' + pattern(id, 1200, 720, 's' + id) + '</svg>'; }

  /* leagues 0..6 */
  function league(i, size, rank) {
    var L = LEAGUES[Math.max(0, Math.min(6, i))], c = L.c, d = L.d, body;
    if (i <= 2) {
      var chev = '', n = i + 1, y0 = 27 - (n - 1) * 3.5 - 2;
      for (var k = 0; k < n; k++) { var y = y0 + k * 7; chev += '<path d="M24 ' + (y + 4) + 'L32 ' + y + ' 40 ' + (y + 4) + '" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'; }
      body = '<path d="M20 38 14 60 24 55 32 62 40 55 50 60 44 38Z" fill="' + d + '"/><circle cx="32" cy="27" r="22" fill="' + c + '" stroke="' + d + '" stroke-width="3"/><circle cx="32" cy="27" r="17" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1.5"/>' + chev;
    } else if (i === 3) {
      body = '<path d="M32 4 56 18V46L32 60 8 46V18Z" fill="' + c + '" stroke="' + d + '" stroke-width="3" stroke-linejoin="round"/><path d="M32 4V60M8 18 56 46M56 18 8 46" stroke="#fff" stroke-opacity=".38" stroke-width="1.6"/><path d="M32 16 46 24V40L32 48 18 40V24Z" fill="#fff" fill-opacity=".3"/>';
    } else if (i === 4) {
      body = '<path d="M17 8H47L60 24 32 60 4 24Z" fill="' + c + '" stroke="' + d + '" stroke-width="3" stroke-linejoin="round"/><path d="M4 24H60M17 8 24 24 32 60 40 24 47 8M24 24 32 8 40 24" stroke="#fff" stroke-opacity=".5" stroke-width="1.6" fill="none" stroke-linejoin="round"/><path d="M12 22 22 10" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-opacity=".8"/>';
    } else if (i === 6) {
      body = '<defs><linearGradient id="mwg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5b2fb0"/><stop offset="1" stop-color="#150a30"/></linearGradient><linearGradient id="mwg2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b2fb0"/><stop offset="1" stop-color="#150a30"/></linearGradient></defs>' +
        '<circle class="lg-glow" cx="32" cy="32" r="30" fill="#8a5cff"/><g class="lg-wl"><path d="M26 30C18 22 9 18 1 20 5 24 5 28 3 31 8 31 11 33 12 36 12 40 16 42 19 42 19 46 24 48 28 46Z" fill="url(#mwg)" stroke="#9b7fe0" stroke-width="1.4" stroke-linejoin="round"/><path d="M24 36C18 32 11 31 6 32M25 41C20 39 15 39 12 40" stroke="#c4a8ff" stroke-opacity=".6" stroke-width="1" fill="none"/></g>' +
        '<g class="lg-wr"><path d="M38 30C46 22 55 18 63 20 59 24 59 28 61 31 56 31 53 33 52 36 52 40 48 42 45 42 45 46 40 48 36 46Z" fill="url(#mwg2)" stroke="#9b7fe0" stroke-width="1.4" stroke-linejoin="round"/><path d="M40 36C46 32 53 31 58 32M39 41C44 39 49 39 52 40" stroke="#c4a8ff" stroke-opacity=".6" stroke-width="1" fill="none"/>' +
        '</g><g class="lg-fl"><path d="M32 3 43 15 41 44 32 60 23 44 21 15Z" fill="#241046" stroke="#e9dcff" stroke-width="1.8" stroke-linejoin="round"/>' +
        '<path d="M32 3 43 15 32 22Z" fill="#ff5fb0"/><path d="M32 3 21 15 32 22Z" fill="#7d5cff"/><path d="M21 15 32 22 28 38 23 44Z" fill="#2fd0e8"/><path d="M43 15 32 22 36 38 41 44Z" fill="#b040e8"/><path d="M32 22 36 38 32 60 28 38Z" fill="#3a1a78"/><path d="M28 38 32 60 23 44Z" fill="#1a8fc0"/><path d="M36 38 41 44 32 60Z" fill="#e04a9a"/>' +
        '<path d="M32 3V60M21 15 41 44M43 15 23 44" stroke="#fff" stroke-opacity=".28" stroke-width="1"/><path d="M27 12 30 8 31 16Z" fill="#fff" opacity=".85"/>' +
        '</g><g fill="#fff"><path class="lg-tw" d="M8 10 9.2 13 12 14 9.2 15 8 18 6.8 15 4 14 6.8 13Z" opacity=".9"/><path class="lg-tw lg-tw2" d="M57 8 58 10.4 60.4 11.4 58 12.4 57 15 56 12.4 53.6 11.4 56 10.4Z" opacity=".8"/><circle class="lg-tw" cx="52" cy="54" r="1.4" opacity=".7"/><circle cx="12" cy="52" r="1.2" opacity=".7"/></g>';
    } else {
      body = '<circle class="lg-glow" cx="32" cy="32" r="30" fill="#9b7fe0"/><g class="lg-fl"><path d="M32 2 49 18 46 46 32 62 18 46 15 18Z" fill="' + c + '" stroke="#9b7fe0" stroke-width="3" stroke-linejoin="round"/><path d="M32 2V62M15 18 46 46M49 18 18 46M15 18H49" stroke="#9b7fe0" stroke-opacity=".6" stroke-width="1.5"/><path d="M32 14 40 24 32 50 24 24Z" fill="#9b7fe0" fill-opacity=".45"/><path class="lg-tw" d="M22 14 26 8" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-opacity=".7"/><clipPath id="lgc"><path d="M32 2 49 18 46 46 32 62 18 46 15 18Z"/></clipPath><g clip-path="url(#lgc)"><path class="lg-sh" d="M-20 0 -6 0 14 64 0 64Z" fill="#fff" opacity=".4"/></g></g><g fill="#e9dcff"><path class="lg-tw" d="M10 12 11 15 14 16 11 17 10 20 9 17 6 16 9 15Z"/><path class="lg-tw lg-tw2" d="M55 40 56 42.6 58.6 43.6 56 44.6 55 47.2 54 44.6 51.4 43.6 54 42.6Z"/></g>';
    }
    if (rank >= 1 && rank <= 10) {   /* top ten in this league: the rank is pinned to the badge */
      var rc = rank === 1 ? '#e0a21b' : rank === 2 ? '#aeb8c4' : rank === 3 ? '#c98544' : '#3b4a42', tx = rank === 2 ? '#26303a' : '#fff', w = rank >= 10 ? 27 : 23;
      body += '<g><rect x="' + (63 - w) + '" y="41" width="' + w + '" height="20" rx="10" fill="' + rc + '" stroke="#fff" stroke-width="2"/><text x="' + (63 - w / 2) + '" y="55.5" font-size="' + (rank >= 10 ? 12 : 13) + '" font-weight="800" fill="' + tx + '" text-anchor="middle" font-family="system-ui,sans-serif">#' + rank + '</text></g>';
    }
    return svg(size || 48, body, L.n + ' league' + (rank >= 1 && rank <= 10 ? ', rank ' + rank : ''));
  }

  w.HubIcons = { CLASSES: CLASSES, CLASS_LIST: CLASS_LIST, TIER_C: TIER_C, TIER_SPAN: TIER_SPAN, TIERS: TIERS, LEAGUES: LEAGUES, PATTERNS: PATTERNS, pattern: pattern, patternSwatch: patternSwatch, tierIndex: tierIndex, tierInfo: tierInfo, tier: tier, title: title, cls: cls, league: league, key: key };
})(window);
