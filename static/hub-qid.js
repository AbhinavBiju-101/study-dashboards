/* Stable question ids, shared by the single-subject quiz recorder, the mixed quiz, the Review log and Insights.
 *   id = "<subject>:" + base36( cyrb53( norm(stem) + "|" + sorted(norm(options)).join("|") ) )
 * norm = Unicode NFKC, lower-case, everything except letters and digits collapsed to one space.
 * Option order and punctuation do not matter, so shuffled options and cosmetic edits keep the same id.
 * banks.py (qid) implements exactly the same thing; tools/check_qids.py compares the two.
 * legacy() is the older id (djb2 over ASCII letters of the stem only) that attempts saved before this change carry. */
(function (w) {
  'use strict';
  function norm(t) { return String(t == null ? '' : t).normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim(); }
  function cyrb53(str) {
    var h1 = 0xdeadbeef, h2 = 0x41c6ce57, i, ch;
    for (i = 0; i < str.length; i++) { ch = str.charCodeAt(i); h1 = Math.imul(h1 ^ ch, 2654435761); h2 = Math.imul(h2 ^ ch, 1597334677); }
    h1 = Math.imul(h1 ^ (h1 >>> 16), 2246822507); h1 ^= Math.imul(h2 ^ (h2 >>> 13), 3266489909);
    h2 = Math.imul(h2 ^ (h2 >>> 16), 2246822507); h2 ^= Math.imul(h1 ^ (h1 >>> 13), 3266489909);
    return 4294967296 * (2097151 & h2) + (h1 >>> 0);
  }
  function id(slug, stem, options) {
    var o = Array.isArray(options) ? options.map(norm).sort() : [];
    return slug + ':' + cyrb53(norm(stem) + '|' + o.join('|')).toString(36);
  }
  function legacy(slug, stem) {
    var h = 5381, i, t = String(stem).toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
    for (i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0;
    return slug + ':' + h.toString(36);
  }
  w.HubQid = { id: id, legacy: legacy, norm: norm };
})(typeof window !== 'undefined' ? window : globalThis);
