"""Emit data/kana.json: hiragana/katakana charts generated from code.

Katakana is derived from hiragana by a fixed Unicode offset (0x60), romaji from kana_lib.
Independent check against Unicode character names lives in verify.py.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kana_lib import hira_to_kata, romanise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent

BASIC = [
    ('a', ['あ', 'い', 'う', 'え', 'お']),
    ('k', ['か', 'き', 'く', 'け', 'こ']),
    ('s', ['さ', 'し', 'す', 'せ', 'そ']),
    ('t', ['た', 'ち', 'つ', 'て', 'と']),
    ('n', ['な', 'に', 'ぬ', 'ね', 'の']),
    ('h', ['は', 'ひ', 'ふ', 'へ', 'ほ']),
    ('m', ['ま', 'み', 'む', 'め', 'も']),
    ('y', ['や', None, 'ゆ', None, 'よ']),
    ('r', ['ら', 'り', 'る', 'れ', 'ろ']),
    ('w', ['わ', None, None, None, 'を']),
    ('', ['ん', None, None, None, None]),   # the lone ん has no row of its own
]
VOICED = [
    ('g', ['が', 'ぎ', 'ぐ', 'げ', 'ご']),
    ('z', ['ざ', 'じ', 'ず', 'ぜ', 'ぞ']),
    ('d', ['だ', 'ぢ', 'づ', 'で', 'ど']),
    ('b', ['ば', 'び', 'ぶ', 'べ', 'ぼ']),
    ('p', ['ぱ', 'ぴ', 'ぷ', 'ぺ', 'ぽ']),
]
YOUON_BASES = ['き', 'し', 'ち', 'に', 'ひ', 'み', 'り', 'ぎ', 'じ', 'び', 'ぴ']
SMALL = ['ゃ', 'ゅ', 'ょ']
ALT = {'を': 'wo', 'ぢ': 'di', 'づ': 'du', 'は': None}
# katakana-only extended sounds (small vowel combinations) with an example loanword
EXT = [
    ('ファ', 'フィ', 'フェ', 'フォ'),
    ('ティ', 'ディ'),
    ('ウィ', 'ウェ', 'ウォ'),
    ('シェ', 'ジェ', 'チェ'),
]


def cell(k, katakana=False):
    if k is None:
        return None
    r = romanise(k, macrons=False)
    c = {'k': hira_to_kata(k) if katakana else k, 'r': r}
    if k in ALT and ALT[k]:
        c['alt'] = ALT[k]
    return c


def rows(spec, katakana):
    return [{'label': lab, 'cells': [cell(k, katakana) for k in ks]} for lab, ks in spec]


def youon(katakana):
    out = []
    for b in YOUON_BASES:
        cs = [cell(b + s, katakana) for s in SMALL]
        label = cs[0]['r'][:-1]  # e.g. kya -> ky, sha -> sh
        out.append({'label': label, 'cells': cs})
    return out


def ext_rows():
    out = []
    for grp in EXT:
        cells = [{'k': k, 'r': romanise(k, macrons=False)} for k in grp]
        out.append({'label': cells[0]['r'][:-1] if len(grp) > 1 else '', 'cells': cells})
    return out


def build():
    data = {
        'hira': {'basic': rows(BASIC, False), 'voiced': rows(VOICED, False), 'youon': youon(False)},
        'kata': {'basic': rows(BASIC, True), 'voiced': rows(VOICED, True), 'youon': youon(True), 'ext': ext_rows()},
    }
    # words for every basic hiragana (hand-written spec; verified in verify.py)
    (ROOT / 'data' / 'kana.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    n = sum(1 for r in data['hira']['basic'] for c in r['cells'] if c)
    print(f'kana.json: {n} basic hiragana, {sum(1 for r in data["hira"]["voiced"] for c in r["cells"] if c)} voiced, '
          f'{sum(len(r["cells"]) for r in data["hira"]["youon"])} yoon')


if __name__ == '__main__':
    build()
