"""Emit data/content.json from content_spec.py; romaji is generated, never typed."""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import content_spec as C  # noqa: E402
from kana_lib import macronise, romanise  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PART = {'は': 'wa', 'へ': 'e', 'を': 'o'}
MARK = re.compile('‹(.)›')


NAMES = ('mīra', 'tanaka', 'indo', 'nihon')


def phrase(spec: str, cap: bool = True):
    """-> (display kana, romaji). Markers: ‹は› particle read wa/e/o; | romaji-only space; ¦ romaji-only hyphen."""
    display = MARK.sub(lambda m: m.group(1), spec).replace('|', '').replace('¦', '')
    parts, last = [], 0
    for m in MARK.finditer(spec):
        parts.append(romanise(spec[last:m.start()], macrons=False))
        parts.append(' ' + PART.get(m.group(1), romanise(m.group(1), macrons=False)) + ' ')
        last = m.end()
    parts.append(romanise(spec[last:], macrons=False))
    r = macronise(''.join(parts))
    r = r.replace('|', ' ').replace('¦', '-').replace('。', '. ').replace('、', ', ').replace('？', '? ')
    r = re.sub(r'\s+', ' ', r).strip()
    r = re.sub(r'\s+([.,?])', r'\1', r)
    if cap:
        words = r.split(' ')
        for i, w in enumerate(words):
            if w.lower().startswith(NAMES):
                words[i] = w[0].upper() + w[1:]
        r = ' '.join(words)
        r = re.sub(r'(^|[.?] )([a-zāīūēō])', lambda m: m.group(1) + m.group(2).upper(), r)
    return display, r


def p(spec):
    d, r = phrase(spec)
    return {'kana': d, 'romaji': r}


# set phrases whose written は is pronounced wa
SPECIAL = {'こんにちは': 'konnichiwa', 'こんばんは': 'konbanwa'}


def pr(spec):
    if spec in SPECIAL:
        return {'kana': spec, 'romaji': SPECIAL[spec]}
    return {'kana': spec, 'romaji': phrase(spec, cap=False)[1]}


def build():
    out = {}
    out['word_per_kana'] = {k: {'word': w, 'romaji': (romanise(w) if w[0] != '(' else ''), 'en': en}
                            for k, (w, en) in C.WORD_PER_KANA.items()}
    out['hira_practice'] = [{'heading': h, 'hint': hint,
                             'words': [{'kana': k, 'romaji': romanise(k), 'en': en} for k, en in ws]}
                            for h, hint, ws in C.HIRA_PRACTICE]
    out['loanwords'] = [{'heading': h, 'words': [{'kata': k, 'romaji': romanise(k), 'en': en} for k, en in ws]}
                        for h, ws in C.LOANWORDS]
    out['ext_words'] = {k: {'word': w, 'romaji': romanise(w), 'en': en} for k, (w, en) in C.EXT_WORDS.items()}
    out['kanji'] = [{'k': k, 'strokes': st, 'on': on, 'kun': kun, 'en': en,
                     'words': [{'w': w, 'kana': ka, 'romaji': romanise(ka), 'en': e} for w, ka, e in ws]}
                    for k, st, on, kun, en, ws in C.KANJI]

    def table(rows):
        return [dict(pr(k), en=en, note=note) for k, en, note in rows]
    out['greet_daily'] = table(C.GREET_DAILY)
    out['greet_home'] = table(C.GREET_HOME)
    out['greet_meet'] = [dict(pr(k) if '/' not in k else {'kana': k, 'romaji': ' / '.join(romanise(x.strip()) for x in k.split('/'))},
                              en=en, note=note) for k, en, note in C.GREET_MEET]
    out['register'] = [{'casual': a, 'casual_r': ' / '.join(romanise(x.strip()) for x in a.split('/')),
                        'polite': b, 'polite_r': ' / '.join(romanise(x.strip()) for x in b.split('/')), 'note': n}
                       for a, b, n in C.REGISTER_PAIRS]
    out['countries'] = [{'c': c, 'c_r': romanise(c).capitalize(), 'n': n, 'n_r': romanise(c).capitalize() + '-jin', 'en': en} for c, n, en in C.COUNTRIES]
    out['status'] = [{'k': k, 'romaji': romanise(k), 'en': en} for k, en in C.STATUS]
    out['pattern'] = [dict(label=l, en=en, **p(k)) for l, k, en in C.PATTERN_EXAMPLES]
    out['model_intro'] = [dict(en=en, **p(k)) for k, en in C.MODEL_INTRO]
    out['dialogue'] = [dict(who=w, en=en, **p(k)) for w, k, en in C.DIALOGUE]
    out['etiquette_words'] = table([(k, en, '') for k, en in C.ETIQUETTE_WORDS])
    (ROOT / 'data' / 'content.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('content.json:', {k: len(v) for k, v in out.items()})
    for x in out['model_intro'] + out['dialogue'][:2]:
        print('  ', x['kana'], '|', x['romaji'])


if __name__ == '__main__':
    build()
