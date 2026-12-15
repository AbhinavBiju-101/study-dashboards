"""Hand-written content specs. Romaji is NOT typed here: build_content.py generates it from the
kana, and verify.py checks a golden list of phrases against independent expectations.

In phrase strings, a particle that is written は / へ / を but pronounced wa / e / o is wrapped
in ‹ › so the romaniser can treat it correctly, e.g. 'わたし‹は› ミーラ|です。'.
"""

# one example word per basic hiragana: (kana, english)
WORD_PER_KANA = {
    'あ': ('あさ', 'morning'), 'い': ('いぬ', 'dog'), 'う': ('うみ', 'sea'), 'え': ('えき', 'station'), 'お': ('おと', 'sound'),
    'か': ('かさ', 'umbrella'), 'き': ('き', 'tree'), 'く': ('くつ', 'shoes'), 'け': ('けさ', 'this morning'), 'こ': ('こえ', 'voice'),
    'さ': ('さかな', 'fish'), 'し': ('しろ', 'white; castle'), 'す': ('すし', 'sushi'), 'せ': ('せかい', 'world'), 'そ': ('そら', 'sky'),
    'た': ('たまご', 'egg'), 'ち': ('ちず', 'map'), 'つ': ('つくえ', 'desk'), 'て': ('てがみ', 'letter'), 'と': ('とり', 'bird'),
    'な': ('なつ', 'summer'), 'に': ('にく', 'meat'), 'ぬ': ('ぬの', 'cloth'), 'ね': ('ねこ', 'cat'), 'の': ('のり', 'seaweed (nori)'),
    'は': ('はな', 'flower'), 'ひ': ('ひと', 'person'), 'ふ': ('ふゆ', 'winter'), 'へ': ('へや', 'room'), 'ほ': ('ほし', 'star'),
    'ま': ('まど', 'window'), 'み': ('みず', 'water'), 'む': ('むし', 'insect'), 'め': ('めがね', 'glasses'), 'も': ('もり', 'forest'),
    'や': ('やま', 'mountain'), 'ゆ': ('ゆき', 'snow'), 'よ': ('よる', 'night'),
    'ら': ('らいおん', 'lion'), 'り': ('りんご', 'apple'), 'る': ('るす', 'being away from home'), 'れ': ('れきし', 'history'), 'ろ': ('ろく', 'six'),
    'わ': ('わたし', 'I; me'), 'を': ('(particle)', 'marks the object of a verb'), 'ん': ('ほん', 'book'),
}

# reading-practice words, grouped by what is being practised: (heading, hint, [(kana, english)])
HIRA_PRACTICE = [
    ('Plain vowel and consonant+vowel words', 'Read left to right; every character is one beat.',
     [('あお', 'blue'), ('いえ', 'house'), ('うえ', 'above'), ('かき', 'persimmon; oyster'), ('くも', 'cloud'),
      ('さけ', 'sake; salmon'), ('たこ', 'octopus'), ('ねこ', 'cat'), ('はは', 'my mother'), ('ふね', 'ship'),
      ('まめ', 'bean'), ('みみ', 'ear'), ('やすみ', 'holiday; rest'), ('りす', 'squirrel'), ('わに', 'crocodile')]),
    ('Voiced and p-sounds', 'Mind the two dots and the circle.',
     [('かぎ', 'key'), ('かぞく', 'family'), ('ひげ', 'beard'), ('かばん', 'bag'),
      ('とだな', 'cupboard'), ('えんぴつ', 'pencil'), ('ぺんぎん', 'penguin'), ('ぶどう', 'grapes'), ('かぜ', 'wind; a cold')]),
    ('Contracted sounds', 'A small や・ゆ・よ joins the character before it into one beat.',
     [('きょう', 'today'), ('しゃしん', 'photograph'), ('おちゃ', 'tea'), ('ちょうちょう', 'butterfly'), ('びょういん', 'hospital'),
      ('りょこう', 'travel'), ('じゅぎょう', 'class; lesson'), ('ひゃく', 'hundred'), ('しゅくだい', 'homework')]),
    ('Small っ, ん and long vowels', 'Pause for っ; hold the vowel for the long ones.',
     [('きって', 'postage stamp'), ('ざっし', 'magazine'), ('がっこう', 'school'), ('にっぽん', 'Japan (formal)'),
      ('おかあさん', 'mother'), ('おにいさん', 'older brother'), ('ゆうびん', 'mail'), ('せんせい', 'teacher'),
      ('とうきょう', 'Tokyo'), ('おおきい', 'big')]),
]

