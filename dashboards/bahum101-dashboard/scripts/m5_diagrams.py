"""Module 5 diagrams. build(g) is called by make_svgs_m5.py."""


def build(g):
    # ---------------- Topic 1: amendments ----------------
    g.cards("am_need", [
        ("Keep up with change", ["New needs such as GST, local government, digital life"]),
        ("Correct mistakes", ["Fix gaps found in practice"]),
        ("Add rights and institutions", ["Right to education, commissions, councils"]),
        ("Stay stable", ["Core rules need a high bar so they are not changed on a whim"]),
    ], cols=2, title="What an amendment process must balance")

    g.chain("am_procedure", [
        ("Bill introduced", ["In either House of Parliament only"]),
        ("Passed by special majority", ["In each House separately"]),
        ("States ratify", ["Only for federal provisions"]),
        ("President's assent", ["Must give it (24th Amendment)"]),
        ("Constitution changes", ["Article 368"]),
    ], title="Path of a Constitution amendment bill", note="No joint sitting is allowed for an amendment bill; each House must pass it.")

    g.table_svg("am_three_ways", ["Kind", "Majority needed", "Examples"], [
        ["1. Simple majority", "Ordinary law, outside Article 368", "New States (Arts. 2-4), Councils in States (Art. 169), citizenship, Fifth and Sixth Schedules"],
        ["2. Special majority", "Majority of total membership AND two-thirds present and voting, in each House", "Fundamental Rights, Directive Principles, most other provisions"],
        ["3. Special majority + States", "As above, plus ratification by at least half of the State legislatures", "President's election, Supreme Court and High Courts, Seventh Schedule, representation of States, Article 368 itself"],
    ], [190, 280, 270], title="Three ways to amend the Constitution")

    g.table_svg("am_majority_math", ["Test (Lok Sabha of 543)", "Number needed", "Why"], [
        ["Majority of total membership", "272", "More than half of 543 (271.5)"],
        ["Two-thirds present and voting, if 540 vote", "360", "540 x 2/3 = 360"],
        ["Two-thirds if all 543 vote", "362", "543 x 2/3 = 362 (rounded up)"],
        ["States, if 28 State legislatures", "14", "At least half of 28 (category 3 only)"],
    ], [300, 150, 290], title="Vote arithmetic for an amendment")

    g.table_svg("am_major", ["Amendment", "Year", "Main change"], [
        ["1st", "1951", "Ninth Schedule; restrictions on speech and property laws"],
        ["7th", "1956", "Reorganised States on linguistic lines"],
        ["24th, 25th", "1971", "Parliament's power to amend rights; Article 31C"],
        ["42nd", "1976", "'Mini-Constitution': Preamble words, Fundamental Duties"],
        ["44th", "1978", "Property no longer a fundamental right; Emergency safeguards"],
        ["52nd", "1985", "Anti-defection law (Tenth Schedule)"],
        ["61st", "1989", "Voting age lowered from 21 to 18"],
        ["73rd, 74th", "1992", "Panchayats and municipalities made constitutional"],
        ["86th", "2002", "Right to education (Article 21A)"],
        ["91st", "2003", "Limit on ministers; stronger anti-defection rule"],
        ["101st", "2016", "Goods and Services Tax; GST Council"],
        ["103rd", "2019", "10% for economically weaker sections"],
        ["106th", "2023", "One-third of seats for women (after delimitation)"],
    ], [130, 80, 530], title="Thirteen amendments worth knowing")

    g.cards("am_limits", [
        ("Procedure", ["Special majority; States for federal subjects; assent"]),
        ("Basic structure", ["Parliament cannot destroy it (Kesavananda Bharati, 1973)"]),
        ("Judicial review of amendments", ["Minerva Mills (1980) struck down clauses that barred review"]),
        ("Not by ordinary law", ["A change to the Constitution cannot be made by a simple Act"]),
    ], cols=2, title="Four limits on amending power")

    g.chain("am_ninth", [
        ("1951", ["First Amendment adds the Ninth Schedule for land-reform laws"]),
        ("Laws are placed in it", ["Shielded from challenge on Fundamental Rights"]),
        ("1973", ["Kesavananda: basic structure applies"]),
        ("2007: I. R. Coelho", ["Laws placed after 24 April 1973 can be tested against the basic structure"]),
    ], title="The Ninth Schedule", note="The shield was narrowed, not removed.")

    g.cards("am_assess", [
        ("For flexibility", ["Over a hundred amendments let the text adapt without a new Constitution"]),
        ("For caution", ["Amendments passed in a rush, or to override courts, weaken trust"]),
        ("Role of the Court", ["The basic structure doctrine balances change against stability"]),
        ("Role of the people", ["Referendums are not used in India; Parliament and States decide"]),
    ], cols=2, title="Assessing the amending power")

    # ---------------- Topic 2: judiciary ----------------
    g.stack("jud_pyramid", [
        ("Supreme Court of India", ["Apex court; Articles 124-147; guardian of the Constitution"]),
        ("High Courts (25)", ["Articles 214-231; Articles 226 and 227"]),
        ("District and sessions courts", ["Articles 233-237; civil and criminal trial courts"]),
        ("Subordinate courts", ["Civil judges, magistrates, family courts, Gram Nyayalayas"]),
    ], title="One integrated hierarchy", lw=500,
        side=["Also in the system", "Tribunals (Articles 323A, 323B) for service, tax and environment disputes.", "Appeals run upward to the Supreme Court."])

    g.cards("sc_composition", [
        ("Strength", ["34 judges including the Chief Justice (by Parliament's law, 2019)"]),
        ("Qualification (Art. 124(3))", ["Citizen; High Court judge for 5 years, or advocate for 10 years, or distinguished jurist"]),
        ("Retirement", ["At 65"]),
        ("Removal (Art. 124(4))", ["Address by each House: majority of total membership and two-thirds present and voting; proven misbehaviour or incapacity"]),
        ("Salary", ["Charged on the Consolidated Fund; cannot be cut during tenure (except in a financial emergency)"]),
        ("After retirement", ["Cannot practise before any court in India (Art. 124(7))"]),
    ], cols=3, title="The Supreme Court at a glance")

    g.timeline("collegium_timeline", [
        ("1981", "First Judges case: executive has primacy"),
        ("1993", "Second Judges case: Chief Justice's view has primacy; collegium"),
        ("1998", "Third Judges case: collegium of CJI and four senior judges"),
        ("2014", "99th Amendment and NJAC Act create a commission"),
        ("2015", "Fourth Judges case: NJAC struck down; collegium restored"),
    ], title="How judges came to be appointed", h=300)

    g.cards("sc_jurisdiction", [
        ("Original (Art. 131)", ["Disputes between the Union and States, and between States"]),
        ("Appellate (Arts. 132-136)", ["Constitutional, civil, criminal; special leave under Art. 136"]),
        ("Advisory (Art. 143)", ["President may seek the Court's opinion"]),
        ("Writ (Art. 32)", ["Enforces Fundamental Rights"]),
        ("Review (Art. 137)", ["The Court may review its own judgments; curative petition as last step"]),
        ("Complete justice (Art. 142)", ["Orders needed to do complete justice in a case"]),
    ], cols=3, title="Six kinds of Supreme Court jurisdiction")

    g.cards("hc_card", [
        ("Existence (Art. 214)", ["A High Court for each State (some serve more than one)"]),
        ("Judges (Art. 217)", ["Appointed by the President after consulting the CJI, the Governor and the HC Chief Justice; retire at 62"]),
        ("Writs (Art. 226)", ["For Fundamental Rights and any other legal purpose"]),
        ("Supervision (Art. 227)", ["Superintends all courts and tribunals in its area"]),
        ("Appeals", ["From district courts; to the Supreme Court"]),
        ("Number", ["25 High Courts at present"]),
    ], cols=3, title="High Courts")

    g.table_svg("sub_courts", ["Level", "Civil side", "Criminal side"], [
        ["District", "District Judge", "Sessions Judge"],
        ["Below district", "Senior Civil Judge; Civil Judge", "Chief Judicial Magistrate; Judicial Magistrates"],
        ["Special courts", "Family courts; consumer commissions", "Special courts for particular offences"],
        ["Village level", "Gram Nyayalayas (Act of 2008)", "Gram Nyayalayas (petty offences)"],
        ["Appointment (Art. 233)", "Governor, in consultation with the High Court", "Same"],
    ], [170, 280, 290], title="District and subordinate courts")

    g.cards("independence", [
        ("Secure tenure", ["Judges cannot be removed except by the special procedure"]),
        ("Fixed pay", ["Salary charged on the Consolidated Fund"]),
        ("No debate on conduct", ["Parliament may not discuss a judge's conduct except on removal (Art. 121)"]),
        ("Contempt power", ["Courts may punish contempt (Arts. 129, 215)"]),
        ("Separation (Art. 50)", ["State to separate the judiciary from the executive"]),
        ("Accountability", ["Judges (Inquiry) Act 1968; reasoned judgments; open courts"]),
    ], cols=3, title="Judicial independence and accountability")

    g.cards("access_cards", [
        ("Public interest litigation", ["Anyone may approach on behalf of those who cannot"]),
        ("Legal aid", ["Article 39A; Legal Services Authorities Act 1987"]),
        ("Lok Adalats", ["Settle disputes by agreement, without court fees"]),
        ("Gram Nyayalayas", ["Village courts for quick, local justice"]),
        ("Tribunals", ["Specialised and faster forums"]),
        ("E-courts", ["Online filing, case status and virtual hearings"]),
    ], cols=3, title="Six routes to justice")

    # ---------------- Topic 3: bodies ----------------
    g.table_svg("bodies_overview", ["Body", "Article", "Appointed by", "Removal"], [
        ["Election Commission", "324", "President", "CEC like an SC judge"],
        ["UPSC", "315-323", "President", "President, after Supreme Court inquiry"],
        ["State PSC", "315-323", "Governor", "President, after Supreme Court inquiry"],
        ["Finance Commission", "280", "President", "Appointed every five years"],
        ["CAG", "148", "President", "Like an SC judge"],
        ["Attorney General", "76", "President", "At the President's pleasure"],
        ["SC, ST, OBC Commissions", "338, 338A, 338B", "President", "Rules made under the Articles"],
    ], [200, 120, 150, 270], title="Constitutional bodies compared")

    g.cards("ec_card", [
        ("Article 324", ["Superintendence, direction and control of elections"]),
        ("Covers", ["Parliament, State Legislatures, offices of President and Vice-President"]),
        ("Not covered", ["Panchayat and municipal elections: State Election Commissions (Arts. 243K, 243ZA)"]),
        ("Tenure", ["Six years or age 65, whichever is earlier"]),
        ("Functions", ["Electoral rolls, delimitation orders, party registration, Model Code of Conduct"]),
        ("Removal", ["CEC removable like a Supreme Court judge"]),
    ], cols=3, title="Election Commission of India")

    g.chain("ec_appoint", [
        ("Before 2023", ["President appointed on the Government's advice"]),
        ("March 2023", ["Anoop Baranwal: Court directs a panel of PM, Leader of Opposition and CJI until Parliament legislates"]),
        ("December 2023", ["Parliament's Act: panel of PM, a Union Cabinet minister, Leader of Opposition"]),
    ], title="How Election Commissioners are chosen", note="The 2023 Act's composition is debated; check the latest position.")

    g.cards("psc_cards", [
        ("Union and State Commissions", ["UPSC for the Union; one for each State"]),
        ("Members", ["Appointed by the President (UPSC) or Governor (State PSC)"]),
        ("Term", ["Six years or age 65, whichever is earlier"]),
        ("Functions", ["Conduct recruitment examinations; advise on service matters (Art. 320)"]),
        ("Removal", ["By the President, after a Supreme Court inquiry finds misbehaviour"]),
        ("Report", ["Annual report laid before the legislature"]),
    ], cols=3, title="Public Service Commissions")

    g.table_svg("cag_ag", ["Point", "CAG (Art. 148)", "Attorney General (Art. 76)"], [
        ["Job", "Audits Union and State accounts", "Chief legal adviser to the Government"],
        ["Appointed by", "President", "President"],
        ["Qualification", "No stated qualification", "Fit to be a Supreme Court judge"],
        ["Tenure", "Six years or age 65", "At the President's pleasure"],
        ["Removal", "Like a Supreme Court judge", "No special procedure"],
        ["Link to Parliament", "Reports go to the Public Accounts Committee", "May speak in Parliament but not vote"],
    ], [150, 290, 300], title="CAG and Attorney General compared")

    g.cards("commissions_card", [
        ("National Commission for Scheduled Castes", ["Article 338; investigates safeguards"]),
        ("National Commission for Scheduled Tribes", ["Article 338A (89th Amendment, 2003)"]),
        ("National Commission for Backward Classes", ["Article 338B (102nd Amendment, 2018)"]),
        ("National Commission for Minorities", ["Statutory (1992), not constitutional"]),
        ("NHRC", ["Statutory (1993)"]),
        ("Women's Commission", ["Statutory (1990)"]),
    ], cols=3, title="National commissions: constitutional and statutory")

    g.table_svg("statutory_table", ["Body", "Created by", "Year", "Main job"], [
        ["NHRC", "Protection of Human Rights Act", "1993", "Inquire into human-rights violations"],
        ["Central Information Commission", "Right to Information Act", "2005", "Hear appeals on information requests"],
        ["Central Vigilance Commission", "CVC Act", "2003", "Oversee corruption cases in the Government"],
        ["Lokpal", "Lokpal and Lokayuktas Act", "2013", "Inquire into corruption by high officials"],
    ], [200, 210, 70, 260], title="Four statutory bodies")

    # ---------------- Topic 4: social justice ----------------
    g.cards("social_basis", [
        ("Preamble", ["Social, economic and political justice; equality of status and opportunity"]),
        ("Article 15(4), (5), (6)", ["Special provisions for backward classes, SC/ST and EWS"]),
        ("Article 16(4), (4A), (6)", ["Reservation in public employment"]),
        ("Article 46", ["State to promote the interests of weaker sections"]),
        ("Article 335", ["Claims of SC/ST considered consistently with efficiency"]),
        ("Articles 330, 332, 243D, 243T", ["Reserved seats in legislatures and local bodies"]),
    ], cols=3, title="Where social justice sits in the Constitution")

    g.bars("social_percent", ["SC", "ST", "OBC", "EWS"], [15, 7.5, 27, 10],
           "Reservation in central government jobs and admissions (percent of seats)", unit="%",
           note="Together about 59.5%, which is above the 50% guideline; the EWS quota was upheld in 2022.")

    g.cards("sc_st_card", [
        ("Articles 341 and 342", ["President lists castes and tribes; only Parliament may alter the list"]),
        ("Reserved seats", ["Lok Sabha and Assemblies (Arts. 330, 332), extended to 2030 by the 104th Amendment"]),
        ("Fifth and Sixth Schedules", ["Administration of tribal areas"]),
        ("Protection of Civil Rights Act 1955", ["Punishes untouchability practices"]),
        ("SC/ST (Prevention of Atrocities) Act 1989", ["Special offences and courts"]),
        ("Forest Rights Act 2006", ["Recognises rights of forest dwellers"]),
    ], cols=3, title="Scheduled Castes and Scheduled Tribes")

    g.timeline("obc_timeline", [
        ("1953", "Kalelkar Commission: first backward classes report"),
        ("1980", "Mandal Commission report (set up 1979): 27% for OBC"),
        ("1990", "Mandal recommendation implemented in central jobs"),
        ("1992", "Indra Sawhney: 27% upheld with conditions"),
        ("2018", "102nd Amendment: constitutional status for the commission"),
        ("2021", "105th Amendment: States may list their own OBCs"),
    ], title="Other Backward Classes: six milestones", h=300)

    g.cards("indra_cards", [
        ("27% for OBC upheld", ["Reservation for backward classes in jobs is valid"]),
        ("50% ceiling", ["Total reservation should not exceed 50% in the ordinary case"]),
        ("Creamy layer", ["Prosperous OBC families excluded from reservation"]),
        ("No reservation in promotion", ["Later reversed for SC/ST by the 77th Amendment (1995)"]),
    ], cols=2, title="What Indra Sawhney (1992) decided")

    g.table_svg("ews_women", ["Group", "Provision", "Share"], [
        ["Economically weaker sections", "Articles 15(6), 16(6) (103rd Amendment, 2019); income and asset tests", "10% of seats and jobs"],
        ["Women in panchayats", "Article 243D (73rd Amendment, 1992)", "At least one-third of seats; some States give half"],
        ["Women in municipalities", "Article 243T (74th Amendment, 1992)", "At least one-third of seats"],
        ["Women in Lok Sabha and Assemblies", "106th Amendment, 2023 (Nari Shakti Vandan Adhiniyam)", "One-third, to apply after delimitation"],
    ], [200, 350, 190], title="EWS and women")

    g.timeline("limits_timeline", [
        ("1992", "Indra Sawhney: 50% guideline; creamy layer for OBC"),
        ("2006", "M. Nagaraj: promotions need data on backwardness and representation"),
        ("2018", "Jarnail Singh: data on backwardness is not needed for SC/ST in promotion"),
        ("2022", "Janhit Abhiyan: EWS quota upheld by 3 to 2"),
        ("2024", "State of Punjab v. Davinder Singh: sub-classification of SCs allowed"),
    ], title="Limits and debates: five judgments", h=300)

    g.cards("welfare_cards", [
        ("MGNREGA (2005)", ["Up to 100 days of paid work per rural household; Article 41"]),
        ("National Food Security Act (2013)", ["Subsidised grain for a large share of the population; Article 47"]),
        ("Right to Education Act (2009)", ["Free education 6-14; 25% seats for weaker sections in private schools"]),
        ("Ayushman Bharat PM-JAY (2018)", ["Health cover for poorer families; Article 47"]),
        ("Direct benefit transfer", ["Payments straight to bank accounts to cut leakage"]),
        ("Social security pensions", ["Old-age, widow and disability pensions"]),
    ], cols=3, title="Welfare schemes and the Directive Principles")

    g.chain("poona_pact", [
        ("1932: Communal Award", ["Separate electorates also for the Depressed Classes"]),
        ("Gandhi's fast", ["Protest against separate electorates"]),
        ("24 Sept 1932: Poona Pact", ["Joint electorates with reserved seats (148 against 71 offered)"]),
        ("1950", ["Reserved seats and later job quotas enter the Constitution"]),
    ], title="From the Poona Pact to reservation")

    g.cards("debate_cards", [
        ("For", ["Corrects historic exclusion; makes equality of opportunity real; builds representation"]),
        ("Against", ["Merit, efficiency and caste identity concerns; benefits may reach only some within a group"]),
        ("Middle path", ["Creamy layer, sub-classification, wider public goods such as schools and health"]),
        ("Elsewhere", ["United States: affirmative action in admissions curtailed by the Supreme Court in 2023"]),
    ], cols=2, title="Arguments in the debate")
