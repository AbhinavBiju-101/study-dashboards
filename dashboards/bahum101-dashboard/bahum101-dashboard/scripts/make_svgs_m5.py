"""Module 5 diagrams -> templates/m5/svg/.  Run: python3 -I scripts/make_svgs_m5.py"""
import importlib.util, os, sys
here = os.path.dirname(os.path.abspath(__file__))
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(here, fn))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
g = load("make_svgs_m2", "make_svgs_m2.py")
g.OUT = os.path.join(here, "..", "templates", "m5", "svg"); os.makedirs(g.OUT, exist_ok=True)
g.ACCENT = "#0f766e"
g.PAL = ["#0f766e", "#9a3412", "#1e3a8a", "#5b3a8c", "#a16207", "#b4235a", "#1f6b45", "#0369a1", "#6b4423", "#7c3aed"]
load("m5_diagrams", "m5_diagrams.py").build(g)
print("wrote", len(os.listdir(g.OUT)), "svgs")