LOANWORDS = [
    ('Drinks and food', [('コーヒー', 'coffee'), ('ジュース', 'juice'), ('ミルク', 'milk'), ('パン', 'bread'), ('ケーキ', 'cake'),
                         ('ハンバーガー', 'hamburger'), ('アイスクリーム', 'ice cream'), ('レストラン', 'restaurant')]),
    ('Places and transport', [('ホテル', 'hotel'), ('トイレ', 'toilet'), ('バス', 'bus'), ('タクシー', 'taxi'), ('エレベーター', 'elevator'),
                              ('コンビニ', 'convenience store'), ('デパート', 'department store')]),
    ('Things around you', [('テレビ', 'television'), ('カメラ', 'camera'), ('パソコン', 'personal computer'), ('スマホ', 'smartphone'),
                           ('ノート', 'notebook'), ('ペン', 'pen'), ('テスト', 'test'), ('ニュース', 'news')]),
    ('Countries and names', [('インド', 'India'), ('アメリカ', 'America'), ('イギリス', 'Britain'), ('ドイツ', 'Germany'),
                             ('フランス', 'France'), ('カナダ', 'Canada'), ('ネパール', 'Nepal'), ('ミーラ', 'Meera (a name)')]),
]
EXT_WORDS = {  # katakana-only combinations with a loanword each
    'ファ': ('ファイル', 'file'), 'フィ': ('フィルム', 'film'), 'フェ': ('カフェ', 'café'), 'フォ': ('フォーク', 'fork'),
    'ティ': ('パーティー', 'party'), 'ディ': ('ディナー', 'dinner'),
    'ウィ': ('ウィンドウ', 'window (screen)'), 'ウェ': ('ウェブ', 'web'), 'ウォ': ('ウォーター', 'water'),
    'シェ': ('シェフ', 'chef'), 'ジェ': ('ジェット', 'jet'), 'チェ': ('チェック', 'check'),
}

# starter kanji: (kanji, strokes, on, kun, meaning, [(word, kana, english)])
KANJI = [
    ('日', 4, 'ニチ・ジツ', 'ひ・か', 'sun; day', [('日本', 'にほん', 'Japan'), ('日曜日', 'にちようび', 'Sunday')]),
    ('月', 4, 'ゲツ・ガツ', 'つき', 'moon; month', [('月曜日', 'げつようび', 'Monday'), ('一月', 'いちがつ', 'January')]),
    ('火', 4, 'カ', 'ひ', 'fire', [('火曜日', 'かようび', 'Tuesday')]),
    ('水', 4, 'スイ', 'みず', 'water', [('水曜日', 'すいようび', 'Wednesday'), ('水', 'みず', 'water')]),
    ('木', 4, 'モク・ボク', 'き', 'tree; wood', [('木曜日', 'もくようび', 'Thursday'), ('木', 'き', 'tree')]),
    ('金', 8, 'キン・コン', 'かね', 'gold; money', [('金曜日', 'きんようび', 'Friday'), ('お金', 'おかね', 'money')]),
    ('土', 3, 'ド・ト', 'つち', 'earth; soil', [('土曜日', 'どようび', 'Saturday')]),
    ('山', 3, 'サン', 'やま', 'mountain', [('山', 'やま', 'mountain'), ('富士山', 'ふじさん', 'Mt Fuji')]),
    ('川', 3, 'セン', 'かわ', 'river', [('川', 'かわ', 'river')]),
    ('人', 2, 'ジン・ニン', 'ひと', 'person', [('人', 'ひと', 'person'), ('日本人', 'にほんじん', 'Japanese person')]),
    ('口', 3, 'コウ・ク', 'くち', 'mouth; opening', [('口', 'くち', 'mouth'), ('入口', 'いりぐち', 'entrance')]),
    ('大', 3, 'ダイ・タイ', 'おお(きい)', 'big', [('大学', 'だいがく', 'university'), ('大きい', 'おおきい', 'big')]),
    ('小', 3, 'ショウ', 'ちい(さい)・こ', 'small', [('小さい', 'ちいさい', 'small'), ('小学生', 'しょうがくせい', 'elementary pupil')]),
    ('学', 8, 'ガク', 'まな(ぶ)', 'study; learning', [('学生', 'がくせい', 'student'), ('大学', 'だいがく', 'university')]),
    ('生', 5, 'セイ・ショウ', 'い(きる)・う(まれる)・なま', 'life; birth; raw', [('先生', 'せんせい', 'teacher'), ('学生', 'がくせい', 'student')]),
    ('先', 6, 'セン', 'さき', 'previous; ahead', [('先生', 'せんせい', 'teacher'), ('先月', 'せんげつ', 'last month')]),
    ('本', 5, 'ホン', 'もと', 'book; origin', [('本', 'ほん', 'book'), ('日本', 'にほん', 'Japan')]),
    ('私', 7, 'シ', 'わたし・わたくし', 'I; private', [('私', 'わたし', 'I')]),
    ('名', 6, 'メイ・ミョウ', 'な', 'name', [('名前', 'なまえ', 'name'), ('名刺', 'めいし', 'business card')]),
]

