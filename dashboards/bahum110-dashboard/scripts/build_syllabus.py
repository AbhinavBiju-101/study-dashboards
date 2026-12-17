import json,pathlib
T=[("Concept and context",[("Definition","Meeting today's needs while protecting tomorrow's."),("Brief history","From Silent Spring to the 2030 Agenda."),("Growth and development","More output versus better lives.")]),
("Sustainable development",[("Economic, environment and social aspects","Three pillars and their trade-offs.")]),
("Sustainable Development Goals",[("The 17 SDGs","The goals, grouped into five Ps."),("India: prospects, achievements, challenges","Two indices and how to read them."),("Local Sustainable Development Goals","Nine themes for panchayats.")]),
("Climate conventions",[("International conventions on climate change","UNFCCC, Kyoto, Paris and recent COPs.")])]
topics=[{"id":f"m1-{i}","title":t,"summary":", ".join(s[0] for s in ss),"excluded":False,"subtopics":[{"id":f"m1-{i}-{j}","title":a,"summary":b} for j,(a,b) in enumerate(ss,1)]} for i,(t,ss) in enumerate(T,1)]
X={1:["Roots of the idea","Population, affluence, technology"],2:["Weak and strong sustainability","Carrying capacity and sustainable yield","Tragedy of the commons","Footprint and planetary boundaries","Environmental Kuznets curve"],3:["Measuring development: HDI"],4:["Greenhouse effect and responses","From Kyoto to Paris","Other environmental agreements"]}
for i,t in enumerate(topics,1):
    for a in X[i]: t["subtopics"].append({"id":f"m1-{i}-{len(t['subtopics'])+1}","title":a,"summary":"Extra: beyond the syllabus wording."})
E="Extra: beyond the syllabus wording."
M2=[("Economy and education",[("Nexus and contradictions","How each shapes, and strains, the other.")]),
("Education for sustainability",[("Role of education in sustainable development","SDG 4.7 and four pillars of learning."),("Education and media for sustainable societies","Agenda-setting, false balance, greenwashing."),("Education for climate action","From knowledge to behaviour.")]),
("Green technology and green economy",[("Green technology","Life-cycle thinking."),("Green tribunals","The National Green Tribunal."),("Green economy: employment and social protection","Green jobs and just transition."),("Circular economy",E)]),
("Carbon",[("Carbon neutrality","Neutrality, net zero and offsets."),("Carbon footprinting","Scopes and calculation."),("Carbon pricing and markets",E)])]
t2=[{"id":f"m2-{i}","title":t,"summary":", ".join(s[0] for s in ss),"excluded":False,"subtopics":[{"id":f"m2-{i}-{j}","title":a,"summary":b} for j,(a,b) in enumerate(ss,1)]} for i,(t,ss) in enumerate(M2,1)]
M3=[("Human rights",[("Foundations of human rights",E),("Migrants and refugees","Who moves, why, and what protection applies."),("Human trafficking","Act, means, purpose; prevention.")]),
("Children's rights",[("Rights, prevention and protection","UNCRC and Indian safeguards.")]),
("Gender and discrimination",[("Gender equality and inequality","Sex, gender, equality and equity."),("Forms of discrimination and suppression","Direct, indirect, systemic; caste, disability and more."),("LGBTQ+ and sustainable development","Terms, law and inclusion.")])]
t3=[{"id":f"m3-{i}","title":t,"summary":", ".join(s[0] for s in ss),"excluded":False,"subtopics":[{"id":f"m3-{i}-{j}","title":a,"summary":b} for j,(a,b) in enumerate(ss,1)]} for i,(t,ss) in enumerate(M3,1)]
M4=[("Nature and people",[("Habitat, control and conflict","Who lives there, who decides, why they clash.")]),
("Indigenous groups",[("Demography of indigenous groups","World and India, tribes and PVTGs."),("Indigenous knowledge and practices","Living knowledge with examples.")]),
("Managing natural resources",[("Natural resource management","State, market and community."),("Forest rights and environmental justice",E),("Challenges and opportunities for sustainability","Pressures and ways forward.")])]
t4=[{"id":f"m4-{i}","title":t,"summary":", ".join(s[0] for s in ss),"excluded":False,"subtopics":[{"id":f"m4-{i}-{j}","title":a,"summary":b} for j,(a,b) in enumerate(ss,1)]} for i,(t,ss) in enumerate(M4,1)]
M5=[("Resource challenges",[("Food security","Four dimensions, world and India."),("Agricultural distress","Causes and responses."),("Water scarcity","Physical, economic and seasonal."),("Energy","Access, mix and transition.")]),
("Development pressures",[("Impact of globalization","Gains and costs."),("Rapid urbanization and slums","Why slums form and how to improve them.")]),
("Ways forward",[("Innovation and technologies","What technology can and cannot do."),("Case studies","Lessons from Indian and global cases."),("Ethics and culture for a sustainable future","Justice, care and restraint.")])]
t5=[{"id":f"m5-{i}","title":t,"summary":", ".join(s[0] for s in ss),"excluded":False,"subtopics":[{"id":f"m5-{i}-{j}","title":a,"summary":b} for j,(a,b) in enumerate(ss,1)]} for i,(t,ss) in enumerate(M5,1)]
names=["Understanding Sustainability","Education and Economy","Discrimination and Sustainability","Ecology and Indigenous Groups","Sustainability Debates: Global and Indian"]
mods=[{"n":n,"key":f"m{n}","title":t,"short":t,"hours":h,"color":c,"scope":"ready" if n<6 else "later","syllabus":"","topics":{1:topics,2:t2,3:t3,4:t4,5:t5}.get(n,[])} for n,(t,h,c) in enumerate(zip(names,[8,9,9,8,9],["#2f7d4f","#2b6c99","#8a4b8f","#a5652a","#a83f45"]),1)]
for m in mods:
    n=m["n"]; C={1: ['Case: the shrinking Aral Sea', 'Case: Bhopal, 1984', 'Doughnut economics'], 2: ['Case: Vellore tanneries', 'Case: closing a coal town', 'Decoupling'], 3: ['Case: manual scavenging', 'Case: when the island goes under', 'The care economy'], 4: ['Case: Mendha Lekha', 'Case: tigers and people', 'Ecosystem services'], 5: ['Case: Punjab’s groundwater', 'Case: Cape Town’s Day Zero', 'Water–energy–food nexus']}
    m["topics"].append({"id":f"m{n}-9","title":"Case files and debates","summary":"Extra: cases, arguments and discussion questions.","excluded":False,"subtopics":[{"id":f"m{n}-9-{j}","title":t,"summary":"Extra: beyond the syllabus wording."} for j,t in enumerate(C[n],1)]})
pathlib.Path(__file__).parents[1].joinpath("data/syllabus.json").write_text(json.dumps({"modules":mods},indent=1))
