import json,sys,os
sys.path.insert(0,os.path.dirname(__file__))
from syllabus_spec import M1
m=dict(M1); T=[]
for t,title,s,subs in M1["topics"]:
    T.append(dict(id=f"m1-{t}",title=title,summary=s,excluded=False,subtopics=[dict(id=f"m1-{t}-{a}",title=b,summary=c) for a,b,c in subs]))
m["topics"]=T
json.dump({"modules":[m]},open(os.path.join(os.path.dirname(__file__),"..","data","syllabus.json"),"w"),indent=1)
