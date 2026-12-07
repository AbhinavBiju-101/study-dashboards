import json,os
from flask import Flask,render_template,abort
app=Flask(__name__)
D=os.path.dirname(__file__)
def syl(): return json.load(open(os.path.join(D,"data","syllabus.json")))
@app.route("/")
def dashboard(): return render_template("index.html",s=syl())
@app.route("/module/<int:n>")
def module(n):
    s=syl();ms=s["modules"]
    if n<1 or n>len(ms): abort(404)
    return render_template("module.html",s=s,m=ms[n-1],current=n,total=len(ms),prev_num=n-1 if n>1 else None,next_num=n+1 if n<len(ms) else None)
if __name__=="__main__": app.run(port=5103,debug=True)
