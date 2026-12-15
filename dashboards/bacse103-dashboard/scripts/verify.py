import sys,os,re,json
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from app import app
c=app.test_client()
for r in ["/","/formulas"]+[f"/module/{i}" for i in range(1,7)]: assert c.get(r).status_code==200,r
assert c.get("/module/9").status_code==404

s=json.load(open(os.path.join(os.path.dirname(__file__),"..","data","syllabus.json")))
for m in s["modules"]:
    page=c.get(f"/module/{m['n']}").get_data(as_text=True)
    ids=re.findall(r'id="([^"]+)"',page); assert len(ids)==len(set(ids)),"dup ids"
    for t in m["topics"]:
        assert t["id"] in ids,t["id"]
        for u in t["subtopics"]: assert u["id"] in ids,u["id"]
home=c.get("/").get_data(as_text=True); assert home.count("<details")>=6
import json as _j
qb=_j.load(open(os.path.join(os.path.dirname(__file__),"..","data","quiz_bank.json"),encoding="utf-8"))
for m in s["modules"]:
    for t in m["topics"]:
        for u in t["subtopics"]:
            qs=qb[str(m["n"])][u["id"]]["questions"];assert sum(q["set"]==1 for q in qs)>=5 and sum(q["set"]==2 for q in qs)>=5,u["id"]
            assert all(len(q["options"])==4 and 0<=q["answer"]<4 for q in qs)
assert c.get("/quiz").status_code==200
r=c.post("/quiz/start",data={"topics":["1:m1-numrep-base","3:m3-mult-booth"],"count":"6","sets":["1","2"],"levels":["Remember","Apply"],"backtracking":"on"})
assert r.status_code==200 and b"BACSE103 Quiz" in r.data
r=c.post("/quiz/start",data={"count":"5"});assert r.status_code==302
print("quiz ok")
print("verify ok; anchors:",len(ids))
