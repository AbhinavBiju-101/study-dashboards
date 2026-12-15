"""BAJAP101 Japanese Level I - study dashboard (Modules 1-5).

Run:  pip install -r requirements.txt && python app.py   ->  http://127.0.0.1:5017
The hub can mount `app` (all links are relative via url_for, so a URL prefix works).
"""
import json
import pathlib

import random

from flask import Flask, abort, flash, redirect, render_template, request, url_for

ROOT = pathlib.Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = 'bajap101-local'


def _load(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


SYL = _load('syllabus.json')
KANA = _load('kana.json')
NUMS = _load('numbers.json')
CONTENT = _load('content.json')
CONTENT2 = _load('content2.json')
CONTENT3 = _load('content3.json')
CONTENT4 = _load('content4.json')
CONTENT5 = _load('content5.json')
BANK = _load('questions.json')


def _index_nodes(syl):
    """id -> {num, title, summary, module}; numbers are positional so headings can never drift from the dashboard."""
    nodes = {}
    for m in syl['modules']:
        for ti, t in enumerate(m['topics'], 1):
            nodes[t['id']] = dict(num=str(ti), title=t['title'], summary=t['summary'], module=m['n'], kind='topic')
            for si, s in enumerate(t['subtopics'], 1):
                nodes[s['id']] = dict(num=f'{ti}.{si}', title=s['title'], summary=s['summary'], module=m['n'], kind='sub')
    return nodes


NODES = _index_nodes(SYL)


@app.context_processor
def inject():
    mods = SYL['modules']
    return dict(
        syl=SYL, course=SYL['course'], modules=mods, built=[m for m in mods if m['built']],
        nodes=NODES, kana=KANA, nums=NUMS, content=CONTENT, c2=CONTENT2, c3=CONTENT3, c4=CONTENT4, c5=CONTENT5,
        n_topics=sum(len(m['topics']) for m in mods),
        n_subs=sum(len(t['subtopics']) for m in mods for t in m['topics']),
    )


def _module(n):
    for m in SYL['modules']:
        if m['n'] == n:
            return m
    abort(404)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/module/<int:n>')
def module(n):
    m = _module(n)
    built = [x for x in SYL['modules'] if x['built']]
    pos = [x['n'] for x in built].index(n) if m['built'] else None
    prev_m = built[pos - 1] if pos else None
    next_m = built[pos + 1] if pos is not None and pos + 1 < len(built) else None
    tpl = f'module{n}.html' if m['built'] and (ROOT / 'templates' / f'module{n}.html').exists() else 'module_pending.html'
    return render_template(tpl, m=m, prev_m=prev_m, next_m=next_m)


@app.route('/recap')
def recap():
    return render_template('recap.html')


LEVELS = ['Remember', 'Understand', 'Apply', 'Analyze', 'Evaluate', 'Create']
TOPIC_TITLE = {t['id']: t['title'] for m in SYL['modules'] for t in m['topics']}
SUB_TOPIC = {s['id']: t['id'] for m in SYL['modules'] for t in m['topics'] for s in t['subtopics']}


@app.route('/quiz')
def quiz_setup():
    """Quiz builder: tick modules/topics, question sets and Bloom's levels, choose a count."""
    cnt = {}
    for q in BANK['questions']:
        cnt.setdefault(q['t'], {}).setdefault(f"{q['set']}|{q['lv']}", 0)
        cnt[q['t']][f"{q['set']}|{q['lv']}"] += 1
    mods = []
    for m in SYL['modules']:
        topics = [dict(id=t['id'], label=t['title'], cnt=cnt.get(t['id'], {}), count=sum(cnt.get(t['id'], {}).values())) for t in m['topics']]
        mods.append(dict(num=m['n'], title=m['title'], accent=m['color'], topics=topics, total_available=sum(t['count'] for t in topics)))
    return render_template('quiz_setup.html', modules_ui=mods, levels=LEVELS, grand_total=len(BANK['questions']))


@app.route('/quiz/start', methods=['POST'])
def quiz_start():
    """Random, per-attempt-shuffled question set from the ticked topics / sets / levels."""
    selected = request.form.getlist('topics')  # e.g. ["1:m1-hira", "2:m2-food"]
    sets = [int(x) for x in request.form.getlist('sets') if x in ('1', '2')] or [1, 2]
    levels = [x for x in request.form.getlist('levels') if x in LEVELS] or LEVELS
    backtracking = request.form.get('backtracking') == 'on'
    try:
        requested = int(request.form.get('count', 10))
    except ValueError:
        requested = 10
    wanted = set()
    for tok in selected:
        if ':' in tok:
            wanted.add(tok.split(':', 1)[1])
    pool = [q for q in BANK['questions'] if q['t'] in wanted and q['set'] in sets and q['lv'] in levels]
    if not pool:
        flash('Pick at least one topic (and a set and level with questions) before starting the quiz.')
        return redirect(url_for('quiz_setup'))
    chosen = random.sample(pool, max(1, min(requested, len(pool))))
    qs = []
    for q in chosen:
        order = list(range(4))
        random.shuffle(order)
        qs.append(dict(week=q['m'], topic_id=q['t'], topic_label=TOPIC_TITLE[q['t']], sub=q['s'], set=q['set'], level=q['lv'],
                       q=q['q'], options=[q['o'][i] for i in order], answer=order.index(q['a']), ref=q['ref']))
    return render_template('quiz_run.html', questions=qs, pool_size=len(pool), requested_count=requested, selected_topics=selected,
                           backtracking=backtracking, sets=sets, levels=levels,
                           module_titles={m['n']: m['title'] for m in SYL['modules']})


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5017, debug=False)
