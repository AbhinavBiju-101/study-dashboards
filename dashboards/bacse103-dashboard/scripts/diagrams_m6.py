from figlib import *
@fig('m6/m6-power-dynamic','pwr',"<b>Notice:</b> if voltage must fall with frequency, power falls as f³. At 0.8× frequency, power is only 0.512×, so two cores at 0.8× give 1.6× throughput for about 1.02× power.")
def _():
    X=lambda f:90+f*380;Y=lambda p:190-p*170
    b=P([(90,190),(490,190)])+P([(90,190),(90,10)])+T(290,222,'relative frequency f',11)+'<text transform="rotate(-90 20 100)" x="20" y="100" font-size="11" text-anchor="middle" fill="#222">relative power</text>'
    for f in [0.5,0.8,1.0]: b+=T(X(f),206,str(f),10)
    for p in [0.5,1.0]: b+=T(82,Y(p)+4,str(p),10,'end')
    pts=[(X(f/20),Y((f/20)**3)) for f in range(4,21)]
    b+=P(pts,c='#be123c',w=3)+P([(X(0.2),Y(0.2)),(X(1.0),Y(1.0))],c='#6b7280',d=True)
    for f,p in [(0.5,0.125),(0.8,0.512),(1.0,1.0)]: b+=f'<circle cx="{X(f)}" cy="{Y(p)}" r="4" fill="#be123c"/>'+T(X(f)-8,Y(p)-8,f'{p:g}',10,'end',fill='#be123c')
    b+=T(110,30,'P ∝ f³  (V scales with f)',11,'start',fill='#be123c',b=True)+T(110,48,'P ∝ f  (V fixed)',11,'start',fill='#6b7280')
    return S(520,235,b,"Power versus frequency")
@fig('m6/m6-hetero-biglittle','soc',"<b>Notice:</b> a modern SoC puts different kinds of compute on one chip: a few fast cores, several efficient cores, a GPU and accelerators, all sharing memory.")
def _():
    b=R(10,10,520,200,'',f='#fff1f2',s='#be123c')+T(20,28,'System on a chip',11,'start',b=True,fill='#be123c')
    for i in range(2): b+=R(25+i*70,40,60,50,'big\ncore',f='#fecdd3',fs=11)
    for i in range(4): b+=R(185+i*48,48,42,34,'LITTLE',f='#fde68a',fs=9)
    b+=R(25,100,130,40,'GPU',f='#fbcfe8',fs=13)+R(165,100,130,40,'NPU / AI accelerator',f='#e9d5ff',fs=11)+R(305,100,100,40,'Video / ISP',f='#bfdbfe',fs=11)+R(415,100,105,40,'I/O, radios',f='#d1fae5',fs=11)
    b+=R(25,155,495,26,'Shared interconnect and last-level cache',f='#e5e7eb',fs=11)+R(25,185,495,20,'Memory controller → DRAM',f='#dbeafe',fs=10)
    return S(540,222,b,"System on a chip")
@fig('m6/m6-hetero-accel','cpugpu',"<b>Notice:</b> a CPU spends its area on a few powerful cores (low latency); a GPU spends it on many simple lanes (high throughput) that run the same program on different data.")
def _():
    b=T(70,16,'CPU: few big cores',12,b=True)+T(330,16,'GPU: thousands of simple lanes',12,b=True)
    for i in range(4): b+=R(10+(i%2)*70,28+(i//2)*70,64,64,'core',f='#fecdd3',fs=12)
    for r in range(8):
        for c in range(14): b+=R(200+c*18,28+r*17,15,14,'',f='#bfdbfe',rx=1,sw=1)
    return S(480,175,b,"CPU versus GPU")
@fig('m6/m6-sec-spec','spectre',"<b>Notice:</b> the CPU undoes the speculative <i>results</i> but not the cache state they left behind. The attacker reads that leftover state by timing.")
def _():
    st=[('1  Train the\nbranch predictor','#e5e7eb'),('2  Mispredicted branch:\nCPU speculates','#fde68a'),('3  Speculative read\nof a secret byte s','#fecaca'),('4  Touch cache line\nnumber s of an array','#fecaca'),('5  CPU rolls back\nregisters, keeps cache','#fde68a'),('6  Attacker times array\nreads: fast line = s','#bbf7d0')]
    b=''
    for i,(t,f) in enumerate(st):
        x=10+(i%3)*190;y=20+(i//3)*100;b+=R(x,y,170,56,t,f=f,fs=11)
        if i in(0,1,3,4): b+=A(x+170,y+28,x+190,y+28)
    b+=P([(445,76),(445,98),(95,98),(95,120)],arrow=True)
    return S(580,190,b,"Speculative execution side channel")
