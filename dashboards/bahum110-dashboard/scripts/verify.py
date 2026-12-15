import sys,re,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]))
from app import app,S
c=app.test_client()
assert c.get("/").status_code==200
for n in (1,2,3,4,5):
    r=c.get(f"/module/{n}");assert r.status_code==200
    ids=re.findall(r' id="([^"]+)"',r.text);assert len(ids)==len(set(ids))
    for t in S["modules"][n-1]["topics"]:
        for x in [t]+t["subtopics"]: assert x["id"] in ids,x["id"]
    print("OK module",n,len(ids))
