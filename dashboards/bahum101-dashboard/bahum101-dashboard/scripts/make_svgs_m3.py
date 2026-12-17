"""Module 3 diagrams -> templates/m3/svg/.  Run: python3 -I scripts/make_svgs_m3.py"""
import importlib.util, os, sys
here = os.path.dirname(os.path.abspath(__file__))
def load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(here, fn))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
g = load("make_svgs_m2", "make_svgs_m2.py")
g.OUT = os.path.join(here, "..", "templates", "m3", "svg"); os.makedirs(g.OUT, exist_ok=True)
g.ACCENT = "#1e3a8a"
g.PAL = ["#1e3a8a", "#9a3412", "#0f766e", "#5b3a8c", "#a16207", "#b4235a", "#1f6b45", "#0369a1", "#6b4423", "#7c3aed"]
load("m3_diagrams", "m3_diagrams.py").build(g)
print("wrote", len(os.listdir(g.OUT)), "svgs")
