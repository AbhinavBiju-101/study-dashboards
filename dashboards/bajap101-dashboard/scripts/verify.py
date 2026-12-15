"""Verification for the BAJAP101 dashboard (Flask test client + data checks).

Run:  python scripts/verify.py        (exit code 1 on any failure)
"""
import collections
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
import app as A  # noqa: E402
from kana_lib import hira_to_kata, kata_to_hira, norm, romanise  # noqa: E402
import build_numbers as BN  # noqa: E402

FAILS = []


def check(cond, msg):
    if not cond:
        FAILS.append(msg)
        print('FAIL:', msg)


c = A.app.test_client()

# ---------- routes ----------
for u in ['/', '/module/1', '/module/2', '/module/3', '/module/4', '/module/5', '/recap', '/quiz']:
    check(c.get(u).status_code == 200, f'route {u} is not 200')
check(c.get('/module/9').status_code == 404, '/module/9 should be 404')

# ---------- anchors: every dashboard link target exists on the notes page of its module ----------
dash = c.get('/').get_data(as_text=True)
syl = json.loads((ROOT / 'data' / 'syllabus.json').read_text(encoding='utf-8'))
BUILT = [m for m in syl['modules'] if m['built']]
PAGES = {m['n']: c.get(f"/module/{m['n']}").get_data(as_text=True) for m in BUILT}
notes = PAGES[1]
MIN = {1: dict(anchors=45, svg=20, mis=30), 2: dict(anchors=36, svg=16, mis=18), 3: dict(anchors=15, svg=14, mis=15), 4: dict(anchors=18, svg=14, mis=14), 5: dict(anchors=15, svg=12, mis=12)}
for m in BUILT:
    pg = PAGES[m['n']]
    ids = re.findall(r'\bid="([^"]+)"', pg)
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    check(not dup, f"M{m['n']}: duplicate ids on notes page: {dup}")
    links = set(re.findall(rf'href="/module/{m["n"]}#([^"]+)"', dash))
    need = sum(1 + len(t['subtopics']) for t in m['topics'])
    check(len(links) >= need, f"M{m['n']}: expected >={need} dashboard anchors, found {len(links)}")
    missing = [l for l in links if l not in ids]
    check(not missing, f"M{m['n']}: dashboard anchors missing on notes page: {missing}")
    check(f"id=\"m{m['n']}-selftest\"" in pg, f"M{m['n']}: self-test checklist missing")
    check('class="topic-sec"' in pg and 'Built without lesson notes' in pg, f"M{m['n']}: page scaffolding missing")
    th = MIN.get(m['n'], {})
    check(pg.count('<svg viewBox') >= th.get('svg', 1), f"M{m['n']}: SVG count {pg.count('<svg viewBox')} < {th.get('svg')}")
    check(pg.count('class="box mis"') >= th.get('mis', 1), f"M{m['n']}: misconception boxes {pg.count('class=\"box mis\"')} < {th.get('mis')}")
    check(len(re.findall(r'<h1[ >]', pg)) == 1, f"M{m['n']}: notes page must have exactly one h1")
    for t in m['topics']:
        check(t['id'] in ids, f"topic id {t['id']} has no heading")
        check(bool(t['summary']), f"topic {t['id']} has no summary")
        for s_ in t['subtopics']:
            check(s_['id'] in ids, f"subtopic id {s_['id']} has no heading")
            check(bool(s_['summary']), f"subtopic {s_['id']} has no summary")
            i = pg.index(f'id="{s_["id"]}"')
            nxt = pg.find('<section class="sub-sec"', i + 10)
            seg = pg[i: nxt if nxt != -1 else len(pg)]
            check('class="box ex"' in seg, f"{s_['id']} has no worked example")
            check('class="box mis"' in seg, f"{s_['id']} has no misconception box")
            check('class="next"' in seg, f"{s_['id']} has no forward link")
            check(f'data-studied="{s_["id"]}"' in seg, f"{s_['id']} has no mark-as-studied")
            check('<svg' in seg or 'class="kgrid' in seg or 'class="wgrid' in seg or '<table' in seg, f"{s_['id']} has no diagram or table")