# greetings: (kana, english, when / note)
GREET_DAILY = [
    ('おはよう ございます', 'Good morning', 'Until roughly mid-morning. Between friends and family: おはよう.'),
    ('こんにちは', 'Hello; good afternoon', 'Daytime. Not normally said to family members at home.'),
    ('こんばんは', 'Good evening', 'From dusk onwards.'),
    ('おやすみ なさい', 'Good night', 'Said when going to bed or parting late at night. Casual: おやすみ.'),
    ('さようなら', 'Goodbye', 'A fairly final goodbye (end of class, a long parting). Everyday: じゃあ、また / また あした.'),
    ('また あした', 'See you tomorrow', 'Used between classmates and colleagues who will meet the next day.'),
]
GREET_HOME = [
    ('いって きます', 'I\'m off (and I\'ll be back)', 'Said by the person leaving home, school or the office.'),
    ('いって らっしゃい', 'Go and come back safely', 'The reply from the person staying.'),
    ('ただいま', 'I\'m home', 'Said on returning home.'),
    ('おかえり なさい', 'Welcome back', 'The reply from the person at home.'),
    ('いただきます', 'Thank you for the food (before eating)', 'Said before every meal, with hands together.'),
    ('ごちそうさま でした', 'Thank you for the meal (after eating)', 'Said when finished; also thanks the host or cook.'),
]
GREET_MEET = [
    ('はじめまして', 'How do you do? (first meeting)', 'Only the first time you meet someone.'),
    ('どうぞ よろしく おねがいします', 'Pleased to meet you; please look after me', 'Closes a self-introduction.'),
    ('ありがとう ございます', 'Thank you', 'Polite. Casual: ありがとう.'),
    ('どういたしまして', 'You\'re welcome', 'Reply to thanks.'),
    ('すみません', 'Excuse me; sorry; thank you for the trouble', 'Getting attention, light apology, or gratitude for effort.'),
    ('ごめん なさい', 'I\'m sorry', 'A heartfelt apology. Casual: ごめん.'),
    ('おねがい します', 'Please (asking for something)', 'Said with the thing you want: コーヒー、おねがいします.'),
    ('どうぞ', 'Please; go ahead; here you are', 'Offering or inviting.'),
    ('はい / いいえ', 'Yes / No', 'はい also means "I\'m listening".'),
    ('おげんき ですか', 'How are you?', 'Reply: はい、げんき です.'),
]
REGISTER_PAIRS = [  # (casual, polite, to whom / note)
    ('おはよう', 'おはよう ございます', 'Casual to family, close friends and younger people; polite to teachers, seniors, strangers.'),
    ('ありがとう', 'ありがとう ございます', 'Add ございます whenever you would use さん or せんせい for the person.'),
    ('ごめん', 'ごめん なさい / すみません', 'すみません is the safe all-round choice.'),
    ('じゃあ、また', 'さようなら / しつれい します', 'しつれい します is used when leaving a formal setting.'),
    ('おやすみ', 'おやすみ なさい', 'Same rule: adding なさい makes it polite.'),
    ('うん / ううん', 'はい / いいえ', 'うん = yes, ううん = no, among friends only.'),
]

