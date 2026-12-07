import math
N=[0];REG=[]
def S(w,h,body,label):
    N[0]+=1;i=N[0];body=body.replace('ARR',f'arr{i}')
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><defs><marker id="arr{i}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="#444"/></marker></defs>'+body+'</svg>')
def T(x,y,t,fs=12,a='middle',fill='#222',b=False,i=False):
    ls=str(t).split('\n');o=f'<text x="{x}" y="{y}" font-size="{fs}" text-anchor="{a}" fill="{fill}"'+(' font-weight="bold"' if b else '')+(' font-style="italic"' if i else '')+'>'
    for k,l in enumerate(ls):
        l=l.replace('&','&amp;').replace('<','&lt;')
        o+=f'<tspan x="{x}" dy="{0 if k==0 else fs*1.2}">{l}</tspan>'
    return o+'</text>'
def R(x,y,w,h,t='',f='#fff',fs=12,rx=5,s='#333',sw=2,b=False):
    n=len(str(t).split('\n')) if t else 0
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'+(T(x+w/2,y+h/2-(n-1)*fs*0.6+fs*0.35,t,fs,b=b) if t else '')
def Ci(cx,cy,r,t='',f='#fff',fs=12,s='#333',sw=2):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'+(T(cx,cy+fs*0.35-(len(t.split(chr(10)))-1)*fs*0.6,t,fs) if t else '')
def P(pts,c='#444',arrow=False,d=False,w=2):
    p=' '.join(f'{x},{y}' for x,y in pts)
    return f'<polyline points="{p}" fill="none" stroke="{c}" stroke-width="{w}"'+(' stroke-dasharray="5 4"' if d else '')+(' marker-end="url(#ARR)"' if arrow else '')+'/>'
def A(x1,y1,x2,y2,c='#444',d=False,w=2): return P([(x1,y1),(x2,y2)],c,True,d,w)
def Dt(x,y): return f'<circle cx="{x}" cy="{y}" r="3" fill="#444"/>'
def Q(x1,y1,cx,cy,x2,y2,c='#444',arrow=True,d=False):
    return f'<path d="M{x1} {y1} Q{cx} {cy} {x2} {y2}" fill="none" stroke="{c}" stroke-width="2"'+(' stroke-dasharray="5 4"' if d else '')+(' marker-end="url(#ARR)"' if arrow else '')+'/>'
def G(k,x,y,label=True):
    s='#333';o=''
    if k in('and','nand'):
        o=f'<path d="M{x} {y} H{x+23} A20 20 0 0 1 {x+23} {y+40} H{x} Z" fill="#fff" stroke="{s}" stroke-width="2"/>';ex=x+43
    elif k in('or','nor','xor','xnor'):
        o=f'<path d="M{x} {y} Q{x+28} {y} {x+46} {y+20} Q{x+28} {y+40} {x} {y+40} Q{x+12} {y+20} {x} {y}Z" fill="#fff" stroke="{s}" stroke-width="2"/>';ex=x+46
        if k in('xor','xnor'): o+=f'<path d="M{x-6} {y} Q{x+6} {y+20} {x-6} {y+40}" fill="none" stroke="{s}" stroke-width="2"/>'
    elif k=='not':
        o=f'<path d="M{x} {y+5} L{x+30} {y+20} L{x} {y+35}Z" fill="#fff" stroke="{s}" stroke-width="2"/>';ex=x+30
    if k in('nand','nor','xnor','not'):
        o+=f'<circle cx="{ex+4}" cy="{y+20}" r="4" fill="#fff" stroke="{s}" stroke-width="2"/>';ex+=8
    o+=f'<line x1="{ex}" y1="{y+20}" x2="{x+50}" y2="{y+20}" stroke="{s}" stroke-width="2"/>'
    if k=='not': return o,(x,y+20),None,(x+50,y+20)
    return o,(x,y+10),(x,y+30),(x+50,y+20)
def fig(frag,name,cap):
    def deco(fn):
        REG.append((frag,name,cap,fn));return fn
    return deco
def Pz(x,y,l=''): return f'<circle cx="{x}" cy="{y}" r="2" fill="#444"/>'

def D(x,y,w,h,t='',f='#fff',fs=12):
    return f'<polygon points="{x},{y-h/2} {x+w/2},{y} {x},{y+h/2} {x-w/2},{y}" fill="{f}" stroke="#333" stroke-width="2"/>'+T(x,y+fs*0.35-(len(t.split(chr(10)))-1)*fs*0.6,t,fs)
