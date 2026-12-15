"""Emit data/content5.json (Module 5). The こ・そ・あ・ど grid is built from its four stems, never typed."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import content5_spec as C  # noqa: E402
from build_content import phrase  # noqa: E402
from kana_lib import romanise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
STEMS = ['こ', 'そ', 'あ', 'ど']
ROW_SUFFIX = [('thing (pronoun)', 'れ'), ('before a noun', 'の'), ('place', None), ('direction · polite', 'ちら'), ('kind of', 'んな')]


def grid():
    rows = []
    for (label, en, _forms), (lab2, suf) in zip(C.KOSOADO_ROWS, ROW_SUFFIX):
        assert label == lab2
        if suf is None:
            forms = ['ここ', 'そこ', 'あそこ', 'どこ']      # irregular: あ takes そこ
        else:
            forms = [s + suf for s in STEMS]
        rows.append({'label': label, 'en': en, 'forms': [{'kana': f, 'romaji': romanise(f)} for f in forms]})
    return rows


def words(rows):
    return [{'kana': k.replace('|', ' '), 'romaji': romanise(k.replace('|', ' ')).replace('  ', ' '), 'en': en} for k, en in rows]


def sent3(rows):
    out = []
    for lab, k, en in rows:
        d, r = phrase(k)
        out.append({'label': lab, 'kana': d, 'romaji': r, 'en': en})
    return out


def sent2(rows):
    out = []
    for k, en in rows:
        d, r = phrase(k)
        out.append({'kana': d, 'romaji': r, 'en': en})
    return out


def dia(rows):
    out = []
    for who, k, en in rows:
        d, r = phrase(k)
        out.append({'who': who, 'kana': d, 'romaji': r, 'en': en})
    return out


def build():
    o = {}
    o['kosoado'] = grid()
    o['objects'] = words(C.OBJECTS)
    o['pronoun_sentences'] = sent3(C.PRONOUN_SENTENCES)
    o['noun_sentences'] = sent3(C.NOUN_SENTENCES)
    o['places'] = words(C.PLACES)
    o['place_sentences'] = sent3(C.PLACE_SENTENCES)
    o['possess_words'] = words(C.POSSESS_WORDS)
    o['possess_sentences'] = sent3(C.POSSESS_SENTENCES)
    o['qwords'] = []
    for w, cat, en, ex, exen in C.QUESTION_WORDS:
        d, r = phrase(ex)
        o['qwords'].append({'kana': w, 'romaji': romanise(w.split(' / ')[0]) + (' / ' + romanise(w.split(' / ')[1]) if ' / ' in w else ''),
                            'cat': cat, 'en': en, 'ex': d, 'ex_r': r, 'ex_en': exen})
    o['categories'] = [{'cat': c, 'words': w, 'en': en} for c, w, en in C.CATEGORIES]
    o['pairs'] = []
    for st, q, en, a, b in C.PATTERN_PAIRS:
        sd, sr = phrase(st)
        qd, qr = phrase(q)
        o['pairs'].append({'s': sd, 's_r': sr, 'q': qd, 'q_r': qr, 'en': en, 'old': a, 'new': b})
    o['nan_sentences'] = sent3(C.NAN_SENTENCES)
    o['yesno'] = []
    for lab, q, a, en in C.YESNO:
        qd, qr = phrase(q)
        ad, ar = phrase(a)
        o['yesno'].append({'label': lab, 'q': qd, 'q_r': qr, 'a': ad, 'a_r': ar, 'en': en})
    o['wh_answers'] = []
    for w, q, a, en in C.WH_ANSWERS:
        qd, qr = phrase(q)
        ad, ar = phrase(a)
        o['wh_answers'].append({'w': w, 'q': qd, 'q_r': qr, 'a': ad, 'a_r': ar, 'en': en})
    o['intro_sentences'] = sent3(C.INTRO_SENTENCES)
    o['people'] = [{'name': n, 'name_r': romanise(n), 'nation': na, 'nation_r': romanise(na), 'job': j, 'job_r': romanise(j),
                    'age': ag, 'rel': phrase(rel)[0], 'rel_r': phrase(rel, cap=False)[1], 'look': phrase(lk)[0], 'look_r': phrase(lk, cap=False)[1]}
                   for n, na, j, ag, rel, lk in C.PEOPLE]
    o['jobs'] = words(C.JOBS)
    o['nations'] = words(C.NATIONS)
    o['relations'] = words(C.RELATIONS)
    o['look'] = words(C.LOOK_ADJ)
    o['clothes'] = words(C.CLOTHES)
    o['describe_sentences'] = sent3(C.DESCRIBE_SENTENCES)
    o['dialogue_photo'] = dia(C.DIALOGUE_PHOTO)
    o['dialogue_lost'] = dia(C.DIALOGUE_LOST)
    (ROOT / 'data' / 'content5.json').write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding='utf-8')
    print({k: (len(v) if isinstance(v, list) else '-') for k, v in o.items()})
    for r in o['kosoado']:
        print(r['label'], [f['kana'] + '/' + f['romaji'] for f in r['forms']])
    print(o['qwords'][15], o['people'][0], o['dialogue_photo'][-1], o['look'][:2], o['possess_sentences'][4])


if __name__ == '__main__':
    build()
