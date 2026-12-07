import json,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from syllabus_spec import MODULES
out=[]
for M in MODULES:
    m=dict(M);n=M["n"];T=[]
    for t,title,s,subs in M["topics"]:
        T.append(dict(id=f"m{n}-{t}",title=title,summary=s,excluded=False,subtopics=[dict(id=f"m{n}-{t}-{a}",title=b,summary=c) for a,b,c in subs]))
    m["topics"]=T;out.append(m)
json.dump({"modules":out},open(os.path.join(os.path.dirname(__file__),"..","data","syllabus.json"),"w"),indent=1)