n_topics = sum(len(m['topics']) for m in BUILT)
check(dash.count('Show subtopics (') == n_topics, f'dashboard should have {n_topics} expandable topics')
check('data-expand="all"' in dash and 'data-expand="none"' in dash, 'expand/collapse all missing')
# module links chain: M1 -> M2, M2 back to M1
check('href="/module/2"' in PAGES[1] and 'href="/module/1"' in PAGES[2], 'module prev/next links missing')
# heading structure for the hub's reader: exactly one h1 on the notes page
check(len(re.findall(r'<h1[ >]', notes)) == 1, 'notes page must have exactly one h1')
# no relative-root links that would break under a URL prefix
pref = A.app.test_client().get('/module/1', base_url='http://localhost/jp').get_data(as_text=True)
check('href="/jp/static/style.css"' in pref and 'src="/jp/static/app.js"' in pref, 'static links ignore the URL prefix')
check(not re.findall(r'(?:href|src)="/(?!jp/)', pref), 'a link ignores the URL prefix (hub mounting would break)')

# ---------- kana: independent check against Unicode character names ----------
KUNREI = {'SI': 'shi', 'TI': 'chi', 'TU': 'tsu', 'HU': 'fu', 'ZI': 'ji', 'DI': 'ji', 'DU': 'zu', 'WO': 'o', 'N': 'n'}
kana = json.loads((ROOT / 'data' / 'kana.json').read_text(encoding='utf-8'))


def uname_romaji(ch):
    n = unicodedata.name(ch)  # e.g. 'HIRAGANA LETTER KA'
    tail = n.split('LETTER ')[1]
    # voiced / semi-voiced letters have their own names (GA, PA, ...)
    return KUNREI.get(tail, tail.lower())


for script, kind in (('hira', 'HIRAGANA'), ('kata', 'KATAKANA')):
    for grp in ('basic', 'voiced'):
        for row in kana[script][grp]:
            for cell in row['cells']:
                if cell:
                    ch = cell['k']
                    check(unicodedata.name(ch).startswith(kind), f'{ch} is not {kind}')
                    check(uname_romaji(ch) == cell['r'], f"{ch}: romaji {cell['r']} != unicode-name {uname_romaji(ch)}")
n_basic = sum(1 for r in kana['hira']['basic'] for x in r['cells'] if x)
check(n_basic == 46, f'expected 46 basic hiragana, got {n_basic}')
n_k = sum(1 for r in kana['kata']['basic'] for x in r['cells'] if x)
check(n_k == 46, f'expected 46 basic katakana, got {n_k}')
n_v = sum(1 for r in kana['hira']['voiced'] for x in r['cells'] if x)
check(n_v == 25, f'expected 25 voiced/semi-voiced, got {n_v}')
n_y = sum(len(r['cells']) for r in kana['hira']['youon'])
check(n_y == 33, f'expected 33 yoon, got {n_y}')
# yoon spot checks, written independently
yo = {c['k']: c['r'] for r in kana['hira']['youon'] for c in r['cells']}
for k, r in {'きゃ': 'kya', 'しゅ': 'shu', 'ちょ': 'cho', 'じゃ': 'ja', 'りょ': 'ryo', 'ぴゅ': 'pyu', 'にゃ': 'nya'}.items():
    check(yo.get(k) == r, f'yoon {k}: {yo.get(k)} != {r}')
# katakana is a faithful mirror of hiragana
for grp in ('basic', 'voiced', 'youon'):
    h = [c['k'] for r in kana['hira'][grp] for c in r['cells'] if c]
    k = [c['k'] for r in kana['kata'][grp] for c in r['cells'] if c]
    check([hira_to_kata(x) for x in h] == k, f'katakana {grp} is not the mirror of hiragana')
    check([kata_to_hira(x) for x in k] == h, f'hiragana {grp} round trip failed')
