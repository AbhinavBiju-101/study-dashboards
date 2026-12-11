"""Emit data/syllabus.json from syllabus_spec.py."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from syllabus_spec import COURSE, MODULES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build():
    mods = []
    for m in MODULES:
        topics = []
        for t in m['topics']:
            topics.append({
                'id': t['id'], 'title': t['title'], 'summary': t['summary'], 'excluded': False,
                'subtopics': [{'id': i, 'title': ti, 'summary': su} for i, ti, su in t['subs']],
            })
        mods.append({k: v for k, v in m.items() if k != 'topics'} | {'topics': topics})
    out = {'course': COURSE, 'modules': mods}
    (ROOT / 'data' / 'syllabus.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    n_t = sum(len(m['topics']) for m in mods)
    n_s = sum(len(t['subtopics']) for m in mods for t in m['topics'])
    print(f'syllabus.json: {len(mods)} modules, {n_t} topics, {n_s} subtopics')


if __name__ == '__main__':
    build()
