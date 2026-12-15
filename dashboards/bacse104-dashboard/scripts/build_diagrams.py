import pathlib, importlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
out = pathlib.Path(__file__).resolve().parent.parent / "notes" / "diagrams"
out.mkdir(parents=True, exist_ok=True)
n = 0
for modname in ("diagrams_a", "diagrams_b", "diagrams_c", "diagrams_d", "diagrams_e", "diagrams_f", "diagrams_g"):
    try:
        mod = importlib.import_module(modname)
    except ModuleNotFoundError:
        continue
    for name, svg in mod.build().items():
        (out / f"{name}.svg").write_text(svg, encoding="utf-8"); n += 1
print("diagrams written:", n)