# every basic hiragana has a word that starts with it (or is the particle / ん word) and the romaji is generated
content = json.loads((ROOT / 'data' / 'content.json').read_text(encoding='utf-8'))
for k, w in content['word_per_kana'].items():
    if w['word'][0] != '(':
        check(w['word'].startswith(k) or (k == 'ん' and w['word'].endswith('ん')), f'word for {k} is {w["word"]}')

# ---------- romaji: golden list written from knowledge, independent of the converter ----------
GOLD = {
    'おはよう ございます': 'ohayō gozaimasu', 'ありがとう ございます': 'arigatō gozaimasu', 'さようなら': 'sayōnara',
    'いって きます': 'itte kimasu', 'いって らっしゃい': 'itte rasshai', 'ただいま': 'tadaima',
    'おかえり なさい': 'okaeri nasai', 'ごちそうさま でした': 'gochisōsama deshita', 'はじめまして': 'hajimemashite',
    'おやすみ なさい': 'oyasumi nasai', 'すみません': 'sumimasen', 'ごめん なさい': 'gomen nasai',
    'どうぞ よろしく おねがい します': 'dōzo yoroshiku onegai shimasu', 'しつれい します': 'shitsurei shimasu',
    'がっこう': 'gakkō', 'きって': 'kitte', 'ざっし': 'zasshi', 'にっぽん': 'nippon', 'ほんや': "hon'ya",
    'きょう': 'kyō', 'しゃしん': 'shashin', 'じゅぎょう': 'jugyō', 'ひゃく': 'hyaku', 'ちゃ': 'cha',
    'コーヒー': 'kōhī', 'タクシー': 'takushī', 'ハンバーガー': 'hanbāgā', 'パーティー': 'pātī', 'スポーツ': 'supōtsu',
    'ミルク': 'miruku', 'ファイル': 'fairu', 'チェック': 'chekku', 'ウェブ': 'webu', 'おばあさん': 'obāsan',
    'えんぴつ': 'enpitsu', 'まっちゃ': 'matcha',
    'おおきい': 'ōkii', 'おいしい': 'oishii', 'おにいさん': 'oniisan', 'おねえさん': 'oneesan', 'きいろ': 'kiiro',
    'ほうれんそう': 'hōrensō', 'おとうさん': 'otōsan', 'いもうと': 'imōto', 'とおい': 'tōi', 'ケーキ': 'kēki',
    'テーブル': 'tēburu', 'ソファ': 'sofa', 'パイナップル': 'painappuru', 'ブロッコリー': 'burokkorī',
}
for kana_s, want in GOLD.items():
    got = romanise(kana_s)
    check(norm(got) == norm(want), f'romaji for {kana_s}: {got} != {want}')
# set phrases with particles, through the same builder the pages use
import build_content as BC  # noqa: E402
for spec, want in {
    'わたし‹は› ミーラ|です。': 'Watashi wa Mīra desu.',
    'ミーラ¦さん‹は› インド¦じん|です。': 'Mīra-san wa Indo-jin desu.',
    'たなか¦さん‹は› がくせい じゃ ありません。': 'Tanaka-san wa gakusei ja arimasen.',
    'ミーラ¦さん‹は› だいがくせい|です|か。': 'Mīra-san wa daigakusei desu ka.',
    'はい、だいがくせい|です。': 'Hai, daigakusei desu.',
    'わたし|の なまえ‹は› ミーラ|です。': 'Watashi no namae wa Mīra desu.',
}.items():
    d, r = BC.phrase(spec)
    check(r == want, f'phrase romaji {spec}: {r} != {want}')
    check('‹' not in d and '|' not in d and '¦' not in d, f'markers leaked into display: {d}')
check(BC.pr('こんにちは')['romaji'] == 'konnichiwa', 'konnichiwa special-case missing')

