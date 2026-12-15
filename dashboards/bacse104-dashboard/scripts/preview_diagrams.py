import pathlib, sys
from playwright.sync_api import sync_playwright
root = pathlib.Path(__file__).resolve().parent.parent
names = sys.argv[1:]
files = [root/"notes"/"diagrams"/f"{n}.svg" for n in names]
html = "<meta charset='utf-8'><body style='margin:0;background:#fffdf8'>" + "".join(f"<div style='width:640px;border-bottom:1px solid #ccc'>{f.read_text()}</div>" for f in files)
html = html.replace("<svg ", "<svg style='width:100%;height:auto;display:block' ")
tmp = root/"_preview.html"; tmp.write_text(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width":640,"height":800})
    pg.goto(tmp.as_uri()); pg.screenshot(path="/tmp/preview.png", full_page=True); b.close()
tmp.unlink()
