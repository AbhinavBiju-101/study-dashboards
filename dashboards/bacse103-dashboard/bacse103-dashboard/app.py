import json,os
from flask import Flask,render_template,abort
app=Flask(__name__)
D=os.path.dirname(__file__)
def syl(): return json.load(open(os.path.join(D,"data","syllabus.json")))
@app.route("/")
def dashboard(): return render_template("index.html",s=syl())
@app.route("/module/<int:n>")
def module(n):
    if n!=1: abort(404)
    return render_template("module1.html",s=syl(),m=syl()["modules"][0],current=1,total=1)
if __name__=="__main__": app.run(port=5103,debug=True)