# self-introduction material
COUNTRIES = [  # country, nationality (country + じん), english
    ('インド', 'インドじん', 'India'), ('にほん', 'にほんじん', 'Japan'), ('アメリカ', 'アメリカじん', 'America'),
    ('イギリス', 'イギリスじん', 'Britain'), ('ネパール', 'ネパールじん', 'Nepal'), ('ちゅうごく', 'ちゅうごくじん', 'China'),
    ('かんこく', 'かんこくじん', 'South Korea'), ('ドイツ', 'ドイツじん', 'Germany'),
]
STATUS = [('だいがくせい', 'university student'), ('がくせい', 'student'), ('せんせい', 'teacher'),
          ('かいしゃいん', 'company employee'), ('エンジニア', 'engineer')]
PATTERN_EXAMPLES = [  # (label, kana, english)
    ('Statement', 'わたし‹は› ミーラ|です。', 'I am Meera.'),
    ('Statement', 'ミーラ¦さん‹は› インド¦じん|です。', 'Meera is Indian.'),
    ('Negative', 'たなか¦さん‹は› がくせい じゃ ありません。', 'Mr/Ms Tanaka is not a student.'),
    ('Question', 'ミーラ¦さん‹は› だいがくせい|です|か。', 'Is Meera a university student?'),
    ('Yes answer', 'はい、だいがくせい|です。', 'Yes, (she) is a university student.'),
    ('No answer', 'いいえ、だいがくせい じゃ ありません。', 'No, (she) is not a university student.'),
    ('Also', 'わたし|も だいがくせい|です。', 'I am a university student too.'),
    ('Possession', 'わたし|の なまえ‹は› ミーラ|です。', 'My name is Meera.'),
]
MODEL_INTRO = [
    ('はじめまして。', 'How do you do?'),
    ('わたし‹は› ミーラ|です。', 'I am Meera.'),
    ('インド¦じん|です。', 'I am Indian.'),
    ('だいがくせい|です。', 'I am a university student.'),
    ('じゅうきゅう¦さい|です。', 'I am nineteen.'),
    ('どうぞ よろしく おねがいします。', 'Pleased to meet you.'),
]
DIALOGUE = [
    ('A', 'はじめまして。わたし‹は› ミーラ|です。インド¦じん|です。どうぞ よろしく おねがいします。', 'How do you do? I am Meera. I am Indian. Pleased to meet you.'),
    ('B', 'はじめまして。たなか|です。にほん¦じん|です。せんせい|です。どうぞ よろしく おねがいします。', 'How do you do? I am Tanaka. I am Japanese. I am a teacher. Pleased to meet you.'),
    ('A', 'たなか¦さん‹は› にほん¦じん|です|か。', 'Ms/Mr Tanaka, are you Japanese?'),
    ('B', 'はい、にほん¦じん|です。', 'Yes, I am Japanese.'),
    ('A', 'たなか¦さん‹は› だいがくせい|です|か。', 'Are you a university student?'),
    ('B', 'いいえ、だいがくせい じゃ ありません。せんせい|です。', 'No, I am not a student. I am a teacher.'),
]

# etiquette words: (kana, english)
ETIQUETTE_WORDS = [
    ('おじぎ', 'bow'), ('あくしゅ', 'handshake'), ('めいし', 'business card'), ('げんかん', 'entrance hall (shoe area)'),
    ('くつ', 'shoes'), ('スリッパ', 'slippers'), ('はし', 'chopsticks'), ('どうぞ', 'please; go ahead'),
    ('おじゃま します', 'excuse me for intruding (entering a home)'), ('しつれい します', 'excuse me (entering / leaving a formal room)'),
    ('いただきます', 'before eating'), ('ごちそうさま でした', 'after eating'),
]