# ---------- numbers: spot checks written independently ----------
NUM_GOLD = {
    11: 'じゅういち', 14: 'じゅうよん', 17: 'じゅうなな', 19: 'じゅうきゅう', 20: 'にじゅう', 47: 'よんじゅうなな',
    74: 'ななじゅうよん', 99: 'きゅうじゅうきゅう', 100: 'ひゃく', 300: 'さんびゃく', 400: 'よんひゃく', 600: 'ろっぴゃく',
    700: 'ななひゃく', 800: 'はっぴゃく', 900: 'きゅうひゃく', 1000: 'せん', 3000: 'さんぜん', 4000: 'よんせん',
    7000: 'ななせん', 8000: 'はっせん', 9000: 'きゅうせん', 10000: 'いちまん', 100000: 'じゅうまん',
    2468: 'にせんよんひゃくろくじゅうはち', 12345: 'いちまんにせんさんびゃくよんじゅうご',
}
for n, want in NUM_GOLD.items():
    check(BN.reading(n) == want, f'reading({n}) = {BN.reading(n)} != {want}')
KANJI_GOLD = {11: '十一', 20: '二十', 47: '四十七', 100: '百', 300: '三百', 1000: '千', 2468: '二千四百六十八', 10000: '一万'}
for n, want in KANJI_GOLD.items():
    check(BN.kanji_num(n) == want, f'kanji_num({n}) = {BN.kanji_num(n)} != {want}')
AGE_GOLD = {1: 'いっさい', 8: 'はっさい', 10: 'じゅっさい', 18: 'じゅうはっさい', 19: 'じゅうきゅうさい', 20: 'はたち', 21: 'にじゅういっさい'}
for n, want in AGE_GOLD.items():
    check(BN.age(n)['kana'] == want, f'age({n}) = {BN.age(n)["kana"]} != {want}')
check(BN.phone('090-1234-5678')['kana'].split()[:4] == ['ゼロ', 'きゅう', 'ゼロ', 'の'], 'phone number reading wrong')
try:
    BN.reading(11000)
    check(False, 'reading(11000) should refuse (いっせん after 万 not generated)')
except ValueError:
    pass

# ---------- content sanity ----------
check(len(content['kanji']) == 19, 'expected 19 starter kanji')
for k in content['kanji']:
    check(len(k['k']) == 1 and bool(k['on']) and bool(k['kun']), f"kanji {k['k']} incomplete")
check(all(x['romaji'] for x in content['greet_daily'] + content['greet_home'] + content['greet_meet']), 'greeting without romaji')

# ---------- notes page content checks (Module 1 extras) ----------
for needle in ['class="kgrid', 'class="box def"', 'data-studied="m1-intro-glance"']:
    check(needle in notes, f'notes page missing {needle}')

# ---------- Module 2 data checks ----------
c2 = json.loads((ROOT / 'data' / 'content2.json').read_text(encoding='utf-8'))
PEOPLE_GOLD = {1: 'ひとり', 2: 'ふたり', 3: 'さんにん', 4: 'よにん', 5: 'ごにん', 6: 'ろくにん', 7: 'ななにん', 8: 'はちにん', 9: 'きゅうにん', 10: 'じゅうにん'}
check([p['n'] for p in c2['people']] == list(range(1, 11)), 'people counter should cover 1-10')
for p in c2['people']:
    check(p['kana'] == PEOPLE_GOLD[p['n']], f"people {p['n']}: {p['kana']} != {PEOPLE_GOLD[p['n']]}")
check(c2['people'][6]['alt'] == 'しちにん', 'seven people alternative reading missing')
TC_GOLD = ['ひとつ', 'ふたつ', 'みっつ', 'よっつ', 'いつつ', 'むっつ', 'ななつ', 'やっつ', 'ここのつ', 'とお']
check([t['kana'] for t in c2['thing_count']] == TC_GOLD, 'thing counter readings wrong')
for sec in ('veg', 'fruit'):
    check(all(0x30A0 <= ord(w['kana'][0]) <= 0x30FF for w in c2[sec]['loan']), f'{sec}: non-katakana word in loan bin')
    check(all(not (0x30A0 <= ord(w['kana'][0]) <= 0x30FF) for w in c2[sec]['native']), f'{sec}: katakana word in native bin')
