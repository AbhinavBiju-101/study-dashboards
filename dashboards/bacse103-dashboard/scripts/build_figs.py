import os,sys,importlib,re
sys.path.insert(0,os.path.dirname(__file__))
import figlib
mods=[m[:-3] for m in sorted(os.listdir(os.path.dirname(__file__))) if m.startswith('diagrams_m') and m.endswith('.py')]
root=os.path.join(os.path.dirname(__file__),'..','templates')
os.makedirs(os.path.join(root,'figs'),exist_ok=True)
for m in mods: importlib.import_module(m)
for frag,name,cap,fn in figlib.REG:
    svg=fn();open(os.path.join(root,'figs',f'{name}.svg'),'w').write(svg)
    p=os.path.join(root,frag+'.html');s=open(p).read();tag=f"figs/{name}.svg"
    if tag in s: continue
    block=f'<figure>{{% include \'{tag}\' %}}<figcaption>{cap}</figcaption></figure>\n'
    i=s.find('<div class="box ex"')
    s=(s[:i]+block+s[i:]) if i>=0 else s+'\n'+block
    open(p,'w').write(s)
print(len(figlib.REG),'figures')
