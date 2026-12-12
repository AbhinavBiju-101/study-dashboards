import json,os
from flask import Flask,render_template,abort,request,flash,redirect,url_for
import random
app=Flask(__name__)
app.secret_key="bacse103-local"
D=os.path.dirname(__file__)
def syl(): return json.load(open(os.path.join(D,"data","syllabus.json")))
@app.route("/")
def dashboard(): return render_template("index.html",s=syl())
@app.route("/formulas")
def formulas(): return render_template("formulas.html",current=None)
@app.route("/module/<int:n>")
def module(n):
    s=syl();ms=s["modules"]
    if n<1 or n>len(ms): abort(404)
    return render_template("module.html",s=s,m=ms[n-1],current=n,total=len(ms),prev_num=n-1 if n>1 else None,next_num=n+1 if n<len(ms) else None)
with open(os.path.join(D,"data","quiz_bank.json"),encoding="utf-8") as _f: QUIZ_BANK=json.load(_f)
LEVELS=["Remember","Understand","Apply","Analyze","Evaluate","Create"]
@app.route("/quiz")
def quiz_setup():
    mods=[]
    for m in syl()["modules"]:
        tops=[]
        for t in m["topics"]:
            for u in t["subtopics"]:
                e=QUIZ_BANK[str(m["n"])][u["id"]];c={}
                for q in e["questions"]: c.setdefault(str(q["set"]),{}).setdefault(q["level"],0);c[str(q["set"])][q["level"]]+=1
                tops.append({"id":u["id"],"label":e["label"],"group":e["group"],"count":len(e["questions"]),"counts":c})
        mods.append({"num":m["n"],"title":m["title"],"accent":m["color"],"accent_dk":m["accent_dk"],"topics":tops,"total_available":sum(x["count"] for x in tops)})
    return render_template("quiz_setup.html",weeks=mods,grand_total=sum(x["total_available"] for x in mods))
@app.route("/quiz/start",methods=["POST"])
def quiz_start():
    selected=request.form.getlist("topics");back=request.form.get("backtracking")=="on"
    sets=set(request.form.getlist("sets")) or {"1","2"};lvs=set(request.form.getlist("levels")) or set(LEVELS)
    try: requested=int(request.form.get("count",10))
    except ValueError: requested=10
    pool=[]
    for tok in selected:
        if ":" not in tok: continue
        mn,sid=tok.split(":",1)
        if mn not in QUIZ_BANK or sid not in QUIZ_BANK[mn]: continue
        e=QUIZ_BANK[mn][sid]
        for i,q in enumerate(e["questions"]):
            if str(q["set"]) in sets and q["level"] in lvs:
                pool.append({"key":f"{mn}-{sid}-{i}","week":int(mn),"topic_id":sid,"topic_label":e["label"],"level":q["level"],"q":q["q"],"options":q["options"],"answer":q["answer"]})
    if not pool:
        flash("Pick at least one subtopic (and keep at least one set and level ticked) before starting.");return redirect(url_for("quiz_setup"))
    chosen=random.sample(pool,max(1,min(requested,len(pool))));out=[]
    for q in chosen:
        order=list(range(len(q["options"])));random.shuffle(order)
        out.append({**q,"options":[q["options"][i] for i in order],"answer":order.index(q["answer"])})
    titles={m["n"]:m["title"] for m in syl()["modules"]}
    return render_template("quiz_run.html",questions=out,pool_size=len(pool),requested_count=requested,selected_topics=selected,backtracking=back,week_titles=titles)
if __name__=="__main__": app.run(port=5103,debug=True)