check(len(c2['veg']['native']) + len(c2['veg']['loan']) == 23, 'vegetable count changed (update syllabus summary)')
check(len(c2['fruit']['native']) + len(c2['fruit']['loan']) == 19, 'fruit count changed (update syllabus summary)')
for f in c2['family']:
    check(bool(f['own']) and bool(f['other']), f"family pair incomplete: {f}")
fam = {f['en']: f for f in c2['family']}
check(fam['father']['own'] == 'ちち' and fam['father']['other'] == 'おとうさん', 'father pair wrong')
check(fam['mother']['own'] == 'はは' and fam['mother']['other'] == 'おかあさん', 'mother pair wrong')
check(fam['older sister']['other_r'] == 'oneesan', 'older sister romaji wrong')
check(len(c2['kanji2']) == 12 and all(len(k['k']) == 1 and k['strokes'] > 0 for k in c2['kanji2']), 'M2 kanji list incomplete')
M2_GOLD = {'ねこ': 'neko', 'れいぞうこ': 'reizōko', 'でんしレンジ': 'denshirenji', 'おじゃまします': 'ojamashimasu',
           'ありません': 'arimasen', 'いません': 'imasen', 'ひとり': 'hitori', 'ふたり': 'futari', 'きゅうり': 'kyūri',
           'とうもろこし': 'tōmorokoshi', 'じゃがいも': 'jagaimo', 'さつまいも': 'satsumaimo', 'しんしつ': 'shinshitsu'}
for k, want in M2_GOLD.items():
    check(norm(romanise(k)) == norm(want), f'romaji for {k}: {romanise(k)} != {want}')
for sec in ('food_sentences', 'family_sentences', 'family_dialogue', 'exist_sentences', 'visit_dialogue', 'health_sentences', 'model_home'):
    for x in c2[sec]:
        check(x['kana'] and x['romaji'] and x['en'], f'{sec}: incomplete row {x}')
        check(not re.search('[‹›|¦]', x['kana'] + x['romaji']), f'{sec}: markers leaked in {x["kana"]}')
for x in c2['exist_sentences']:
    if 'います' in x['kana'] or 'いません' in x['kana']:
        check(x['label'] in ('Person', 'Animal', 'Negative (living)', 'Topic form'), f'います used for {x["kana"]}')
check(c2['food_sentences'][0]['romaji'] == 'Watashi wa ringo ga suki desu.', 'food sentence romaji wrong')
check(c2['visit_dialogue'][1]['romaji'] == 'Ojamashimasu.', 'visit dialogue romaji wrong')

# ---------- Module 3 data checks ----------
c3 = json.loads((ROOT / 'data' / 'content3.json').read_text(encoding='utf-8'))
I_GOLD = {'おいしい': ['おいしいです', 'おいしくないです', 'おいしかったです', 'おいしくなかったです'],
          'いい': ['いいです', 'よくないです', 'よかったです', 'よくなかったです'],
          'おおきい': ['おおきいです', 'おおきくないです', 'おおきかったです', 'おおきくなかったです']}
NA_GOLD = {'しずか': ['しずかです', 'しずかじゃ ありません', 'しずかでした', 'しずかじゃ ありませんでした'],
           'きれい': ['きれいです', 'きれいじゃ ありません', 'きれいでした', 'きれいじゃ ありませんでした']}
for tbl, gold in ((c3['adj_i'], I_GOLD), (c3['adj_na'], NA_GOLD)):
    for row in tbl:
        if row['a'] in gold:
            check([f['kana'] for f in row['forms']] == gold[row['a']], f"forms of {row['a']} wrong")
