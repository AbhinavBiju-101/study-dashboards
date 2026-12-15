import os
L={'def':'DEFINITION','ex':'WORKED EXAMPLE','why':'WHY','mis':'MISCONCEPTION'}
root=os.path.join(os.path.dirname(__file__),'..','templates');cur=None;out={}
for line in open(os.path.join(os.path.dirname(__file__),'content_extra.txt'),encoding='utf-8'):
    line=line.rstrip('\n')
    if line.startswith('=== '): cur=line[4:].strip();out[cur]=[];continue
    if not line.strip(): continue
    k,_,t=line.partition(':: ');t=t.replace('⏎','\n')
    out[cur].append(f'<p>{t}</p>' if k=='p' else t if k=='raw' else f'<div class="box {k}"><span class="label">{L[k]}</span>{t}</div>')
for p,parts in out.items(): open(os.path.join(root,p+'.html'),'w',encoding='utf-8').write('\n'.join(parts)+'\n')
print(len(out),'fragments')
