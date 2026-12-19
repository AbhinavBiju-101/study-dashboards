/* Critical-hit animation cosmetics: extra equippable "styles" for the critical strike and critical heal cutscenes.
   They live in the same wardrobe as accessories (slots 'catk' / 'cheal'); the effect itself is drawn by hub-cutscene.js.
   Ids and unlock rules mirror cos_catalog() in supabase/social.sql. */
(function (w) {
  'use strict';
  var C = w.HubCos; if (!C) return;
  var A = [['inferno', 'Inferno Strike', 'Embers and a ring of fire burst out of the target.', 'rare', 'tier:3'], ['frost', 'Frostbite Strike', 'The hit lands in a spray of ice and a flash of cold.', 'rare', 'tier:4'],
    ['storm', 'Stormcall Strike', 'Three bolts of lightning follow every critical hit.', 'epic', 'chest'], ['void', 'Void Strike', 'Light is dragged in, then the hit detonates in violet.', 'epic', 'chest'],
    ['sakura', 'Sakura Strike', 'A blizzard of pink petals around the target.', 'legendary', 'chest']];
  var H = [['sunbeam', 'Sunbeam Heal', 'Pillars of golden light and rising crosses.', 'rare', 'tier:3'], ['bloom', 'Bloom Heal', 'Petals drift up as the wounds close.', 'rare', 'tier:4'],
    ['aurora', 'Aurora Heal', 'Green-blue ribbons of light wash over the fighter.', 'epic', 'chest'], ['starfall', 'Starfall Heal', 'Stars rain down and settle as health.', 'epic', 'chest'],
    ['moonlit', 'Moonlit Heal', 'A cool silver glow gathers and soothes.', 'legendary', 'chest']];
  var none = function () { return ''; };
  ['warrior', 'archer', 'wizard', 'engineer', 'striker'].forEach(function (cls) {
    A.forEach(function (r) { push(cls + '_catk_' + r[0], cls, r, 'catk'); });
    H.forEach(function (r) { push(cls + '_cheal_' + r[0], cls, r, 'cheal'); });
  });
  function push(id, cls, r, slot) { var o = { id: id, cls: cls, name: r[1], desc: r[2], slot: slot, rarity: r[3], req: r[4], draw: none, crit: r[0] }; C.LIST.push(o); C.BY[id] = o; }
  C.SLOTS.catk = 'Crit attack'; C.SLOTS.cheal = 'Crit heal'; C.MAX = 7;
  var old = C.layers;
  C.layers = function (cls, ids, a) { return old(cls, (ids || []).filter(function (id) { var c = C.BY[id]; return !c || (c.slot !== 'catk' && c.slot !== 'cheal'); }), a); };
})(window);