check({r['a'] for r in c3['adj_na']} >= {'きれい', 'きらい', 'すき'}, 'な-adjective lookalikes missing')
check(not any(r['a'] in ('きれい', 'きらい') for r in c3['adj_i']), 'きれい/きらい must not be い-adjectives')
check([f['romaji'] for f in c3['adj_i'][0]['forms']] == ['oishii desu', 'oishikunai desu', 'oishikatta desu', 'oishikunakatta desu'], 'oishii romaji wrong')
check([f['romaji'] for f in c3['adj_na'][2]['forms']][-1] == 'kirei ja arimasen deshita' or c3['adj_na'][2]['a'] != 'きれい', 'na romaji wrong')
YEN_GOLD = {150: 'ひゃくごじゅうえん', 300: 'さんびゃくえん', 450: 'よんひゃくごじゅうえん', 600: 'ろっぴゃくえん', 800: 'はっぴゃくえん',
            900: 'きゅうひゃくえん', 1500: 'せんごひゃくえん', 400: 'よんひゃくえん'}
for m in c3['menu']:
    check(m['price_kana'] == YEN_GOLD[m['price']], f"price {m['price']}: {m['price_kana']}")
check(c3['receipt']['total'] == 1700 and c3['receipt']['total_kana'] == 'せんななひゃくえん', 'receipt total wrong')
check(c3['dialogue'][-1]['kana'] == 'せんななひゃくえんです。', 'dialogue total not generated from price')
check(not any('{' in x['kana'] for x in c3['price_sentences'] + c3['dialogue']), 'price token leaked')
check([v['forms'][0]['kana'] for v in c3['verbs']] == ['たべます', 'のみます'], 'verb forms wrong')
check(c3['verbs'][0]['forms'][3]['kana'] == 'たべませんでした', 'verb past negative wrong')
col = {c['noun']: c['adj'] for c in c3['colors']}
check(col['あか'] == 'あかい' and col['みどり'] == '' and col['ピンク'] == '', 'colour i-forms wrong')
check(c3['color_sentences'][0]['romaji'] == 'Ringo wa akai desu.', 'colour sentence romaji wrong')
check(len(c3['dishes']) == 27, 'dish count changed (update notes text)')
for sec in ('i_sentences', 'na_sentences', 'taste_sentences', 'verb_sentences', 'order_frames', 'price_sentences', 'dialogue', 'enter'):
    for x in c3[sec]:
        check(x['kana'] and x['romaji'] and x['en'] and not re.search('[‹›|¦]', x['kana'] + x['romaji']), f'{sec}: bad row {x["kana"]}')

# ---------- Module 4 data checks ----------
c4 = json.loads((ROOT / 'data' / 'content4.json').read_text(encoding='utf-8'))
HOUR_G = {1: 'いちじ', 2: 'にじ', 3: 'さんじ', 4: 'よじ', 5: 'ごじ', 6: 'ろくじ', 7: 'しちじ', 8: 'はちじ', 9: 'くじ', 10: 'じゅうじ', 11: 'じゅういちじ', 12: 'じゅうにじ'}
for h in c4['hours']:
    check(h['kana'] == HOUR_G[h['n']], f"hour {h['n']}: {h['kana']}")
MIN_G = {1: 'いっぷん', 2: 'にふん', 3: 'さんぷん', 4: 'よんぷん', 5: 'ごふん', 6: 'ろっぷん', 7: 'ななふん', 8: 'はっぷん', 9: 'きゅうふん',
         10: 'じゅっぷん', 15: 'じゅうごふん', 20: 'にじゅっぷん', 25: 'にじゅうごふん', 30: 'さんじゅっぷん', 40: 'よんじゅっぷん',
         45: 'よんじゅうごふん', 50: 'ごじゅっぷん'}
for m in c4['minutes']:
    check(m['kana'] == MIN_G[m['n']], f"minute {m['n']}: {m['kana']}")
