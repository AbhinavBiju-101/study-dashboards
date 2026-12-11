"""Emit data/content2.json (Module 2) from content2_spec.py. Romaji is generated, never typed."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import content2_spec as C  # noqa: E402
from build_content import phrase  # noqa: E402
from kana_lib import romanise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def is_kata(s):
    return 0x30A0 <= ord(s[0]) <= 0x30FF


def words(rows):
    return [{'kana': k, 'romaji': romanise(k), 'en': en} for k, en in rows]


def split_script(rows):
    w = words(rows)
    return {'native': [x for x in w if not is_kata(x['kana'])], 'loan': [x for x in w if is_kata(x['kana'])]}


def sent(rows, label=True):
    out = []
    for r in rows:
        if label and len(r) == 3:
            lab, k, en = r
        else:
            lab, (k, en) = None, r[-2:] if len(r) == 3 else r
        d, ro = phrase(k)
        out.append({'label': lab, 'kana': d, 'romaji': ro, 'en': en})
    return out


def sent_plain(rows):  # (kana, en)
    out = []
    for k, en in rows:
        d, ro = phrase(k, cap=False)
        out.append({'kana': d, 'romaji': ro, 'en': en})
    return out


def trio(rows):  # (kana, en, note)
    out = []
    for k, en, note in rows:
        d, ro = phrase(k, cap=False)
        out.append({'kana': d, 'romaji': ro, 'en': en, 'note': note})
    return out


def dialogue(rows):
    out = []
    for who, k, en in rows:
        d, ro = phrase(k)
        out.append({'who': who, 'kana': d, 'romaji': ro, 'en': en})
    return out


def people_counter():
    special = {1: 'ひとり', 2: 'ふたり', 4: 'よにん', 7: 'ななにん', 9: 'きゅうにん'}
    base = {3: 'さん', 5: 'ご', 6: 'ろく', 8: 'はち', 10: 'じゅう'}
    kanji = '一二三四五六七八九十'
    out = []
    for n in range(1, 11):
        k = special.get(n) or base[n] + 'にん'
        alt = 'しちにん' if n == 7 else ''
        out.append({'n': n, 'kanji': kanji[n - 1] + '人', 'kana': k, 'romaji': romanise(k),
                    'alt': alt, 'alt_romaji': romanise(alt) if alt else ''})
    return out


def build():
    o = {}
    o['veg'] = split_script(C.VEG)
    o['fruit'] = split_script(C.FRUIT)
    o['food_sentences'] = sent(C.FOOD_SENTENCES)
    o['head'] = words(C.HEAD)
    o['trunk'] = words(C.TRUNK)
    o['health_words'] = words(C.HEALTH_WORDS)
    o['health_sentences'] = sent_plain(C.HEALTH_SENTENCES)
    o['family'] = [{'en': en, 'own': a, 'own_r': romanise(a), 'other': b, 'other_r': romanise(b)} for en, a, b in C.FAMILY]
    o['address_home'] = [{'en': en, 'kana': k, 'romaji': romanise(k)} for en, k in C.ADDRESS_HOME]
    o['family_sentences'] = sent(C.FAMILY_SENTENCES)
    o['family_dialogue'] = dialogue(C.FAMILY_DIALOGUE)
    o['people'] = people_counter()
    o['kanji2'] = [{'k': k, 'strokes': st, 'on': on, 'kun': kun, 'en': en,
                    'words': [{'w': w, 'kana': ka, 'romaji': romanise(ka), 'en': e} for w, ka, e in ws]}
                   for k, st, on, kun, en, ws in C.KANJI2]
    o['homes'] = words(C.HOMES)
    o['rooms'] = words(C.ROOMS)
    o['things'] = words(C.THINGS)
    o['positions'] = words(C.POSITIONS)
    o['position_sentences'] = sent_plain(C.POSITION_SENTENCES)
    o['thing_count'] = [{'n': n, 'kana': k, 'romaji': romanise(k), 'en': str(n)} for n, k in C.THING_COUNT]
    o['animals'] = words(C.ANIMALS)
    o['exist_sentences'] = sent(C.EXIST_SENTENCES)
    o['compliments'] = trio(C.COMPLIMENTS)
    o['responses'] = trio(C.RESPONSES)
    o['adj_i'] = [{'a': a, 'a_r': romanise(a), 'en': ae, 'b': b, 'b_r': romanise(b), 'ben': be} for a, ae, b, be in C.ADJ_I]
    o['adj_na'] = words(C.ADJ_NA)
    o['adj_sentences'] = sent(C.ADJ_SENTENCES)
    o['model_home'] = sent_plain(C.MODEL_HOME)
    o['visit_dialogue'] = dialogue(C.VISIT_DIALOGUE)
    (ROOT / 'data' / 'content2.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')
    print('content2.json:', {k: (len(v) if isinstance(v, list) else {a: len(b) for a, b in v.items()}) for k, v in o.items()})
    for x in o['food_sentences'][:3] + o['family_dialogue'][:2] + o['visit_dialogue'][:3]:
        print('  ', x['kana'], '|', x['romaji'])


if __name__ == '__main__':
    build()
