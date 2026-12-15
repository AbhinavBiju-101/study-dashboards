import json, pathlib
from flask import Flask, render_template, abort

BASE = pathlib.Path(__file__).parent
app = Flask(__name__)

def load():
    return json.loads((BASE / "data" / "syllabus.json").read_text(encoding="utf-8"))

@app.context_processor
def inject():
    s = load()
    return dict(course=s, modules=s["modules"])

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/module/<int:n>")
def module(n):
    mods = load()["modules"]
    m = next((x for x in mods if x["n"] == n), None)
    if not m:
        abort(404)
    prev_m = next((x for x in mods if x["n"] == n - 1), None)
    next_m = next((x for x in mods if x["n"] == n + 1), None)
    tpl = f"module{n}.html" if m["built"] else "module_stub.html"
    return render_template(tpl, m=m, prev_m=prev_m, next_m=next_m)

@app.route("/quiz")
def quiz():
    return render_template("quiz_none.html")

if __name__ == "__main__":
    app.run(debug=True, port=5105)