CLK_G = ['よじ', 'しちじ', 'くじ', 'よじはん', 'はちじ じゅうごふん', 'さんじ ごふん', 'ろくじ じゅっぷん', 'じゅうにじ よんじゅうごふん', 'ごぜん しちじはん', 'ごご ろくじ にじゅっぷん']
check([c['kana'] for c in c4['clocks']] == CLK_G, 'clock readings wrong')
check(c4['clocks'][4]['romaji'] == 'hachiji jūgofun' and c4['clocks'][6]['romaji'] == 'rokuji juppun', 'clock romaji wrong')
DAY_G = ['ついたち', 'ふつか', 'みっか', 'よっか', 'いつか', 'むいか', 'なのか', 'ようか', 'ここのか', 'とおか', 'じゅういちにち', 'じゅうににち', 'じゅうさんにち',
         'じゅうよっか', 'じゅうごにち', 'じゅうろくにち', 'じゅうしちにち', 'じゅうはちにち', 'じゅうくにち', 'はつか', 'にじゅういちにち', 'にじゅうににち',
         'にじゅうさんにち', 'にじゅうよっか', 'にじゅうごにち', 'にじゅうろくにち', 'にじゅうしちにち', 'にじゅうはちにち', 'にじゅうくにち', 'さんじゅうにち', 'さんじゅういちにち']
check([d['kana'] for d in c4['days']] == DAY_G, 'days of the month wrong')
check(sum(1 for d in c4['days'] if d['special']) == 13, 'irregular day count should be 13 (1-10, 14, 20, 24)')
MON_G = ['いちがつ', 'にがつ', 'さんがつ', 'しがつ', 'ごがつ', 'ろくがつ', 'しちがつ', 'はちがつ', 'くがつ', 'じゅうがつ', 'じゅういちがつ', 'じゅうにがつ']
check([m['kana'] for m in c4['months']] == MON_G, 'months wrong')
YEAR_G = {2000: 'にせんねん', 2004: 'にせんよねん', 2007: 'にせんななねん', 2024: 'にせんにじゅうよねん', 2026: 'にせんにじゅうろくねん', 2029: 'にせんにじゅうきゅうねん'}
for y in c4['years']:
    if y['n'] in YEAR_G:
        check(y['kana'] == YEAR_G[y['n']], f"year {y['n']}: {y['kana']}")
check([d['kana'] for d in c4['weekdays']] == ['にちようび', 'げつようび', 'かようび', 'すいようび', 'もくようび', 'きんようび', 'どようび'], 'weekdays wrong')
check([d['kanji'][0] for d in c4['weekdays']] == list('日月火水木金土'), 'weekday kanji wrong')
for v in c4['verbs']:
    f = [x['kana'] for x in v['forms']]
    stem = v['masu'][:-2]
    check(f == [stem + 'ます', stem + 'ません', stem + 'ました', stem + 'ませんでした'], f"verb forms {v['masu']}")
check(c4['routine'][0]['time'] == 'ごぜん ろくじはん' and c4['routine'][-1]['time'] == 'ごご じゅうじ はん'.replace('じゅうじ はん', 'じゅうじはん'), 'routine times wrong')
for sec in ('time_sentences', 'date_sentences', 'verb_sentences', 'freq_sentences', 'schedule_sentences', 'routine_dialogue', 'invite', 'dialogue_yes', 'dialogue_no'):
    for x in c4[sec]:
        check(x['kana'] and x['romaji'] and x['en'] and not re.search('[‹›|¦]', x['kana'] + x['romaji']), f'{sec}: bad row {x["kana"]}')
check(c4['dialogue_yes'][0]['romaji'].startswith('Tanaka-san,'), 'name hyphen missing')

# ---------- Module 5 data checks ----------
c5 = json.loads((ROOT / 'data' / 'content5.json').read_text(encoding='utf-8'))
KSD_G = [['これ', 'それ', 'あれ', 'どれ'], ['この', 'その', 'あの', 'どの'], ['ここ', 'そこ', 'あそこ', 'どこ'],
         ['こちら', 'そちら', 'あちら', 'どちら'], ['こんな', 'そんな', 'あんな', 'どんな']]
