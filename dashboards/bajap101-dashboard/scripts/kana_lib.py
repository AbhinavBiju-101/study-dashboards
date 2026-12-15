"""Shared kana helpers: hiragana <-> katakana conversion and a Hepburn romaniser.

Used by the data builders and by verify.py so that romaji shown on the pages is
generated / cross-checked by code instead of being retyped by hand.
"""

HIRA_BASE = {
    'あ': 'a', 'い': 'i', 'う': 'u', 'え': 'e', 'お': 'o',
    'か': 'ka', 'き': 'ki', 'く': 'ku', 'け': 'ke', 'こ': 'ko',
    'さ': 'sa', 'し': 'shi', 'す': 'su', 'せ': 'se', 'そ': 'so',
    'た': 'ta', 'ち': 'chi', 'つ': 'tsu', 'て': 'te', 'と': 'to',
    'な': 'na', 'に': 'ni', 'ぬ': 'nu', 'ね': 'ne', 'の': 'no',
    'は': 'ha', 'ひ': 'hi', 'ふ': 'fu', 'へ': 'he', 'ほ': 'ho',
    'ま': 'ma', 'み': 'mi', 'む': 'mu', 'め': 'me', 'も': 'mo',
    'や': 'ya', 'ゆ': 'yu', 'よ': 'yo',
    'ら': 'ra', 'り': 'ri', 'る': 'ru', 'れ': 're', 'ろ': 'ro',
    'わ': 'wa', 'を': 'o',
    'が': 'ga', 'ぎ': 'gi', 'ぐ': 'gu', 'げ': 'ge', 'ご': 'go',
    'ざ': 'za', 'じ': 'ji', 'ず': 'zu', 'ぜ': 'ze', 'ぞ': 'zo',
    'だ': 'da', 'ぢ': 'ji', 'づ': 'zu', 'で': 'de', 'ど': 'do',
    'ば': 'ba', 'び': 'bi', 'ぶ': 'bu', 'べ': 'be', 'ぼ': 'bo',
    'ぱ': 'pa', 'ぴ': 'pi', 'ぷ': 'pu', 'ぺ': 'pe', 'ぽ': 'po',
}
SMALL_Y = {'ゃ': 'a', 'ゅ': 'u', 'ょ': 'o'}
SMALL_V = {'ぁ': 'a', 'ぃ': 'i', 'ぅ': 'u', 'ぇ': 'e', 'ぉ': 'o'}
MACRON = {'a': 'ā', 'i': 'ī', 'u': 'ū', 'e': 'ē', 'o': 'ō'}


def kata_to_hira(s: str) -> str:
    return ''.join(chr(ord(c) - 0x60) if 0x30A1 <= ord(c) <= 0x30F6 else c for c in s)


def hira_to_kata(s: str) -> str:
    return ''.join(chr(ord(c) + 0x60) if 0x3041 <= ord(c) <= 0x3096 else c for c in s)


def romanise(text: str, macrons: bool = True) -> str:
    """Modified-Hepburn romaji. は/へ/を are read as ha/he/o (the character
    values); particle readings (wa/e) must be handled by the caller."""
    s = kata_to_hira(text)
    out = []
    geminate = False
    i = 0
    while i < len(s):
        ch = s[i]
        nxt = s[i + 1] if i + 1 < len(s) else ''
        if ch == 'っ':
            geminate = True
            i += 1
            continue
        if ch == 'ー':
            if out and out[-1] and out[-1][-1] in MACRON:
                out[-1] = out[-1][:-1] + MACRON[out[-1][-1]]
            i += 1
            continue
        if ch == 'ん':
            out.append("n'" if nxt and nxt in 'あいうえおやゆよ' else 'n')
            i += 1
            continue
        if ch in HIRA_BASE:
            base = HIRA_BASE[ch]
            if nxt in SMALL_Y:
                cons = base[:-1]
                v = SMALL_Y[nxt]
                piece = cons + v if cons in ('sh', 'ch', 'j') else cons + 'y' + v
                i += 2
            elif nxt in SMALL_V:
                v = SMALL_V[nxt]
                piece = 'w' + v if base == 'u' else base[:-1] + v
                i += 2
            else:
                piece = base
                i += 1
            if geminate:
                piece = ('t' if piece.startswith('ch') else piece[0]) + piece
                geminate = False
            out.append(piece)
            continue
        out.append(ch)
        i += 1
    r = ''.join(out)
    return macronise(r) if macrons else r


def macronise(r: str) -> str:
    # hiragana long i / long e stay 'ii' / 'ee' (ookii, oneesan); katakana ー gives ī / ē in romanise()
    for a, b in (('ou', 'ō'), ('oo', 'ō'), ('uu', 'ū'), ('aa', 'ā')):
        r = r.replace(a, b)
    return r


def norm(r: str) -> str:
    """Normalise romaji for comparison (ignore spaces, hyphens, punctuation)."""
    keep = []
    for c in r.lower():
        if c.isalpha() or c in "'":
            keep.append(c)
    return ''.join(keep).replace("'", '')


def romaji_variants(kana: str):
    """All romanisations of a kana string allowing は->ha|wa, へ->he|e, を->o."""
    results = ['']
    s = kata_to_hira(kana)
    # romanise segment-wise: split around ambiguous characters
    segs, cur = [], ''
    for c in s:
        if c in 'はへ':
            segs.append(('t', cur))
            segs.append(('a', c))
            cur = ''
        else:
            cur += c
    segs.append(('t', cur))
    # NB: splitting breaks small-kana/ っ context only when は/へ is next to them, which never occurs.
    out = ['']
    for kind, txt in segs:
        if kind == 't':
            out = [o + romanise(txt, macrons=False) for o in out]
        else:
            alts = {'は': ['ha', 'wa'], 'へ': ['he', 'e']}[txt]
            out = [o + a for o in out for a in alts]
    return [macronise(o) for o in out]
