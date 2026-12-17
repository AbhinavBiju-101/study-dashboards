import json,pathlib,random
from flask import Flask,render_template,abort,flash,redirect,request,url_for
app=Flask(__name__)
app.secret_key="bahum110-local-dev-key"  # flash messages only; local tool
S=json.loads((pathlib.Path(__file__).parent/"data/syllabus.json").read_text())
@app.route("/")
def index(): return render_template("index.html",mods=S["modules"])
@app.route("/module/<int:n>")
def module(n):
    if n not in (1,2,3,4,5): abort(404)
    return render_template(f"module{n}.html",m=S["modules"][n-1])
QUIZ_BANK=json.loads((pathlib.Path(__file__).parent/"data/quiz_bank.json").read_text())
DK=["#204a37","#1f4d70","#64346a","#774520","#7c2f33"]
WEEKS={m["n"]:{"title":m["title"],"accent":m["color"],"accent_dk":DK[m["n"]-1]} for m in S["modules"]}
@app.route("/quiz")
def quiz_setup():
    weeks=[]
    for n in sorted(WEEKS):
        ts=[{"id":t,"label":e["label"],"count":len(e["questions"])} for t,e in sorted(QUIZ_BANK[str(n)].items(),key=lambda x:int(x[0][1:]))]
        weeks.append({"num":n,**WEEKS[n],"topics":ts,"total_available":sum(t["count"] for t in ts)})
    return render_template("quiz_setup.html",weeks=weeks,grand_total=sum(w["total_available"] for w in weeks))
@app.route("/quiz/start",methods=["POST"])
def quiz_start():
    selected=request.form.getlist("topics");back=request.form.get("backtracking")=="on"
    try: req=int(request.form.get("count",10))
    except ValueError: req=10
    pool=[]
    for tok in selected:
        if ":" not in tok: continue
        w,t=tok.split(":",1)
        if w not in QUIZ_BANK or t not in QUIZ_BANK[w]: continue
        e=QUIZ_BANK[w][t]
        for i,q in enumerate(e["questions"]):
            pool.append({"key":f"{w}-{t}-{i}","week":int(w),"topic_id":t,"topic_label":e["label"],"level":q["level"],"q":q["q"],"options":q["options"],"answer":q["answer"]})
    if not pool:
        flash("Pick at least one subtopic before starting the quiz.");return redirect(url_for("quiz_setup"))
    qs=[]
    for q in random.sample(pool,max(1,min(req,len(pool)))):
        order=list(range(len(q["options"])));random.shuffle(order)
        qs.append({**q,"options":[q["options"][i] for i in order],"answer":order.index(q["answer"])})
    return render_template("quiz_run.html",questions=qs,pool_size=len(pool),requested_count=req,selected_topics=selected,backtracking=back,week_titles={n:WEEKS[n]["title"] for n in WEEKS})
if __name__=="__main__": app.run(port=5006)
