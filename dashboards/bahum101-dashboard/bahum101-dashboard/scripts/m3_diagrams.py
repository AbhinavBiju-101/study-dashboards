"""Module 3 diagrams. build(g) is called by make_svgs_m3.py."""


def build(g):
    # ---------------- Topic 1: meaning, nature, significance ----------------
    g.hub("const_functions", ["A", "Constitution"], [
        ("Creates institutions", ["Parliament, executive, courts"]),
        ("Divides power", ["Union and states; three organs"]),
        ("Limits power", ["Rules the government must follow"]),
        ("Protects rights", ["Guarantees to every person"]),
        ("States values", ["Justice, liberty, equality, fraternity"]),
        ("Gives legitimacy", ["Authority rests on an agreed text"]),
    ], h=480, rx=290, ry=165, bw=190, title="Six jobs a constitution does")

    g.table_svg("const_kinds", ["Pair", "Meaning", "India"], [
        ["Written / unwritten", "One main document, or custom and many sources", "Written (with conventions around it)"],
        ["Rigid / flexible", "Hard or easy to amend", "Mixed: some parts by simple majority, some need states"],
        ["Federal / unitary", "Power shared, or held by one centre", "Federal in form with a strong centre"],
        ["Parliamentary / presidential", "Executive answerable to legislature, or separately elected", "Parliamentary"],
        ["Republic / monarchy", "Head of state elected or hereditary", "Republic"],
    ], [170, 300, 270], title="Five ways to classify a constitution")

    g.cards("const_nature", [
        ("Written and detailed", ["Hundreds of articles and many schedules"]),
        ("Supreme law", ["Every law and act must conform to it"]),
        ("Partly rigid, partly flexible", ["Amendment rules vary by subject"]),
        ("Adopted by the people", ["'We, the people of India' in the Preamble"]),
        ("Living document", ["Amended and interpreted through the years"]),
        ("Federal with a strong centre", ["Emergency and residuary powers favour the Union"]),
    ], cols=3, title="Six marks of the Indian Constitution's nature")

    g.chain("const_significance", [
        ("Before", ["Rulers decide; subjects obey; rules change with the ruler"]),
        ("Constitution adopted", ["Rules are written and common to all"]),
        ("After", ["Government must act within limits; citizens can go to court"]),
    ], title="Why a constitution matters", note="The change is from rule by persons to rule by agreed rules.")

    g.cards("const_rule_law", [
        ("Rule of law", ["No one is above the law; arrest and punishment only by law"]),
        ("Separation of powers", ["Legislature, executive and judiciary check each other"]),
        ("Limited government", ["Powers are given by the Constitution and bounded by it"]),
        ("Judicial review", ["Courts can strike down laws that break the Constitution"]),
    ], cols=2, title="Four pillars of constitutionalism")

    g.table_svg("const_structure", ["Part", "Articles", "Subject"], [
        ["I", "1-4", "The Union and its territory"],
        ["II", "5-11", "Citizenship"],
        ["III", "12-35", "Fundamental Rights"],
        ["IV", "36-51", "Directive Principles of State Policy"],
        ["IV-A", "51A", "Fundamental Duties"],
        ["V", "52-151", "The Union: President, Parliament, Supreme Court, CAG"],
        ["VI", "152-237", "The States: Governor, legislature, High Courts"],
        ["IX / IX-A", "243-243ZG", "Panchayats and Municipalities"],
        ["XI-XII", "245-300A", "Centre-state relations; finance, property"],
        ["XV", "324-329", "Elections"],
        ["XVIII", "352-360", "Emergency provisions"],
        ["XX", "368", "Amendment of the Constitution"],
    ], [110, 160, 470], title="A map of the main parts (selected)")

    g.chain("const_reading", [
        ("Part III", ["Fundamental Rights"]),
        ("Article 19", ["Protection of certain rights"]),
        ("Clause (1)", ["Lists freedoms"]),
        ("Sub-clause (a)", ["Freedom of speech and expression"]),
        ("Clause (2)", ["Reasonable restrictions"]),
    ], title="How to read a citation: Article 19(1)(a)")

    # ---------------- Topic 2: historical background ----------------
    g.timeline("hist_company", [
        ("1773", "Regulating Act: Governor-General of Bengal; Supreme Court at Calcutta"),
        ("1784", "Pitt's India Act: Board of Control"),
        ("1813", "Charter Act: trade monopoly ended (except tea and China)"),
        ("1833", "Charter Act: Governor-General of India; law member"),
        ("1853", "Charter Act: separate legislative council; open civil-service exam"),
    ], title="Company rule: five Acts (1773-1853)", h=290)

    g.timeline("hist_crown", [
        ("1858", "Government of India Act: Crown takes over; Secretary of State"),
        ("1861", "Indian Councils Act: Indians nominated; portfolio system"),
        ("1892", "Indian Councils Act: indirect election principle"),
        ("1909", "Morley-Minto reforms: separate electorates"),
        ("1919", "Montagu-Chelmsford: dyarchy in provinces"),
        ("1935", "Government of India Act: provincial autonomy; federal scheme"),
    ], title="Crown rule: six steps (1858-1935)", h=290)

    g.table_svg("hist_1919", ["Subject", "What the 1919 Act did"], [
        ["Provinces", "Dyarchy: 'transferred' subjects (education, health) to elected ministers; 'reserved' (police, revenue) with the Governor"],
        ["Centre", "Two houses: Council of State and Legislative Assembly; mostly elected members"],
        ["Franchise", "Direct election; limited property-based vote"],
        ["Electorates", "Separate electorates extended to Sikhs, Indian Christians, Anglo-Indians and Europeans"],
        ["Review", "A commission to review after ten years (the Simon Commission, 1927)"],
    ], [140, 600], title="The Government of India Act, 1919 at a glance")

    g.cards("act1935_cards", [
        ("Provincial autonomy", ["Provinces got own powers; ministers answerable to legislatures"]),
        ("Three lists", ["Federal, Provincial and Concurrent lists of subjects"]),
        ("Federal Court", ["Set up in 1937; ancestor of the Supreme Court"]),
        ("Reserve Bank", ["Established 1935 under a separate Act"]),
        ("Emergency powers", ["Governor-General and Governors could take over"]),
        ("Public Service Commissions", ["Federal and provincial commissions"]),
    ], cols=3, title="What the 1935 Act left behind", note="The all-India federation it planned never came into being.")

    g.timeline("freedom_timeline", [
        ("1885", "Indian National Congress founded"),
        ("1916", "Lucknow Pact; Home Rule leagues"),
        ("1928", "Nehru Report: a draft constitution with rights"),
        ("1929-30", "Poorna Swaraj resolution; Civil Disobedience"),
        ("1931", "Karachi resolution on fundamental rights"),
        ("1935", "Congress demands a Constituent Assembly"),
        ("1942", "Cripps Mission; Quit India"),
        ("1946", "Cabinet Mission; Assembly elected"),
    ], title="From petition to constitution-making", h=300)

    g.chain("demand_chain", [
        ("1934", ["M. N. Roy puts forward the idea of a Constituent Assembly"]),
        ("1935", ["Congress formally demands one"]),
        ("1940", ["August Offer: British accept in principle, after the war"]),
        ("1942", ["Cripps proposals promise an elected body after the war"]),
        ("1946", ["Cabinet Mission plan sets up the Assembly"]),
    ], title="How the demand for a Constituent Assembly was won")

    g.bars("ca_seats", ["British India provinces", "Princely states", "Original total", "After partition"],
           [296, 93, 389, 299], "Seats in the Constituent Assembly (Cabinet Mission plan)",
           colors=["#1e3a8a", "#9a3412", "#0f766e", "#5b3a8c"], fmt="{:g}",
           note="Princely seats were filled by nominees; members from areas going to Pakistan left in 1947", h=330)

    g.bars("ca_parties", ["Congress", "Muslim League", "Others"],
           [208, 73, 15], "Elected seats from British India provinces (summer 1946, approximate)",
           colors=["#1f6b45", "#0369a1", "#a16207"], fmt="{:g}", w=620, h=320,
           note="Total 296; figures are the commonly cited round numbers")

    g.timeline("ca_timeline", [
        ("9 Dec 1946", "First meeting; Sachchidananda Sinha provisional president"),
        ("13 Dec 1946", "Nehru moves the Objectives Resolution"),
        ("22 Jan 1947", "Objectives Resolution adopted"),
        ("15 Aug 1947", "Independence; Assembly also acts as legislature"),
        ("29 Aug 1947", "Drafting Committee set up; Ambedkar chair"),
        ("4 Nov 1948", "Draft Constitution introduced"),
        ("26 Nov 1949", "Constitution adopted"),
        ("24 Jan 1950", "Members sign the Constitution"),
        ("26 Jan 1950", "Constitution comes into force"),
    ], title="The Constituent Assembly: nine dates", h=320)

    g.cards("drafting_cards", [
        ("B. R. Ambedkar", ["Chairman of the Drafting Committee"]),
        ("N. Gopalaswami Ayyangar", ["Member"]),
        ("Alladi Krishnaswami Ayyar", ["Member"]),
        ("K. M. Munshi", ["Member"]),
        ("Syed Mohammad Saadulla", ["Member"]),
        ("N. Madhava Rau and T. T. Krishnamachari", ["Replaced members who resigned or died"]),
    ], cols=3, title="The Drafting Committee of 1947 (seven members)", note="B. N. Rau served as the Assembly's Constitutional Adviser.")

    g.cards("ca_numbers", [
        ("2 years, 11 months, 18 days", ["Time taken, as usually stated"]),
        ("11 sessions", ["Spread over the period"]),
        ("395 articles, 22 parts, 8 schedules", ["The original text"]),
        ("284 signatures", ["Members who signed on 24 January 1950"]),
        ("15 women members", ["Among them Hansa Mehta, Durgabai Deshmukh, Sarojini Naidu"]),
        ("26 November", ["Observed as Constitution Day since 2015"]),
    ], cols=3, title="Numbers to remember")

    g.cards("debate_cards", [
        ("Language", ["Hindi in Devanagari as official language; English to continue for 15 years (the Munshi-Ayyangar formula)"]),
        ("Electorates", ["Separate electorates for minorities dropped; reserved seats for SC/ST kept"]),
        ("Rights and policy", ["Some rights justiciable (Part III); policy goals non-justiciable (Part IV)"]),
        ("Federalism", ["A 'Union of States' with a strong centre after Partition"]),
        ("Property", ["Right to property balanced against land reform"]),
        ("Panchayats", ["Placed in the Directive Principles (Article 40) at first"]),
    ], cols=3, title="Six debates in the Assembly")

    g.table_svg("key_figures", ["Person", "Role"], [
        ["Rajendra Prasad", "President of the Constituent Assembly"],
        ["B. R. Ambedkar", "Chairman, Drafting Committee"],
        ["Jawaharlal Nehru", "Moved the Objectives Resolution; Union Powers Committee"],
        ["Vallabhbhai Patel", "Chair of committees on fundamental rights and minorities; integration of states"],
        ["B. N. Rau", "Constitutional Adviser who prepared the first draft"],
        ["H. C. Mukherjee", "Vice-President of the Assembly"],
        ["Sarojini Naidu, Hansa Mehta, Durgabai Deshmukh", "Women members who spoke on rights, equality and law"],
    ], [300, 440], title="Key figures (selected)")

    # ---------------- Topic 3: salient features ----------------
    g.hub("features_hub3", ["Salient", "features"], [
        ("Written and detailed", ["Longest of any sovereign state"]),
        ("Parliamentary government", ["Executive answerable to legislature"]),
        ("Federal with strong centre", ["Union of States"]),
        ("Rights, policy and duties", ["Parts III, IV, IV-A"]),
        ("Independent judiciary", ["Judicial review"]),
        ("Secularism", ["Equal respect for all faiths"]),
        ("Universal franchise", ["Every adult citizen votes"]),
        ("Emergency provisions", ["Articles 352, 356, 360"]),
    ], h=540, rx=300, ry=195, bw=190, title="Eight core features")

    g.cards("size_then_now", [
        ("Articles", ["395 originally; about 470 today (Union Parliament's count)"]),
        ("Parts", ["22 originally; 25 now, after added parts IV-A, IX, IX-A, IX-B, XIV-A"]),
        ("Schedules", ["8 originally; 12 now"]),
        ("Why so long?", ["Details of Union-state relations; administration; special groups; borrowed provisions"]),
    ], cols=2, title="Size then and now (approximate)")

    g.table_svg("parl_vs_pres", ["Feature", "Parliamentary (India)", "Presidential (USA)"], [
        ["Head of state", "President, largely formal", "President, also head of government"],
        ["Real executive", "Prime Minister and Council of Ministers", "President"],
        ["Executive and legislature", "Ministers are members of Parliament", "Separate; executive not in Congress"],
        ["Accountability", "Collective responsibility to Lok Sabha", "Fixed term; impeachment only"],
        ["Government can fall?", "Yes, by losing a vote of confidence", "No, not by a vote of no confidence"],
    ], [170, 290, 280], title="Two models of government")

    g.table_svg("federal_marks", ["Federal feature", "Unitary (central) bias"], [
        ["Written constitution; two levels of government", "Union can reorganise states (Art. 3)"],
        ["Three legislative lists", "Residuary powers with Parliament (Art. 248)"],
        ["Independent judiciary decides disputes", "Governors appointed by the President"],
        ["States represented in Rajya Sabha", "Emergency can shift power to the Union"],
        ["Some amendments need states' consent", "All-India services; single integrated judiciary"],
    ], [370, 370], title="India's 'Union of States': federal features and central bias")

    g.cards("lists_cards", [
        ("Union List", ["About 100 subjects: defence, foreign affairs, currency, railways, atomic energy"]),
        ("State List", ["About 60 subjects: police, public health, agriculture, local government, land"]),
        ("Concurrent List", ["About 50 subjects: education, forests, criminal law, marriage, trade unions"]),
    ], cols=3, title="Seventh Schedule: three lists (counts approximate; they have changed)")

    g.cards("rdd_cards", [
        ("Fundamental Rights", ["Part III, Articles 12-35; enforceable in court"]),
        ("Directive Principles", ["Part IV, Articles 36-51; goals for the State, not enforceable in court"]),
        ("Fundamental Duties", ["Part IV-A, Article 51A; added in 1976; eleven duties today"]),
    ], cols=3, title="Rights, policy goals and duties (Module 4 covers each in detail)")

    g.stack("judiciary_stack", [
        ("Supreme Court of India", ["Apex court; guardian of the Constitution; Article 32 writs; advisory opinions"]),
        ("High Courts (25)", ["One for each state or group of states and some UTs; Article 226 writs"]),
        ("District and subordinate courts", ["Civil and criminal trial courts under the High Court"]),
    ], title="One integrated judiciary", lw=500,
        side=["Why 'integrated'?", "Unlike federal countries with separate state and national courts, India has a single hierarchy.", "Appeals run upward to the Supreme Court."])

    g.table_svg("secular_models", ["Aspect", "Strict separation (one model)", "Indian secularism"], [
        ["State and religion", "Wall between them", "State keeps distance but may reform and assist"],
        ["Religious freedom", "Mostly private matter", "Right to profess, practise, propagate (Art. 25)"],
        ["Equal treatment", "Same law for all", "Equal respect; personal laws exist; reform by law"],
        ["Example", "Ban on religion in public school", "Public holidays for many faiths; Art. 28 limits on religious teaching in aided schools"],
    ], [150, 290, 300], title="Two ideas of secularism")

    g.cards("emergency_cards", [
        ("National (Art. 352)", ["War, external aggression or armed rebellion; declared 1962, 1971, 1975"]),
        ("State (Art. 356)", ["Failure of constitutional machinery in a state ('President's Rule')"]),
        ("Financial (Art. 360)", ["Threat to financial stability; never declared"]),
    ], cols=3, title="Three kinds of emergency", note="The 44th Amendment (1978) replaced 'internal disturbance' with 'armed rebellion'.")

    g.cards("amend_cards", [
        ("Simple majority", ["Like an ordinary law, outside Article 368: new states, citizenship, Parliament's rules"]),
        ("Special majority", ["Two-thirds present and voting AND majority of total membership of each House"]),
        ("Special majority + half the states", ["For federal matters: representation of states, Seventh Schedule, the amending article itself"]),
    ], cols=3, title="Three ways to amend the Constitution", note="Then the President's assent, which cannot be withheld.")

    g.timeline("basic_timeline", [
        ("1951", "Shankari Prasad: Parliament may amend rights"),
        ("1967", "Golak Nath: rights cannot be amended"),
        ("1973", "Kesavananda Bharati: basic structure doctrine (7-6)"),
        ("1976", "42nd Amendment: wide changes; limits on review"),
        ("1980", "Minerva Mills: limits on review struck down"),
        ("1994", "S. R. Bommai: secularism part of basic structure"),
        ("2007", "I. R. Coelho: Ninth Schedule laws can be reviewed"),
    ], title="How the basic structure doctrine developed", h=300)

    g.stack("local_govt", [
        ("Union and State Governments", ["Parts V and VI"]),
        ("District Panchayat / Municipal Corporation", ["Zila Parishad; city corporations"]),
        ("Block / Municipal Council", ["Intermediate panchayat; municipal councils and town panchayats"]),
        ("Gram Panchayat / Ward committee", ["Village-level self-government; elected every five years"]),
    ], title="Three tiers: 73rd and 74th Amendments (1992)", lw=470,
        side=["73rd: Part IX, Panchayats", "74th: Part IX-A, Municipalities", "Effective from 24 April and 1 June 1993.", "Panchayats: 29 subjects (Eleventh Schedule); municipalities: 18 (Twelfth)."])

    g.timeline("amend_timeline", [
        ("1951", "1st: reasonable limits on free speech; Ninth Schedule"),
        ("1956", "7th: reorganisation of states"),
        ("1976", "42nd: Socialist, Secular, Integrity; Duties"),
        ("1978", "44th: property no longer a Fundamental Right"),
        ("1985", "52nd: anti-defection (Tenth Schedule)"),
        ("1992", "73rd and 74th: local government"),
        ("2002", "86th: right to education (Art. 21A)"),
        ("2016", "101st: GST"),
        ("2023", "106th: women's reservation (Nari Shakti Vandan)"),
    ], title="Some landmark amendments", h=310)

    # ---------------- Topic 4: Preamble ----------------
    g.stack("preamble_parts", [
        ("1. Source of authority", ["'We, the people of India'"]),
        ("2. Nature of the State", ["Sovereign, Socialist, Secular, Democratic, Republic"]),
        ("3. Objectives", ["Justice, Liberty, Equality, Fraternity"]),
        ("4. Date and act of adoption", ["Constituent Assembly, 26 November 1949"]),
    ], title="Four parts of the Preamble", lw=500,
        side=["Read it as a sentence", "Who speaks, what state is created, what it aims for, and when."])

    g.cards("preamble_words", [
        ("Sovereign", ["Supreme within India; independent of outside control"]),
        ("Socialist", ["Added 1976; aims at social and economic equality; mixed economy in practice"]),
        ("Secular", ["Added 1976; State has no official religion; equal respect for all"]),
        ("Democratic", ["Government by the people through elections and rights"]),
        ("Republic", ["Head of state elected, not hereditary"]),
    ], cols=5, title="Five key words in the Preamble")

    g.cards("preamble_ideals", [
        ("Justice", ["Social, economic and political"]),
        ("Liberty", ["Thought, expression, belief, faith and worship"]),
        ("Equality", ["Of status and of opportunity"]),
        ("Fraternity", ["Dignity of the individual; unity and integrity of the Nation"]),
    ], cols=4, title="Four objectives and their parts")

    g.chain("preamble_origin", [
        ("13 Dec 1946", ["Nehru moves the Objectives Resolution"]),
        ("22 Jan 1947", ["Assembly adopts it unanimously"]),
        ("1948-49", ["Draft Constitution; Preamble placed last, after the articles were settled"]),
        ("26 Nov 1949", ["Preamble adopted with the Constitution"]),
    ], title="From Objectives Resolution to Preamble")

    g.timeline("preamble_status", [
        ("1960", "Berubari case: Preamble not a part of the Constitution"),
        ("1973", "Kesavananda Bharati: Preamble is a part; can be amended"),
        ("1976", "42nd Amendment adds Socialist, Secular, Integrity"),
        ("1995", "LIC of India case: Preamble is an integral part"),
        ("2024", "Supreme Court declines to strike words 'socialist' and 'secular'"),
    ], title="Is the Preamble part of the Constitution?", h=290)

    g.hub("preamble_values", ["Constitutional", "values"], [
        ("Dignity", ["Of every individual"]),
        ("Unity and integrity", ["Of the nation"]),
        ("Pluralism", ["Many faiths, languages, ways of life"]),
        ("Rule of law", ["Government under law"]),
        ("Social justice", ["Reducing inequality"]),
        ("Democracy", ["Free and fair elections"]),
    ], h=480, rx=290, ry=165, bw=190, title="Values the Preamble expresses")

    g.table_svg("preamble_compare", ["Feature", "India", "USA", "Ireland (1937)"], [
        ["Opening", "We, the people of India", "We the People of the United States", "In the Name of the Most Holy Trinity; We, the people of Eire"],
        ["God invoked?", "No", "No", "Yes"],
        ["Mentions fraternity?", "Yes", "No", "No (mentions dignity and freedom of the individual)"],
        ["Mentions justice?", "Yes: social, economic, political", "Yes: 'establish Justice'", "Yes: 'true social order'"],
        ["Date of adoption", "26 November 1949", "1787, ratified 1788", "1937"],
    ], [150, 190, 190, 210], title="Preamble compared (brief)")

    g.chain("preamble_reading", [
        ("Who?", ["'We, the people': source of authority"]),
        ("What?", ["Constitutes India into a sovereign... republic"]),
        ("Why?", ["To secure justice, liberty, equality; promote fraternity"]),
        ("When?", ["Adopted, enacted and given on 26 Nov 1949"]),
    ], title="Four questions to ask the Preamble")

    # ---------------- Topic 5: sources ----------------
    g.hub("sources_hub", ["Sources of", "the Constitution"], [
        ("Government of India Act, 1935", ["Federal scheme; offices; emergency"]),
        ("Britain", ["Parliamentary system; rule of law"]),
        ("United States", ["Rights; judicial review"]),
        ("Ireland", ["Directive Principles"]),
        ("Canada", ["Strong centre; residuary powers"]),
        ("Australia", ["Concurrent List; joint sitting"]),
        ("Others", ["Germany, USSR, France, South Africa, Japan"]),
        ("India's own tradition", ["Objectives; panchayats; freedom struggle"]),
    ], h=540, rx=270, ry=195, bw=190, title="Where the Constitution's ideas came from")

    g.cards("src_1935", [
        ("Federal scheme", ["Division into Union and state powers with three lists"]),
        ("Office of Governor", ["Appointed by the head of the Union"]),
        ("Federal Court", ["Became the Supreme Court"]),
        ("Public Service Commissions", ["Union and State commissions"]),
        ("Emergency provisions", ["Model for part of Part XVIII"]),
        ("Administrative detail", ["Much of the text on administration"]),
    ], cols=3, title="Taken from the Government of India Act, 1935")

    g.cards("src_british", [
        ("Parliamentary government", ["Ministers sit in and answer to Parliament"]),
        ("Rule of law", ["Equality before law"]),
        ("Cabinet system", ["Collective responsibility"]),
        ("Single citizenship", ["One citizenship for all"]),
        ("Bicameral Parliament", ["Two houses; Speaker's role"]),
        ("Law-making procedure", ["Bills, money bills, prerogative writs"]),
    ], cols=3, title="Borrowed from Britain")

    g.cards("src_american", [
        ("Fundamental Rights", ["Bill of Rights as inspiration for Part III"]),
        ("Judicial review", ["Courts can test laws against the Constitution"]),
        ("Independent judiciary", ["Security of tenure for judges"]),
        ("Removal of judges", ["Process by Parliament, on proven grounds"]),
        ("Vice-President as chairman of the upper house", ["Rajya Sabha"]),
        ("Written constitution; preamble", ["Starts with 'We, the people'"]),
    ], cols=3, title="Borrowed from the United States")

    g.cards("src_three", [
        ("Ireland", ["Directive Principles of State Policy; nomination of Rajya Sabha members; method of electing the President"]),
        ("Canada", ["Federation with a strong centre; residuary powers with the Centre; appointment of Governors by the Centre; advisory jurisdiction of the Supreme Court"]),
        ("Australia", ["Concurrent List; freedom of trade and commerce between states; joint sitting of both Houses"]),
    ], cols=3, title="Ireland, Canada and Australia")

    g.cards("src_rest", [
        ("Weimar Germany", ["Suspension of fundamental rights during emergency"]),
        ("USSR", ["Fundamental Duties (added 1976); ideal of social, economic and political justice"]),
        ("France", ["Republic; the ideals of liberty, equality, fraternity"]),
        ("South Africa", ["Amendment procedure; election of Rajya Sabha members"]),
        ("Japan", ["'Procedure established by law' in Article 21"]),
    ], cols=5, title="Five other sources")

    g.cards("src_indian", [
        ("Freedom struggle", ["Nehru Report (1928) and Karachi resolution (1931) set out rights long before 1947"]),
        ("Objectives Resolution", ["A statement of aims written in India"]),
        ("Village self-government", ["Panchayats in Article 40; grown by the 73rd Amendment"]),
        ("Adaptations", ["Reserved seats for SC/ST, a federation with a strong centre, a secularism that engages with religion"]),
    ], cols=2, title="Home-grown elements")

    g.table_svg("src_matching", ["Feature", "Source"], [
        ["Directive Principles of State Policy", "Ireland"],
        ["Fundamental Rights; judicial review", "United States"],
        ["Parliamentary government; rule of law", "Britain"],
        ["Strong centre; residuary powers", "Canada"],
        ["Concurrent List; joint sitting", "Australia"],
        ["Suspension of rights in emergency", "Weimar Germany"],
        ["Fundamental Duties", "USSR"],
        ["Liberty, equality, fraternity", "France"],
        ["Procedure established by law", "Japan"],
        ["Amendment procedure", "South Africa"],
    ], [470, 270], title="Practice: match the feature to its source")
