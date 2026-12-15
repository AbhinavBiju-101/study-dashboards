"""Emit data/content3.json (Module 3). Conjugations, prices and romaji are generated, never typed."""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import content3_spec as C  # noqa: E402
from build_content import phrase  # noqa: E402
from build_numbers import reading  # noqa: E402
from kana_lib import romanise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def yen(n):
    return reading(n) + 'えん'


def sub_yen(s):
    return re.sub(r'\{(\d+)\}', lambda m: yen(int(m.group(1))), s)


def words(rows):
    return [{'kana': k, 'romaji': romanise(k), 'en': en} for k, en in rows]


def ph(spec, cap=False):
    d, r = phrase(sub_yen(spec), cap=cap)
    return d, r


def sent3(rows):  # (label, kana, en)
    out = []
    for lab, k, en in rows:
        d, r = ph(k, cap=True)
        out.append({'label': lab, 'kana': d, 'romaji': r, 'en': en})
    return out


def sent2(rows):  # (kana, en)
    out = []
    for k, en in rows:
        d, r = ph(k, cap=True)
        out.append({'kana': d, 'romaji': r, 'en': en})
    return out


def dia(rows):
    out = []
    for who, k, en in rows:
        d, r = ph(k, cap=True)
        out.append({'who': who, 'kana': d, 'romaji': r, 'en': en})
    return out


def i_forms(a):
    if a == 'いい':
        stem = 'よ'
        pres = 'いい'
    else:
        stem = a[:-1]
        pres = a
    return [pres + 'です', stem + 'くないです', stem + 'かったです', stem + 'くなかったです']


def na_forms(a):
    return [a + 'です', a + 'じゃ ありません', a + 'でした', a + 'じゃ ありませんでした']


def table(rows, fn):
    out = []
    for k, en in rows:
        out.append({'a': k, 'a_r': romanise(k), 'en': en,
                    'forms': [{'kana': f, 'romaji': romanise(f).replace('desu', ' desu').replace('arimasen', ' arimasen').replace('  ', ' ')}
                              for f in fn(k)]})
    return out


def fix_forms(tbl):
    # readable romaji: split off the polite ending, e.g. oishikunai desu; ja arimasen
    for row in tbl:
        for f in row['forms']:
            d = f['kana']
            if d.endswith('です'):
                f['romaji'] = romanise(d[:-2]) + ' desu'
            elif 'じゃ ありません' in d:
                base, tail = d.split('じゃ ありません')
                f['romaji'] = romanise(base) + ' ja arimasen' + (' deshita' if tail == 'でした' else '')
            elif d.endswith('でした'):
                f['romaji'] = romanise(d[:-3]) + ' deshita'
    return tbl


def verb_forms(stem):
    out = []
    for suf in ('ます', 'ません', 'ました', 'ませんでした'):
        k = stem + suf
        out.append({'kana': k, 'romaji': romanise(k)})
    return out


def build():
    o = {}
    o['adj_i'] = fix_forms(table(C.ADJ_I, i_forms))
    o['adj_na'] = fix_forms(table(C.ADJ_NA, na_forms))
    o['i_sentences'] = sent3(C.I_SENTENCES)
    o['na_sentences'] = sent3(C.NA_SENTENCES)
    o['lookalike_na'] = words(C.LOOKALIKE_NA)
    o['adj_pairs'] = [{'a': a, 'a_r': romanise(a), 'en': ae, 'b': b, 'b_r': romanise(b), 'ben': be} for a, ae, b, be in C.ADJ_PAIRS]
    o['noun_sentences'] = sent3(C.NOUN_SENTENCES)
    o['degree'] = []
    for w, en, rule, ex, exen in C.DEGREE:
        d, r = ph(ex, cap=True)
        o['degree'].append({'kana': w, 'romaji': romanise(w), 'en': en, 'rule': rule, 'ex': d, 'ex_r': r, 'ex_en': exen})
    o['colors'] = [{'noun': n, 'noun_r': romanise(n), 'adj': a, 'adj_r': romanise(a) if a else '', 'en': en} for n, a, en in C.COLORS]
    o['color_foods'] = [{'food': f, 'food_r': romanise(f), 'color': c, 'color_r': romanise(c)} for f, c in C.COLOR_FOODS]
    o['color_sentences'] = sent3(C.COLOR_SENTENCES)
    o['meals'] = words(C.MEALS)
    o['meal_sentences'] = sent2(C.MEAL_SENTENCES)
    o['dishes'] = words(C.DISHES)
    o['drinks'] = words(C.DRINKS)
    o['drink_sentences'] = sent2(C.DRINK_SENTENCES)
    o['tastes'] = [{'a': a, 'a_r': romanise(a), 'en': ae, 'b': b, 'b_r': romanise(b), 'ben': be} for a, ae, b, be in C.TASTES]
    o['taste_sentences'] = sent3(C.TASTE_SENTENCES)
    o['verbs'] = [{'stem': s, 'en': en, 'forms': verb_forms(s)} for s, en in C.VERBS]
    o['verb_sentences'] = sent3(C.VERB_SENTENCES)
    o['enter'] = dia(C.ENTER)
    o['order_frames'] = sent2(C.ORDER_FRAMES)
    o['staff_replies'] = sent2(C.STAFF_REPLIES)
    o['menu'] = [{'kana': k, 'romaji': romanise(k), 'en': en, 'price': p, 'price_kana': yen(p), 'price_r': romanise(yen(p))} for k, en, p in C.MENU]
    o['price_sentences'] = sent2(C.PRICE_SENTENCES)
    total = sum(p * n for _, p, n in C.RECEIPT)
    o['receipt'] = {'lines': [{'kana': k, 'romaji': romanise(k), 'price': p, 'n': n} for k, p, n in C.RECEIPT], 'total': total,
                    'total_kana': yen(total), 'total_r': romanise(yen(total))}
    o['dialogue'] = dia(C.DIALOGUE)
    (ROOT / 'data' / 'content3.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')
    print({k: (len(v) if isinstance(v, list) else '-') for k, v in o.items()})
    for r in o['adj_i'][:2] + o['adj_na'][:1]:
        print(r['a'], [f['kana'] + ' | ' + f['romaji'] for f in r['forms']])
    print(o['adj_i'][-1]['forms'][1], o['receipt'], o['dialogue'][-1], o['price_sentences'][3])


if __name__ == '__main__':
    build()
