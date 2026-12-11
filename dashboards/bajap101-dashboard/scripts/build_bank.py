"""Emit data/questions.json from scripts/bank_src/set{1,2}/*.json (drafted MCQs, grounded in the course notes).
Titles/order come from data/syllabus.json so the bank can never drift from the dashboard structure."""
import json, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
syl = json.loads((ROOT / 'data' / 'syllabus.json').read_text(encoding='utf-8'))
info = {}
for m in syl['modules']:
    for ti, t in enumerate(m['topics'], 1):
        for si, s in enumerate(t['subtopics'], 1):
            info[s['id']] = dict(m=m['n'], t=t['id'], tt=t['title'], tn=ti, s=s['id'], st=s['title'], sn=f'{ti}.{si}')
out = []
for setn in (1, 2):
    for f in sorted((ROOT / 'scripts' / 'bank_src' / f'set{setn}').glob('*.json')):
        for q in json.loads(f.read_text(encoding='utf-8')):
            i = info[q['sub']]
            out.append(dict(set=setn, m=i['m'], t=i['t'], s=i['s'], lv=q['level'], q=q['q'],
                            o=q['options'], a='ABCD'.index(q['answer']), ref=q['evidence']))
order = {s: n for n, s in enumerate(info)}
out.sort(key=lambda x: (x['set'], order[x['s']]))
structure = [dict(n=m['n'], title=m['title'], topics=[dict(id=t['id'], title=t['title'], subs=[dict(id=s['id'], title=s['title']) for s in t['subtopics']] ) for t in m['topics']]) for m in syl['modules']]
(ROOT / 'data' / 'questions.json').write_text(json.dumps(dict(structure=structure, questions=out), ensure_ascii=False), encoding='utf-8')
c = collections.Counter(x['set'] for x in out)
print('questions.json:', dict(c), 'subtopics covered:', len({x['s'] for x in out}))
