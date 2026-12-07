import sys,os,re,json
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from app import app
c=app.test_client()
for r in ["/","/module/1"]: assert c.get(r).status_code==200,r
assert c.get("/module/2").status_code==404
page=c.get("/module/1").get_data(as_text=True)
ids=re.findall(r'id="([^"]+)"',page); assert len(ids)==len(set(ids)),"dup ids"
s=json.load(open(os.path.join(os.path.dirname(__file__),"..","data","syllabus.json")))
for t in s["modules"][0]["topics"]:
    assert t["id"] in ids,t["id"]
    for u in t["subtopics"]: assert u["id"] in ids,u["id"]
home=c.get("/").get_data(as_text=True); assert home.count("<details")>=6
print("verify ok; anchors:",len(ids))