check([[f['kana'] for f in r['forms']] for r in c5['kosoado']] == KSD_G, 'こ・そ・あ・ど grid wrong')
check([f['romaji'] for f in c5['kosoado'][0]['forms']] == ['kore', 'sore', 'are', 'dore'], 'kore/sore/are/dore romaji wrong')
check([f['romaji'] for f in c5['kosoado'][2]['forms']] == ['koko', 'soko', 'asoko', 'doko'], 'place romaji wrong')
cats = {q['cat'] for q in c5['qwords']}
check(cats == {'person', 'thing', 'choice', 'place', 'time', 'number', 'reason', 'manner'}, f'question categories wrong: {cats}')
check({c['cat'] for c in c5['categories']} == cats, 'category cards and question words disagree')
for q in c5['qwords']:
    check(q['romaji'] and q['ex'] and q['ex_r'], f"question word row incomplete: {q['kana']}")
    first = q['kana'].split(' / ')[0]
    check(first.startswith(('な', 'ど', 'い', 'だ')), f"unexpected question word {first}")
PAIR_Q = {p['q'] for p in c5['pairs']}
for pr_ in c5['pairs']:
    check(pr_['new'] in pr_['q'], f"pair question lacks {pr_['new']}")
    check(pr_['q'].endswith('か。'), 'question must end in か。')
    check(pr_['old'].replace(' ', '') in pr_['s'].replace(' ', ''), f"statement lacks {pr_['old']}")
for sec in ('pronoun_sentences', 'noun_sentences', 'place_sentences', 'possess_sentences', 'nan_sentences', 'intro_sentences', 'describe_sentences', 'dialogue_photo', 'dialogue_lost'):
    for x in c5[sec]:
        check(x['kana'] and x['romaji'] and x['en'] and not re.search('[‹›|¦]', x['kana'] + x['romaji']), f'{sec}: bad row {x["kana"]}')
check(c5['pronoun_sentences'][0]['romaji'] == 'Kore wa hon desu.', 'pronoun sentence romaji wrong')
check(c5['dialogue_photo'][-1]['romaji'] == 'Nijūhassai desu.', 'age 28 romaji wrong (ni-jū-hassai)')
check(any(x['romaji'].startswith('Kochira wa Tanaka-san desu') for x in c5['intro_sentences']), 'Tanaka-san romaji wrong')
for x in c5['noun_sentences']:
    check(not x['kana'].startswith(('これ ', 'それ ', 'あれ ')), 'pronoun before noun in noun_sentences')
for x in c5['pronoun_sentences']:
    check(not re.match('^(この|その|あの|どの)', x['kana']), 'adnominal in pronoun_sentences')

print()


# ---------- question bank ----------
import collections as _co
bank = json.loads((ROOT / 'data' / 'questions.json').read_text(encoding='utf-8'))
subs = [s['id'] for m in syl['modules'] for t in m['topics'] for s in t['subtopics']]
cnt = _co.Counter((q['set'], q['s']) for q in bank['questions'])
for sid in subs:
    for st in (1, 2):
        check(cnt[(st, sid)] >= 5, f'bank: {sid} set {st} has {cnt[(st, sid)]} questions')
for q in bank['questions']:
    check(len(q['o']) == 4 and len(set(q['o'])) == 4 and 0 <= q['a'] < 4, f"bank: bad options {q['q'][:40]}")
for sid in subs:
    s1 = {q['q'] for q in bank['questions'] if q['set'] == 1 and q['s'] == sid}
    s2 = {q['q'] for q in bank['questions'] if q['set'] == 2 and q['s'] == sid}
    check(not (s1 & s2), f'bank: {sid} shares a stem between sets')
qp = c.get('/quiz').get_data(as_text=True)
check(qp.count('class="topic-check"') == 25 and qp.count('class="week-check"') == 5, 'quiz builder: need 5 module and 25 topic checkboxes')
r = c.post('/quiz/start', data={'topics': ['1:m1-hira', '2:m2-food'], 'count': '8', 'sets': ['2'], 'levels': ['Apply', 'Create'], 'backtracking': 'on'})
check(r.status_code == 200 and 'const QUESTIONS' in r.get_data(as_text=True), 'quiz start failed')
check(c.post('/quiz/start', data={'count': '5'}).status_code == 302, 'empty selection should redirect')
print('bank:', len(bank['questions']), 'questions')

print('ALL CHECKS PASSED' if not FAILS else f'{len(FAILS)} FAILURE(S)')
sys.exit(1 if FAILS else 0)
