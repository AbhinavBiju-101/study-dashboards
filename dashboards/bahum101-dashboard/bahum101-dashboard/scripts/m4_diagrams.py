"""Module 4 diagrams. build(g) is called by make_svgs_m4.py."""


def build(g):
    # ---------------- Topic 1: Fundamental Rights ----------------
    g.cards("fr_groups", [
        ("Equality", ["Articles 14-18"]),
        ("Freedom", ["Articles 19-22"]),
        ("Against exploitation", ["Articles 23-24"]),
        ("Freedom of religion", ["Articles 25-28"]),
        ("Cultural and educational", ["Articles 29-30"]),
        ("Constitutional remedies", ["Article 32 (and 226 for High Courts)"]),
    ], cols=3, title="Six groups of Fundamental Rights (Part III)")

    g.chain("fr_art13", [
        ("Parliament or State passes a law", ["Or the executive issues a rule"]),
        ("Law conflicts with a right", ["Article 13 test"]),
        ("Court declares it void", ["To the extent of the conflict"]),
    ], title="Article 13: laws against rights are void",
        note="Judicial review: the court checks every law against Part III.")

    g.cards("fr_equality", [
        ("Article 14", ["Equality before law; equal protection of the laws"]),
        ("Article 15", ["No discrimination on religion, race, caste, sex, place of birth"]),
        ("Article 16", ["Equal opportunity in public employment"]),
        ("Article 17", ["Untouchability abolished; its practice an offence"]),
        ("Article 18", ["No titles except military and academic"]),
        ("Special provisions", ["Women, children, SC/ST, backward classes, EWS (Art. 15, 16)"]),
    ], cols=3, title="Right to Equality: five articles")

    g.table_svg("fr_freedoms", ["Article 19(1)", "Freedom", "Ground for restriction"], [
        ["(a)", "Speech and expression", "Sovereignty, security, public order, decency, defamation, contempt"],
        ["(b)", "Assemble peaceably without arms", "Sovereignty, integrity, public order"],
        ["(c)", "Form associations or unions", "Sovereignty, integrity, public order, morality"],
        ["(d)", "Move freely in India", "Public interest; protecting Scheduled Tribes"],
        ["(e)", "Reside and settle anywhere in India", "Public interest; protecting Scheduled Tribes"],
        ["(g)", "Practise any profession or trade", "Public interest; State may set qualifications"],
    ], [110, 270, 360], title="Six freedoms of Article 19 ((f) was removed in 1978)")

    g.cards("fr_arrest", [
        ("Article 20", ["No retrospective punishment; no double jeopardy; no forced self-incrimination"]),
        ("Article 21", ["No deprivation of life or personal liberty except by procedure established by law"]),
        ("Article 22", ["Told grounds of arrest; lawyer; produced before a magistrate within 24 hours"]),
    ], cols=3, title="Protection in trial and arrest (Articles 20-22)")

    g.chain("art21_growth", [
        ("1950: Gopalan", ["Narrow reading: any law-made procedure will do"]),
        ("1978: Maneka Gandhi", ["Procedure must be fair, just and reasonable"]),
        ("1980s onward", ["Livelihood, health, clean environment, speedy trial, dignity"]),
        ("2017: Puttaswamy", ["Privacy is a part of Articles 14, 19 and 21"]),
    ], title="How Article 21 grew", note="One short article became the base for many unlisted rights.")

    g.cards("fr_religion", [
        ("Article 23", ["Bans trafficking and forced labour (begar)"]),
        ("Article 24", ["No child under 14 in factories, mines or hazardous work"]),
        ("Article 25", ["Freedom of conscience; profess, practise and propagate religion"]),
        ("Article 26", ["Religious denominations manage their own affairs"]),
        ("Article 27", ["No one forced to pay tax for a particular religion"]),
        ("Article 28", ["Limits on religious instruction in State-funded schools"]),
    ], cols=3, title="Articles 23-28 at a glance")

    g.cards("fr_cultural", [
        ("Article 29", ["Any section of citizens may keep its language, script or culture; no denial of admission on religion, race, caste or language"]),
        ("Article 30", ["Religious and linguistic minorities may set up and run educational institutions of their choice"]),
    ], cols=2, title="Cultural and educational rights")

    g.table_svg("writs", ["Writ", "Meaning", "Used when"], [
        ["Habeas corpus", "'Produce the body'", "Someone is detained unlawfully"],
        ["Mandamus", "'We command'", "A public official fails a legal duty"],
        ["Prohibition", "Stop proceedings", "A lower court exceeds its jurisdiction (issued while it is pending)"],
        ["Certiorari", "'To be certified'", "Quash a lower body's order after the event"],
        ["Quo warranto", "'By what authority'", "Someone holds a public office without right"],
    ], [150, 220, 370], title="The five writs (Articles 32 and 226)")

    g.chain("remedy_route", [
        ("Right violated", ["By the State or a public body"]),
        ("High Court (Art. 226)", ["Wider: any right or other legal purpose"]),
        ("Supreme Court (Art. 32)", ["Itself a Fundamental Right; for Part III only"]),
    ], title="Two routes to a writ", note="Article 32 was called the 'heart and soul' of the Constitution by Ambedkar.")

    g.cards("fr_limits", [
        ("Reasonable restrictions", ["Article 19(2) to (6) list the grounds"]),
        ("Armed forces and police", ["Article 33: Parliament may restrict their rights"]),
        ("Martial law", ["Article 34: indemnity for acts done to restore order"]),
        ("Emergency, Article 358", ["Article 19 suspended in a war or external aggression Emergency"]),
        ("Emergency, Article 359", ["President may suspend the right to move court, but never for Articles 20 and 21"]),
        ("Article 31A to 31C", ["Protect certain laws (for example land reform) from challenge"]),
    ], cols=3, title="How rights can be limited")

    g.timeline("fr_cases", [
        ("1950", "A. K. Gopalan: narrow view of Article 21"),
        ("1978", "Maneka Gandhi: fair procedure; Articles 14, 19, 21 linked"),
        ("1997", "Vishaka: guidelines against sexual harassment at work"),
        ("2015", "Shreya Singhal: Section 66A of the IT Act struck down"),
        ("2017", "Puttaswamy: privacy is a fundamental right"),
        ("2018", "Navtej Johar: consensual same-sex acts decriminalised"),
    ], title="Landmark cases on rights", h=300)

    # ---------------- Topic 2: DPSP ----------------
    g.chain("dpsp_nature", [
        ("Part IV, Articles 36-51", ["Goals the State should pursue"]),
        ("Article 37", ["Not enforceable by any court"]),
        ("But", ["'Fundamental in the governance of the country'; the State must apply them in making laws"]),
    ], title="Nature of the Directive Principles")

    g.cards("dpsp_groups", [
        ("Socialist", ["Articles 38, 39, 39A, 41, 42, 43, 43A, 47: reduce inequality, fair wages, work"]),
        ("Gandhian", ["Articles 40, 43, 43B, 46, 47, 48: panchayats, cottage industry, weaker sections, prohibition, cattle"]),
        ("Liberal-intellectual", ["Articles 44, 45, 48A, 49, 50, 51: uniform civil code, child care, environment, heritage, separate judiciary, peace"]),
    ], cols=3, title="Three groups of Directive Principles")

    g.table_svg("fr_vs_dpsp", ["Point", "Fundamental Rights", "Directive Principles"], [
        ["Part", "III", "IV"],
        ["Nature", "Limits on State; claims of citizens", "Goals for the State"],
        ["Enforceable in court", "Yes", "No (Article 37)"],
        ["Source of idea", "United States", "Ireland"],
        ["Aim", "Political democracy", "Social and economic democracy"],
    ], [150, 300, 290], title="Rights and directives compared")

    g.timeline("balance_timeline", [
        ("1951", "Champakam Dorairajan: rights prevail over directives"),
        ("1971", "25th Amendment: Article 31C gives some directives priority"),
        ("1973", "Kesavananda: upholds part of Article 31C; basic structure"),
        ("1976", "42nd Amendment widens Article 31C to all directives"),
        ("1980", "Minerva Mills: harmony of the two is basic structure"),
    ], title="Rights versus directives: how the courts and Parliament moved", h=300)

    g.cards("dpsp_laws", [
        ("Article 40", ["73rd Amendment: panchayats (1992)"]),
        ("Article 41", ["MGNREGA 2005: right to work (a guarantee of 100 days per household)"]),
        ("Article 45 / 21A", ["Right to Education Act 2009 (ages 6-14)"]),
        ("Article 47", ["National Food Security Act 2013"]),
        ("Article 48A", ["Environment Protection Act 1986"]),
        ("Article 39(d)", ["Equal Remuneration Act 1976 (since replaced by the Code on Wages, 2019)"]),
    ], cols=3, title="Directives made into law")

    # ---------------- Topic 3: Fundamental Duties ----------------
    g.timeline("duties_origin", [
        ("1976", "Swaran Singh Committee; 42nd Amendment adds Part IVA, Article 51A (ten duties)"),
        ("1999", "Verma Committee on enforcing the duties"),
        ("2002", "86th Amendment adds the eleventh duty, 51A(k)"),
    ], title="Fundamental Duties: three dates", h=270)

    g.table_svg("duties_list", ["51A", "Duty (short form)"], [
        ["(a)", "Respect the Constitution, the national flag and the national anthem"],
        ["(b)", "Cherish the ideals of the freedom struggle"],
        ["(c)", "Uphold sovereignty, unity and integrity of India"],
        ["(d)", "Defend the country and render national service when called"],
        ["(e)", "Promote harmony; renounce practices demeaning to women"],
        ["(f)", "Value and preserve the composite culture"],
        ["(g)", "Protect and improve the natural environment"],
        ["(h)", "Develop scientific temper, humanism and inquiry"],
        ["(i)", "Safeguard public property; abjure violence"],
        ["(j)", "Strive towards excellence"],
        ["(k)", "Parent or guardian to provide education to child aged 6-14"],
    ], [70, 670], title="The eleven Fundamental Duties")

    g.cards("duties_status", [
        ("No direct sanction", ["Courts do not enforce the duties against a citizen on their own"]),
        ("Used with laws", ["Prevention of Insults to National Honour Act 1971; environment laws"]),
        ("Used by courts", ["As aids in reading statutes and testing State action"]),
    ], cols=3, title="How far duties bind")

    g.chain("rights_duties", [
        ("Right", ["Free speech, Article 19(1)(a)"]),
        ("Matching duty", ["Harmony and non-violence, 51A(e), (i)"]),
        ("Balance", ["Courts weigh the two in each case"]),
    ], title="Rights and duties together")

    # ---------------- Topic 4: Union government ----------------
    g.chain("union_overview", [
        ("President", ["Head of State; executive power in his or her name"]),
        ("Prime Minister and Council", ["The real executive; answer to the Lok Sabha"]),
        ("Parliament", ["President + Lok Sabha + Rajya Sabha"]),
    ], title="The Union at a glance")

    g.cards("president_qual", [
        ("Qualifications", ["Citizen of India; at least 35 years; eligible for the Lok Sabha; no office of profit"]),
        ("Electors (Art. 54)", ["Elected members of both Houses and of the State Assemblies (and Delhi, Puducherry)"]),
        ("Method (Art. 55)", ["Proportional representation by single transferable vote; secret ballot"]),
        ("Term (Art. 56)", ["Five years; may be re-elected"]),
        ("Removal (Art. 61)", ["Impeachment for violating the Constitution; two-thirds of each House"]),
        ("Vacancy", ["Vice-President acts; election within six months"]),
    ], cols=3, title="The President: qualification to removal")

    g.hub("president_powers", ["The", "President"], [
        ("Executive", ["Appoints PM, ministers, Governors, judges"]),
        ("Legislative", ["Summons, prorogues, dissolves; assent; ordinances"]),
        ("Military", ["Supreme Commander of the armed forces"]),
        ("Diplomatic", ["Treaties; receives ambassadors"]),
        ("Judicial", ["Pardon, reprieve, remission (Article 72)"]),
        ("Emergency", ["Articles 352, 356, 360"]),
    ], h=480, rx=290, ry=165, bw=190, title="Powers of the President")

    g.table_svg("veto_types", ["Veto", "What the President does", "Example or note"], [
        ["Absolute", "Withholds assent; the bill ends", "Rare; usually on advice of the Union Cabinet"],
        ["Suspensive", "Returns a bill (not a money bill) once for reconsideration", "Parliament may pass it again; then the President must assent"],
        ["Pocket", "Neither assents nor returns", "No time limit in Article 111; used for the 1986 Postal Bill"],
    ], [130, 320, 290], title="Three kinds of veto (Article 111)")

    g.chain("president_advice", [
        ("Article 74(1)", ["Council of Ministers aids and advises"]),
        ("42nd Amendment, 1976", ["President 'shall' act on that advice"]),
        ("44th Amendment, 1978", ["May send it back once; must follow the second advice"]),
    ], title="Advice and the President")

    g.cards("vp_card", [
        ("Election (Art. 66)", ["Members of both Houses of Parliament; STV; secret ballot"]),
        ("Role (Art. 64)", ["Ex officio Chairman of the Rajya Sabha; casting vote only on a tie"]),
        ("Acting President", ["Acts when the President's office is vacant (Art. 65)"]),
    ], cols=3, title="The Vice-President")

    g.stack("council_ranks", [
        ("Prime Minister", ["Appointed by the President; leader of the majority; head of the Council"]),
        ("Cabinet ministers", ["Senior ministers heading ministries; make policy in Cabinet meetings"]),
        ("Ministers of State", ["Independent charge or helping a Cabinet minister"]),
        ("Deputy ministers", ["Assist; not usually in Cabinet"]),
    ], title="Council of Ministers: four ranks", lw=500,
        side=["Rules", "Size: at most 15% of Lok Sabha strength (91st Amendment, 2003).", "Collective responsibility to the Lok Sabha (Article 75(3)).", "A non-member must enter Parliament within 6 months."])

    g.table_svg("parliament_compare", ["Feature", "Lok Sabha", "Rajya Sabha"], [
        ["Maximum strength", "550 (Article 81); 543 at present", "250 (Article 80); 245 at present"],
        ["Members", "Directly elected by adults", "Elected by State Assemblies; up to 12 nominated"],
        ["Term", "Five years unless dissolved", "Permanent; one-third retire every second year"],
        ["Minimum age", "25", "30"],
        ["Presiding officer", "Speaker", "Vice-President as Chairman"],
        ["No-confidence motion", "Can remove the government", "No such power"],
    ], [180, 280, 280], title="Lok Sabha and Rajya Sabha compared")

    g.cards("bill_types", [
        ("Ordinary bill", ["Either House; both must pass; President's assent"]),
        ("Money bill (Art. 110)", ["Lok Sabha only; Rajya Sabha may only recommend within 14 days"]),
        ("Financial bill", ["Needs President's recommendation; Rajya Sabha has equal say if not a money bill"]),
        ("Constitution amendment (Art. 368)", ["Special majority; some need States"]),
    ], cols=2, title="Four kinds of bill")

    g.chain("bill_flow", [
        ("Introduction", ["First reading in one House"]),
        ("Debate and committee", ["Second reading; clause by clause"]),
        ("Third reading", ["Final vote"]),
        ("Other House", ["Same three stages"]),
        ("Assent", ["President signs; the Act is notified"]),
    ], title="Path of an ordinary bill", note="If the Houses disagree, a joint sitting (Article 108) may be called; used only three times (1961, 1978, 2002).")

    g.cards("control_tools", [
        ("Question Hour", ["Oral and written questions to ministers"]),
        ("Motions", ["Adjournment, calling attention, no-confidence, censure"]),
        ("Committees", ["Public Accounts, Estimates, standing committees"]),
        ("Budget and grants", ["Money cannot be spent without Parliament's vote"]),
        ("Debates", ["On the President's address and on bills"]),
        ("Cut motions", ["Propose cutting a demand for grants"]),
    ], cols=3, title="Six ways Parliament holds the executive to account")

    g.chain("defection", [
        ("52nd Amendment, 1985", ["Tenth Schedule added"]),
        ("Disqualified if", ["Voluntarily gives up party membership or defies the whip"]),
        ("91st Amendment, 2003", ["Merger needs two-thirds of the party's members; split rule deleted"]),
        ("Kihoto Hollohan, 1992", ["Speaker's decision open to judicial review"]),
    ], title="Anti-defection law")

    # ---------------- Topic 5: State government ----------------
    g.chain("state_overview", [
        ("Governor", ["Head of State; appointed by the President"]),
        ("Chief Minister and Council", ["The real executive; answer to the Assembly"]),
        ("State Legislature", ["Governor + Assembly (+ Council in six states)"]),
    ], title="The State at a glance")

    g.cards("governor_powers", [
        ("Appointment (Art. 155)", ["By the President; holds office at pleasure, usually five years"]),
        ("Qualification (Art. 157)", ["Indian citizen, at least 35 years"]),
        ("Executive", ["Appoints the CM and, on advice, ministers (Art. 164)"]),
        ("Legislative", ["Summons, prorogues; assent; ordinances (Art. 213)"]),
        ("Judicial", ["Pardon etc. for State-law offences (Art. 161)"]),
        ("Reservation of bills", ["May reserve a bill for the President (Art. 200)"]),
    ], cols=3, title="The Governor")

    g.chain("assent_flow", [
        ("Bill passed by the Assembly", ["Sent to the Governor"]),
        ("Governor chooses", ["Assent, withhold (return with message), or reserve for the President"]),
        ("If returned and passed again", ["Governor must assent (Article 200 proviso)"]),
    ], title="Governor and a State bill", note="In November 2025 the Supreme Court held that courts cannot fix timelines and there is no 'deemed assent', but a Governor cannot sit on a bill indefinitely.")

    g.cards("cm_card", [
        ("Appointment (Art. 164)", ["Governor appoints the leader who commands the Assembly's confidence"]),
        ("Collective responsibility", ["Council answers to the Assembly (Art. 164(2))"]),
        ("Size limit", ["At most 15% of the Assembly; at least 12 ministers (91st Amendment)"]),
        ("Link (Art. 167)", ["CM informs the Governor of Cabinet decisions"]),
    ], cols=2, title="Chief Minister and Council")

    g.table_svg("assembly_council", ["Feature", "Vidhan Sabha", "Vidhan Parishad"], [
        ["Existence", "Every State", "Six States at last count (AP, Telangana, Karnataka, Maharashtra, Bihar, UP)"],
        ["Size", "60 to 500 members (Art. 170)", "At most one-third of the Assembly; minimum 40 (Art. 171)"],
        ["Members", "Directly elected", "Indirectly elected and nominated"],
        ["Term", "Five years", "Permanent; one-third retire every second year"],
        ["Power", "Prevails; controls money bills", "Can delay an ordinary bill (3 months, then 1 month)"],
    ], [130, 270, 340], title="State Assembly and Council compared")

    g.chain("pr_flow", [
        ("Governor's report", ["Or the President's own satisfaction"]),
        ("Article 356 proclamation", ["President takes over State functions"]),
        ("Parliament approves", ["Within two months"]),
        ("Duration", ["Six months at a time; three years at most"]),
    ], title="President's Rule", note="S. R. Bommai (1994): the proclamation is open to judicial review, and a floor test, not the Governor's opinion, decides majority.")

    # ---------------- Topic 6: Federalism ----------------
    g.cards("fed_features", [
        ("Two levels", ["Union and State governments"]),
        ("Written constitution", ["Powers set out in the text"]),
        ("Division of powers", ["Seventh Schedule"]),
        ("Independent judiciary", ["Umpire in disputes"]),
        ("Rigid on federal matters", ["Some amendments need State ratification"]),
        ("Bicameral Parliament", ["Rajya Sabha represents States"]),
    ], cols=3, title="Federal features of the Constitution")

    g.cards("unitary_bias", [
        ("Strong Centre", ["Union has residuary power; Parliament can reshape States (Art. 3)"]),
        ("Single citizenship and integrated judiciary", ["One citizenship; one court hierarchy"]),
        ("Governor and Emergency", ["Centre appointed; President's Rule; All-India Services"]),
    ], cols=3, title="Unitary features")

    g.table_svg("seventh_schedule", ["List", "Who legislates", "Examples"], [
        ["Union List", "Parliament only (about 100 entries)", "Defence, foreign affairs, currency, railways, atomic energy"],
        ["State List", "State legislatures (about 60 entries)", "Police, public health, agriculture, local government"],
        ["Concurrent List", "Both; Union law prevails on conflict (about 50 entries)", "Education, forests, marriage, criminal law"],
        ["Residuary", "Parliament (Article 248)", "Subjects in no list, such as new kinds of tax"],
    ], [150, 280, 310], title="The Seventh Schedule")

    g.cards("legis_override", [
        ("Article 249", ["Rajya Sabha resolution by two-thirds: Parliament may legislate on a State subject in national interest"]),
        ("Article 250", ["During a national Emergency"]),
        ("Article 252", ["If two or more States ask Parliament to legislate"]),
        ("Article 253", ["To carry out treaties"]),
        ("Article 356", ["During President's Rule"]),
        ("Article 254", ["Repugnancy: Union law wins on a Concurrent subject (unless the State law has the President's assent)"]),
    ], cols=3, title="When Parliament can legislate on State matters")

    g.cards("admin_relations", [
        ("Articles 256-257", ["States must comply with Union laws; Union may give directions"]),
        ("Article 312", ["All-India Services shared by Union and States"]),
        ("Article 262", ["Parliament may settle inter-state river disputes"]),
        ("Article 263", ["Inter-State Council (set up 1990)"]),
        ("Article 258", ["Union may entrust functions to States, and the reverse"]),
        ("Zonal councils", ["Statutory bodies under the States Reorganisation Act 1956"]),
    ], cols=3, title="Administrative relations")

    g.table_svg("fin_relations", ["Item", "Rule", "Note"], [
        ["Tax powers", "Union and States tax different subjects (Seventh Schedule)", "GST is shared (101st Amendment, 2016)"],
        ["Finance Commission", "Set up every five years under Article 280", "Recommends how taxes are shared"],
        ["Devolution", "States receive 41% of the divisible pool", "Same 41% recommended by the 16th Finance Commission for 2026-31"],
        ["GST Council", "Article 279A; Union and States together", "Decides rates and rules; GST began 1 July 2017"],
        ["Grants-in-aid", "Article 275", "For States with special needs"],
    ], [150, 300, 290], title="Financial relations")

    g.timeline("fed_trends", [
        ("1969", "Rajamannar Committee (Tamil Nadu): more State autonomy"),
        ("1983-88", "Sarkaria Commission on Centre-State relations"),
        ("1990", "Inter-State Council set up"),
        ("2007-10", "Punchhi Commission"),
        ("2015", "NITI Aayog replaces the Planning Commission"),
        ("2017", "GST Council begins sharing fiscal decisions"),
    ], title="Centre-State relations: six milestones", h=300)
