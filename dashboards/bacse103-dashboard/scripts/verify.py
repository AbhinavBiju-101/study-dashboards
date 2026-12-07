import sys,os,re,json
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from app import app
c=app.test_client()
for r in ["/"]+[f"/module/{i}" for i in range(1,7)]: assert c.get(r).status_code==200,r
assert c.get("/module/9").status_code==404

s=json.load(open(os.path.join(os.path.dirname(__file__),"..","data","syllabus.json")))
for m in s["modules"]:
    page=c.get(f"/module/{m['n']}").get_data(as_text=True)
    ids=re.findall(r'id="([^"]+)"',page); assert len(ids)==len(set(ids)),"dup ids"
    for t in m["topics"]:
        assert t["id"] in ids,t["id"]
        for u in t["subtopics"]: assert u["id"] in ids,u["id"]
home=c.get("/").get_data(as_text=True); assert home.count("<details")>=6
print("verify ok; anchors:",len(ids))
