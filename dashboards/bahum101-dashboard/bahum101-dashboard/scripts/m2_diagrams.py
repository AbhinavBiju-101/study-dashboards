"""All Module 2 diagrams. build(g) is called by make_svgs_m2.py with the helper module as g."""


def build(g):
    # ---------------- Topic 1: science and technology ----------------
    g.timeline("sci_timeline", [
        ("c. 2600-1900 BCE", "Indus cities: drains, bricks, weights"),
        ("c. 800-500 BCE", "Sulba Sutras: altar geometry"),
        ("c. 400 BCE", "Panini's grammar"),
        ("499 CE", "Aryabhatiya"),
        ("628 CE", "Brahmagupta: zero as a number"),
        ("14th-16th c.", "Kerala school: infinite series"),
        ("1909", "IISc, Bengaluru, founded"),
        ("1969", "ISRO founded"),
        ("2023", "Chandrayaan-3 lands near the Moon's south pole"),
    ], title="Nine markers across 4,500 years (dates approximate where marked)", h=290)

    g.stack("sci_evidence_ladder", [
        ("Strongest: physical objects and measurements", ["Excavated bricks, drains, weights, metal objects that can be dated and tested in a laboratory"]),
        ("Strong: inscriptions and dated, signed works", ["Copper plates, stone inscriptions, a text that gives its own year (the Aryabhatiya gives 499 CE)"]),
        ("Useful: texts with scholarly dating", ["Manuscripts compared with each other, with language and references used to estimate the period"]),
        ("Weakest: tradition and later attribution", ["Stories told long afterwards. Treat as a lead to test, not as proof"]),
    ], title="How strong is the evidence? A ladder for any claim", lw=500,
        side=["Rule of thumb", "Climb the ladder before you quote.", "A claim resting only on the bottom rung should be written as 'tradition holds that...'."])

    g.cards("indus_cards", [
        ("Town planning", ["Grid streets, a raised citadel and a lower town at Mohenjo-daro and Harappa"]),
        ("Drainage", ["Covered brick drains from houses to street drains, with inspection holes"]),
        ("Standard bricks", ["Common ratio about 1 : 2 : 4 (thickness : width : length) across many sites"]),
        ("Weights and measures", ["Cubical stone weights in a binary-then-decimal series, and marked scales"]),
        ("Water works", ["Wells in houses, the Great Bath at Mohenjo-daro, large reservoirs at Dholavira"]),
        ("Crafts", ["Carnelian beads, faience, shell and copper-bronze work, fine seals"]),
    ], cols=3, title="Six technologies of the Indus (Harappan) cities")

    g.bars("sulba_sqrt2", ["Start: 1", "add 1/3", "add 1/12", "subtract 1/408", "True value"],
           [1.0, 1.3333333, 1.4166667, 1.4142157, 1.4142136],
           "Sulba square root of 2: each correction gets closer", ymin=0.9, fmt="{:.5f}",
           colors=["#cdbf9f", "#0f766e", "#0f766e", "#0f766e", "#b4235a"],
           note="Final fraction 577/408 = 1.4142157, off by about 0.0000021", h=340)

    g.chain("numerals_route", [
        ("India", ["Place-value digits with a symbol for zero, in use by about the 6th-7th century CE"]),
        ("Arab and Persian scholars", ["Al-Khwarizmi (9th c.) wrote on Hindu numerals; Arabic texts spread them"]),
        ("Europe", ["Fibonacci's Liber Abaci (1202) taught the Hindu-Arabic numerals to merchants"]),
    ], title="How our digits travelled", note="The name 'Hindu-Arabic numerals' records both ends of the journey.")

    g.cards("panchang_cards", [
        ("Tithi", ["Lunar day: 1/30 of a lunar month (a phase interval of 12 degrees)"]),
        ("Vara", ["Weekday, with seven names tied to the Sun, Moon and five planets"]),
        ("Nakshatra", ["The Moon's position among 27 star-groups along its path"]),
        ("Yoga", ["A sum of the Sun's and Moon's longitudes, divided into 27 parts"]),
        ("Karana", ["Half a tithi, so about 60 per lunar month"]),
    ], cols=5, w=780, title="The five limbs (panch-anga) of a panchang")

    g.hub("ayurveda_eight", ["Ashtanga", "Ayurveda"], [
        ("Kayachikitsa", ["General medicine"]), ("Shalya tantra", ["Surgery"]),
        ("Shalakya tantra", ["Eye, ear, nose, throat"]), ("Kaumarabhritya", ["Child care"]),
        ("Agada tantra", ["Toxicology"]), ("Bhuta vidya", ["Mind and psychiatry (traditional term)"]),
        ("Rasayana", ["Rejuvenation"]), ("Vajikarana", ["Reproductive health"]),
    ], h=520, rx=300, ry=185, bw=170, title="The eight classical branches of Ayurveda")

    g.cards("metal_cards", [
        ("Delhi iron pillar", ["About 7 m tall, 6+ tonnes, commonly dated to the Gupta period (4th-5th c. CE); little rust over 1,500 years"]),
        ("Wootz steel", ["High-carbon crucible steel from south India; basis of the famed 'Damascus' blades"]),
        ("Zinc distillation", ["Zawar (Rajasthan) mines show large-scale zinc smelting by distillation, from roughly the medieval period"]),
        ("Lost-wax bronze", ["Hollow casting of images, as in the Chola bronzes and the Harappan dancing girl"]),
        ("Cotton and dyes", ["Cotton cultivated and woven early; fast dyes such as indigo and madder"]),
        ("Sugar, chess, buttons", ["Crystallised sugar, the game chaturanga and shell and bone buttons all have early Indian roots"]),
    ], cols=3, title="Materials and everyday technology")

    g.cards("water_cards", [
        ("Dholavira", ["A chain of stone-lined reservoirs fed by seasonal streams, c. 2500-2000 BCE"]),
        ("Grand Anicut (Kallanai)", ["Stone weir on the Kaveri, built by the Cholas around the 2nd c. CE, still in use"]),
        ("Stepwells", ["Vav and baoli: stairs down to the water table, as at Rani ki Vav, Patan"]),
        ("Tanks and eris", ["Linked village tanks in south India that store monsoon runoff"]),
        ("Rock-cut temples", ["Ajanta, Ellora and the Kailasa temple were carved from the top down"]),
        ("Living root bridges", ["Meghalaya: Ficus roots guided over streams, growing stronger for decades"]),
    ], cols=3, title="Water and civil engineering")

    g.chain("nyaya_five", [
        ("Pratijna", ["Claim: the hill has fire"]),
        ("Hetu", ["Reason: because it has smoke"]),
        ("Udaharana", ["Example: wherever smoke, there is fire, as a kitchen"]),
        ("Upanaya", ["Application: this hill has smoke of that kind"]),
        ("Nigamana", ["Conclusion: therefore it has fire"]),
    ], title="The five-step Nyaya argument (pancha-avayava)")

    g.cards("medieval_cards", [
        ("Astrolabe making", ["Mahendra Suri's Yantraraja (1370) describes the astrolabe in Sanskrit"]),
        ("Seamless globe", ["Ali Kashmiri's celestial globes at Akbar's and Jahangir's courts, cast without a joint"]),
        ("Jantar Mantar", ["Sawai Jai Singh's large masonry instruments, Jaipur and Delhi, 1720s-1730s"]),
        ("Kerala school", ["Madhava of Sangamagrama (c. 1340-1425) and later astronomers derived infinite series for sine, cosine and pi"]),
        ("Hydraulics", ["Vijayanagara's canals and tanks fed the capital and its fields"]),
        ("Persian exchange", ["Tools of paper, medicine and astronomy moved in both directions with Persia and the Arab world"]),
    ], cols=3, title="Medieval India: six threads")

    g.bars("converge_leibniz", ["1 term", "5 terms", "10 terms", "100 terms", "1000 terms"],
           [4.0, 3.3397, 3.0418, 3.1316, 3.1406], "Pi from the Madhava-Leibniz series, 4(1 - 1/3 + 1/5 - ...)",
           ymin=2.8, ref=3.14159, ref_label="pi = 3.14159", fmt="{:.4f}",
           note="Correct, but slow: after 1000 terms the error is still about 0.001", h=340)

    g.bars("converge_madhava", ["1 term", "3 terms", "5 terms", "10 terms"],
           [3.4641, 3.1562, 3.1426, 3.1415905], "Pi from Madhava's faster series using sqrt(12)",
           ymin=3.0, ref=3.14159, ref_label="pi = 3.14159", fmt="{:.5f}",
           note="Ten terms give pi to about five decimal places", h=330)

    g.timeline("colonial_timeline", [
        ("1767", "Survey of India begins"),
        ("1857", "Universities at Calcutta, Bombay, Madras"),
        ("1895", "J. C. Bose shows radio-wave signalling"),
        ("1909", "IISc founded, Bengaluru"),
        ("1920", "Meghnad Saha's ionisation equation"),
        ("1924", "S. N. Bose's statistics of light"),
        ("1928-30", "Raman effect; Nobel Prize 1930"),
        ("1930", "Chandrasekhar's mass limit for white dwarfs"),
    ], title="Science in the colonial period: eight markers", h=300)

    g.timeline("independent_timeline", [
        ("1942", "CSIR founded"),
        ("1948", "Atomic Energy Commission"),
        ("1951", "First IIT, at Kharagpur"),
        ("1969", "ISRO founded"),
        ("1975", "Aryabhata satellite launched"),
        ("2014", "Mangalyaan reaches Mars orbit"),
        ("2016", "UPI launched"),
        ("2023", "Chandrayaan-3; Aditya-L1 launched"),
    ], title="Independent India: eight markers", h=300)

    g.table_svg("evidence_grades", ["Grade", "What we have", "How to word it"], [
        ["A: established", "Dated text or object, independent confirmation", "'X recorded Y in 499 CE.'"],
        ["B: probable", "Good text, date or authorship debated", "'The Sulba Sutras, c. 800-500 BCE, give...'"],
        ["C: possible", "A later reading of a verse or image", "'Some scholars read this as...'"],
        ["D: unsupported", "No source, or source contradicts it", "Leave out, or say 'no evidence'."],
    ], [150, 300, 290], title="Four grades for claims about ancient science")

    # ---------------- Topic 2: biodiversity ----------------
    g.stack("bio_levels", [
        ("Genetic diversity", ["Differences within one species, e.g. thousands of rice landraces"]),
        ("Species diversity", ["How many species, and how evenly spread, in an area"]),
        ("Ecosystem diversity", ["Forests, wetlands, grasslands, deserts, coasts and their communities"]),
    ], title="Three levels of biodiversity", lw=470,
        side=["Why three levels?", "Protecting species alone is not enough.", "A species with little genetic variety, or a habitat that is gone, is already at risk."])

    g.bars("bio_shannon", ["Forest A: 4 species, 25 each", "Forest B: 4 species, 97/1/1/1"],
           [1.386, 0.168], "Same four species, very different diversity (Shannon index H)",
           fmt="{:.3f}", colors=["#0f766e", "#9a3412"], w=640, h=330,
           note="Evenness: A = 1.00, B = 0.12. Counting species is not enough.")

    g.cards("hotspot_cards", [
        ("Himalaya", ["Eastern and western Himalaya: rhododendrons, snow leopard, red panda"]),
        ("Indo-Burma", ["North-east India: orchids, hornbills, many endemic amphibians"]),
        ("Western Ghats and Sri Lanka", ["Older than the Himalaya; Nilgiri tahr, lion-tailed macaque"]),
        ("Sundaland (Nicobar Islands)", ["India's island part of this hotspot; Nicobar megapode"]),
    ], cols=2, title="India's four biodiversity hotspots (as usually listed)")

    g.cards("zone_cards", [
        ("Trans-Himalaya", ["Cold, high, dry"]), ("Himalaya", ["Mountain belt"]), ("Desert", ["Thar and Kutch"]),
        ("Semi-arid", ["Scrub and grassland"]), ("Western Ghats", ["Wet forests"]), ("Deccan Peninsula", ["Dry and moist forests"]),
        ("Gangetic Plain", ["River plains"]), ("North-east", ["Wet hills"]), ("Coasts", ["Mangroves, lagoons"]), ("Islands", ["Andaman, Nicobar, Lakshadweep"]),
    ], cols=5, title="Ten biogeographic zones, as in the Wildlife Institute of India classification")

    g.hub("services_hub", ["Ecosystem", "services"], [
        ("Provisioning", ["Food, fuel, fibre, medicine, timber"]),
        ("Regulating", ["Pollination, flood control, climate, water cleaning"]),
        ("Cultural", ["Sacred sites, recreation, art, identity"]),
        ("Supporting", ["Soil formation, nutrient cycling, photosynthesis"]),
    ], h=440, rx=280, ry=150, bw=200, title="Four kinds of ecosystem services")

    g.chain("agro_chain", [
        ("Landraces", ["Local farmer-selected varieties adapted to a place"]),
        ("Wild relatives", ["Related wild species with tolerance to pests, salt, drought"]),
        ("Crossing and selection", ["Breeders bring useful genes into modern crops"]),
        ("Resilient crops", ["Fewer losses when climate or disease changes"]),
    ], title="Why crop diversity is a safety net")

    g.cards("sacred_cards", [
        ("Sacred groves", ["Forest patches protected by village belief, named differently in each region"]),
        ("Species taboos", ["Peepal, banyan and tulsi revered; animals linked to deities"]),
        ("Seasonal rules", ["Fishing and hunting bans in breeding seasons"]),
        ("Community reserves", ["Villagers manage forest and water as common property"]),
    ], cols=2, title="How tradition worked as conservation")

    g.hub("threat_hub", ["Threats"], [
        ("Habitat loss", ["Land conversion, roads, dams"]),
        ("Invasive species", ["Lantana, water hyacinth, others"]),
        ("Pollution", ["Pesticides, plastics, toxic drugs"]),
        ("Overexploitation", ["Hunting, poaching, overfishing"]),
        ("Climate change", ["Shifting ranges and seasons"]),
    ], h=470, rx=290, ry=160, bw=190, title="Five pressures on biodiversity")

    g.chain("vulture_chain", [
        ("Diclofenac given to cattle", ["A painkiller for livestock"]),
        ("Vultures eat carcasses", ["Kidney failure and death"]),
        ("Carcasses stay uneaten", ["Rotting in the open"]),
        ("Feral dogs increase", ["More feeding and more rabies risk"]),
    ], title="One drug, a chain of effects", note="Veterinary diclofenac was banned in India in 2006, then vulture recovery programmes followed.")

    g.timeline("law_timeline", [
        ("1972", "Wildlife Protection Act"),
        ("1973", "Project Tiger launched"),
        ("1980", "Forest (Conservation) Act"),
        ("1986", "Environment (Protection) Act"),
        ("2002", "Biological Diversity Act"),
        ("2006", "Forest Rights Act"),
        ("2023", "Forest Conservation Amendment; renamed Van (Sanrakshan Evam Samvardhan) Adhiniyam"),
    ], title="Seven laws and programmes in order", h=300)

    g.bars("tiger_counts", ["2006", "2010", "2014", "2018", "2022"],
           [1411, 1706, 2226, 2967, 3682], "Tiger estimates in India by census year",
           fmt="{:,}", unit="tigers (estimate)", note="Methods improved over time; the 2022 range was about 3,167 to 3,925", h=340)

    g.chain("global_chain", [
        ("CBD, 1992", ["Rio Earth Summit; conserve, use sustainably, share benefits fairly"]),
        ("Nagoya Protocol, 2010", ["Access to genetic resources and benefit sharing"]),
        ("Kunming-Montreal framework, 2022", ["Targets to 2030, including protecting 30 percent of land and sea"]),
        ("India's updated NBSAP, 2024", ["National plan aligned with the global targets"]),
    ], title="From global agreement to national plan")

    # ---------------- Topic 3: niti texts ----------------
    g.cards("vidya_cards", [
        ("Anvikshiki", ["Reasoning and philosophy"]),
        ("Trayi", ["The three Vedas and the duties they teach"]),
        ("Varta", ["Livelihood: farming, herding, trade"]),
        ("Dandaniti", ["Government, law and the use of force"]),
    ], cols=4, title="Kautilya's four sciences (vidyas)")

    g.cards("arth_books", [
        ("1 Discipline", ["Training the king, ministers, spies"]), ("2 Superintendents", ["Departments of government"]),
        ("3 Law", ["Courts and civil law"]), ("4 Removal of thorns", ["Policing and criminal law"]),
        ("5 Conduct of officials", ["Secret and miscellaneous measures"]), ("6 Basis of the circle", ["The seven limbs, the mandala"]),
        ("7 Six measures", ["Sandhi, vigraha and the rest"]), ("8 Vices and calamities", ["Weak points of a state"]),
        ("9 Preparing for war", ["Army, season, planning"]), ("10 War", ["Battle formations"]),
        ("11 Corporations", ["Dealing with sanghas (republics)"]), ("12 The weaker king", ["Survival and tactics"]),
        ("13 Taking a fort", ["Siege and conquest"]), ("14 Secret practices", ["Occult and defensive devices"]),
        ("15 Plan of the book", ["Methods of argument"]),
    ], cols=5, title="The fifteen books of the Arthashastra")

    g.hub("saptanga_hub", ["Saptanga", "(seven limbs)"], [
        ("Swami", ["The ruler"]), ("Amatya", ["Ministers and officials"]), ("Janapada", ["Territory and people"]),
        ("Durga", ["Forts"]), ("Kosha", ["Treasury"]), ("Danda", ["Army and force"]), ("Mitra", ["Allies"]),
    ], h=520, rx=300, ry=185, bw=170, title="The seven limbs of the state")

    g.cards("admin_cards", [
        ("Revenue", ["Land tax, customs, mines, forests, tolls and fines recorded in the accounts"]),
        ("Superintendents", ["Adhyakshas for the treasury, mines, trade, weights, ships, agriculture and more"]),
        ("Markets and prices", ["Fixed profit margins, weight checks and punishment for adulteration"]),
        ("Welfare", ["Relief in famine, care for orphans, the sick and the aged (as the text frames it)"]),
        ("Courts", ["Dharmasthiya for civil cases and Kantakashodhana for criminal ones"]),
        ("Spies", ["Many named spy types; agents watch officials, towns and neighbouring courts"]),
    ], cols=3, title="Running a state, as the Arthashastra describes it")

    # mandala: custom
    w, h = 780, 340
    p = g.head(w, h, "Mandala theory: circle of states", "The mandala: states around the would-be conqueror")
    def b(x, y, bw, bh, t, sub, col):
        p.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="9" fill="#ffffff" stroke="{col}" stroke-width="2.2"/>')
        p.append(g.txt(x + bw / 2, y + 20, t, 12.5, "700"))
        p.append(g.txt(x + bw / 2, y + 36, sub, 10.5))
    p.append(g.txt(20, 62, "In front of the conqueror", 12, "700", "start"))
    xs = [14, 140, 266, 392, 518, 644]
    names = [("Vijigishu", "the would-be conqueror"), ("Ari", "neighbour: natural enemy"), ("Mitra", "friend, beyond the enemy"),
             ("Arimitra", "enemy's friend"), ("Mitra-mitra", "friend's friend"), ("Arimitra-mitra", "enemy's friend's friend")]
    for i, (x, (t, s)) in enumerate(zip(xs, names)):
        b(x, 72, 112, 46, t, s, g.PAL[i % len(g.PAL)])
        if i < len(xs) - 1:
            p.append(f'<line x1="{x+113}" y1="95" x2="{x+125}" y2="95" stroke="#5a4a3a" stroke-width="2" marker-end="url(#ah)"/>')
    p.append(g.txt(20, 168, "Behind the conqueror", 12, "700", "start"))
    xs2 = [20, 190, 360, 530]
    names2 = [("Parshnigraha", "rear enemy"), ("Akranda", "rear friend"), ("Parshnigrahasara", "ally of rear enemy"), ("Akrandasara", "ally of rear friend")]
    for i, (x, (t, s)) in enumerate(zip(xs2, names2)):
        b(x, 178, 150, 46, t, s, g.PAL[(i + 3) % len(g.PAL)])
    p.append(g.txt(w / 2, 262, "Main idea: a state next to you tends to be a rival; a state beyond your rival tends to be a friend.", 12))
    p.append(g.txt(w / 2, 284, "Neutral and middle states (madhyama, udasina) can tip the balance.", 12))
    p.append(g.txt(w / 2, 316, "The text is a map of likely interests, not a law of nature.", 11.5))
    g.save("mandala", p)

    g.cards("shadgunya_cards", [
        ("Sandhi", ["Make peace or a treaty"]), ("Vigraha", ["Wage war"]), ("Asana", ["Stay quiet, wait"]),
        ("Yana", ["March or prepare to attack"]), ("Samshraya", ["Seek shelter with a stronger ally"]),
        ("Dvaidhibhava", ["Peace with one, war with another"]),
    ], cols=3, title="The six measures of foreign policy (shadgunya)")

    g.chain("upaya_chain", [
        ("Sama", ["Conciliation, persuasion"]),
        ("Dana", ["Gifts, inducement"]),
        ("Bheda", ["Dividing an opponent"]),
        ("Danda", ["Force, punishment"]),
    ], title="The four means (upayas), usually tried in this order")

    g.cards("sukra_cards", [
        ("Attribution", ["Said to be taught by the sage Shukracharya; the real author is unknown"]),
        ("Structure", ["Five chapters; the fourth is the longest"]),
        ("Ministers and officials", ["Appointment by ability rather than birth is urged in the text"]),
        ("Revenue and army", ["Rules on taxes, salaries, forts and weapons, with notes on cannon that trouble dating"]),
        ("Ethics of rule", ["The king is a servant of the people's welfare, taking a fixed share as pay"]),
        ("Arts and crafts", ["Lists of arts and sciences, including practical crafts"]),
    ], cols=3, title="What Sukraniti covers")

    g.cards("kam_cards", [
        ("Form", ["Verse treatise (sargas), roughly 20 chapters in most editions"]),
        ("Base", ["Built on Kautilya's Arthashastra, which it praises"]),
        ("Emphasis", ["Character, discipline and valour of the ruler"]),
        ("Topics", ["Seven limbs, six measures, ministers, spies, war, the king's daily routine"]),
        ("Date", ["Tradition says 4th-3rd c. BCE; many scholars place it between 3rd and 7th c. CE"]),
        ("Modern edition", ["Jesse Knutson's English translation, 2021"]),
    ], cols=3, title="Kamandaka Niti at a glance")

    g.ranges("niti_dates", [
        ("Arthashastra (scholarly range)", -150, 300, 0, -300, "traditional date: 3rd c. BCE"),
        ("Kamandaka Niti (scholarly range)", 300, 700, 1, -300, "tradition: 4th-3rd c. BCE"),
        ("Sukraniti (proposals)", 300, 1900, 2, None, "4th to 19th c. proposed"),
    ], -400, 1900, 200, "Three texts, three dating problems (circle = traditional date, bar = scholarly estimates)",
        unit="year (negative = BCE)", note="Only the broad shape is agreed: Arthashastra first, Kamandaka built on it.")

    g.cards("other_niti", [
        ("Thirukkural", ["Tamil couplets on virtue, wealth and love; its wealth section (Porutpal) covers rulers"]),
        ("Shanti Parva", ["Book 12 of the Mahabharata, where Bhishma teaches the king rajadharma"]),
        ("Manusmriti, ch. 7", ["Duties of kings in a dharmashastra frame"]),
        ("Panchatantra", ["Fables teaching practical politics to princes"]),
        ("Ashoka's dhamma", ["Edicts urging moral government, welfare and tolerance, 3rd c. BCE"]),
        ("Common thread", ["Different languages and centuries, one concern: how should power be used?"]),
    ], cols=3, title="Other classical voices on rule")

    g.table_svg("niti_relevance", ["Idea", "Echo today", "Caution"], [
        ["Seven limbs", "Capacity, treasury, territory, allies as parts of state power", "Do not treat a list as a theory of everything"],
        ["Superintendents and accounts", "Audit, departmental regulation", "Texts describe a model, not necessarily practice"],
        ["Spies and surveillance", "Intelligence agencies", "Raises privacy and rights questions modern law protects"],
        ["Mandala", "Balance-of-power thinking", "Reasoning about interests, not a rule"],
        ["Welfare and famine relief", "Public welfare duties", "Entitlement is a modern constitutional idea"],
    ], [200, 280, 260], title="What to take, and what to leave")

    # ---------------- Topic 4: need for IKS ----------------
    g.hub("iks_hub", ["Indian", "Knowledge", "Systems"], [
        ("Health", ["Ayurveda, Yoga, Siddha, Unani"]), ("Agriculture", ["Crop calendars, seed saving"]),
        ("Water", ["Tanks, stepwells, johads"]), ("Mathematics and astronomy", ["Zero, series, calendars"]),
        ("Architecture", ["Vastu, temples, local materials"]), ("Crafts and textiles", ["Weaving, metal, pottery"]),
        ("Languages and logic", ["Grammar, poetics, Nyaya"]), ("Arts and performance", ["Music, dance, theatre"]),
    ], h=540, rx=300, ry=195, bw=180, title="Domains inside IKS")

    g.cards("reasons_cards", [
        ("Health", ["Chronic disease, mental health and lifestyle questions"]),
        ("Sustainability", ["Low-input farming, local materials, circular habits"]),
        ("Climate", ["Water and heat strategies adapted to place"]),
        ("Livelihoods", ["Crafts and food heritage as income, GI tags"]),
        ("Education", ["Learning in mother tongue; roots and relevance"]),
        ("Innovation", ["Starting points for research, tested and documented"]),
    ], cols=3, title="Six reasons given for incorporating IKS")

    g.cards("ayush_cards", [
        ("Ayurveda", ["Classical Indian medicine: diet, herbs, daily routine"]),
        ("Yoga and Naturopathy", ["Postures, breath, mind training; nature-cure methods"]),
        ("Unani", ["Greco-Arabic system developed in India"]),
        ("Siddha", ["Tamil tradition with mineral and herbal preparations"]),
        ("Sowa-Rigpa", ["Himalayan/Tibetan medicine"]),
        ("Homeopathy", ["Introduced from Europe; counted in AYUSH"]),
    ], cols=3, title="The six AYUSH systems (note: homeopathy is not indigenous)")

    g.cards("env_cards", [
        ("Johads", ["Small earthen check-dams for rain, revived in Rajasthan"]),
        ("Natural farming", ["Cow-dung and urine based inputs; policy push, evidence still being built"]),
        ("Millets", ["Hardy crops; 2023 was the UN International Year of Millets, proposed by India"]),
        ("Organic Sikkim", ["Declared India's first fully organic state, 2016"]),
        ("Eri tanks", ["Chain of tanks, storing runoff for rice"]),
        ("Local building", ["Thick walls, courtyards and shade for heat"]),
    ], cols=3, title="Water, farming and climate")

    g.cards("craft_cards", [
        ("GI tags", ["Darjeeling tea, Banarasi sarees, Kanchipuram silk; place-linked marks"]),
        ("One District One Product", ["A scheme to promote a local product from each district"]),
        ("Handloom and handicraft", ["Large rural employment sectors"]),
        ("Climate-responsive design", ["Jaali screens, stepped courtyards, thick lime walls"]),
    ], cols=2, title="Heritage as an economy")

    g.cards("challenge_cards", [
        ("Evidence", ["Many claims lack trials or documented outcomes"]),
        ("Documentation", ["Knowledge held orally can be lost or misrecorded"]),
        ("Ownership", ["Who owns community knowledge? Biopiracy and patents"]),
        ("Quality control", ["Heavy metals in some preparations were found in a 2008 US study of products sold online"]),
        ("Pseudoscience", ["Unsupported claims dressed as tradition"]),
        ("Commercialisation", ["Pressure on wild plant stocks"]),
    ], cols=3, title="Six challenges")

    g.chain("scope_chain", [
        ("S: Source", ["Who recorded it? What text, person, place?"]),
        ("C: Claim", ["Say precisely what is claimed"]),
        ("O: Observation", ["Is there data, trial or record?"]),
        ("P: Parallels and peers", ["Has anyone else tested or compared it?"]),
        ("E: Extent and ethics", ["Safety limits, credit to community, benefit sharing"]),
    ], title="SCOPE: five questions for any IKS claim", note="A study tool made for these notes, not an official framework.")

    g.timeline("recognition_timeline", [
        ("2008", "Vedic chanting and Ramlila on UNESCO ICH list"),
        ("2014", "UN General Assembly proclaims 21 June International Day of Yoga"),
        ("2015", "First International Day of Yoga"),
        ("2016", "Yoga inscribed on UNESCO list"),
        ("2017", "Kumbh Mela inscribed"),
        ("2021", "Kolkata Durga Puja inscribed"),
        ("2022", "WHO Global Centre for Traditional Medicine, Jamnagar"),
        ("2023", "Garba of Gujarat inscribed"),
    ], title="International recognition: key markers (check the UNESCO list for updates)", h=310)

    # ---------------- Topic 5: NEP ----------------
    g.chain("nep_structure", [
        ("Foundational", ["Ages 3-8 (three years of preschool plus grades 1-2)"]),
        ("Preparatory", ["Ages 8-11 (grades 3-5)"]),
        ("Middle", ["Ages 11-14 (grades 6-8)"]),
        ("Secondary", ["Ages 14-18 (grades 9-12)"]),
    ], title="The 5+3+3+4 school structure", note="Replaces the earlier 10+2 pattern.")

    g.hub("nep_iks_hub", ["IKS in", "NEP 2020"], [
        ("Mother tongue", ["Home language or regional language as medium early on"]),
        ("Languages", ["Three-language approach; classical languages"]),
        ("Curriculum", ["Local arts, crafts, traditional knowledge in lessons"]),
        ("Higher education", ["IKS courses, centres, research"]),
        ("Culture and arts", ["Folk and tribal knowledge, heritage"]),
        ("Translation", ["Indian languages and Sanskrit materials"]),
    ], h=480, rx=290, ry=165, bw=190, title="Where NEP 2020 touches Indian knowledge")

    g.bars("iks_credits", ["3-year UG (120 credits)", "4-year UG (160 credits)", "A 200-credit programme"],
           [6, 8, 10], "UGC norm: at least 5 percent of credits in IKS (illustrative programmes)",
           unit="credits", fmt="{:g}", w=700, h=320,
           note="At least half of these IKS credits should relate to the student's major")

    g.cards("nep_impl_cards", [
        ("IKS Centres", ["51 centres (Ministry of Education page, late 2026)"]),
        ("Courses", ["38 courses in 12 institutions, as reported on that page"]),
        ("Research", ["88 research projects"]),
        ("Internships", ["About 5,500 internships"]),
        ("HEIs", ["8,000+ institutions reported as adopting IKS"]),
        ("Books", ["1.5 lakh books digitised; 1,000 faculty trained"]),
    ], cols=3, title="Reported IKS implementation figures (verify on the Ministry page; they change)")

    g.table_svg("nep_debate", ["Theme", "Supporters say", "Critics say"], [
        ["Languages", "Learning in mother tongue helps understanding", "Risk of imposing a language; states want choice"],
        ["Federalism", "National standards for quality", "Education is on the Concurrent List; states want a bigger role"],
        ["IKS content", "Recovers neglected knowledge and builds confidence", "Risk of untested claims entering the classroom"],
        ["Pace", "A long overdue reform after 1986", "Implementation hurried; resources lacking"],
    ], [130, 300, 310], title="Debates around NEP 2020: both sides")

    g.chain("answer_frame", [
        ("1 Define", ["One sentence on the term"]),
        ("2 Source", ["Name the text or policy"]),
        ("3 Points", ["Three or four, each with an example"]),
        ("4 Evidence", ["Dates, figures, named cases"]),
        ("5 Critique", ["One limit or debate"]),
        ("6 Conclude", ["Tie back to the question"]),
    ], title="A six-part frame for a long answer")
