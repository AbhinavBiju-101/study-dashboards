from figlib import *
def FF(x,y,lab,pin='D',w=80,h=70,clk=True):
    o=R(x,y,w,h,'',f='#e0f2f1')+T(x+w/2,y+h/2-8,lab,12,b=True)+T(x+6,y+26,pin,11,'start')+T(x+w-6,y+26,'Q','11' and 11,'end')
    if clk: o+=f'<polygon points="{x},{y+43} {x+10},{y+50} {x},{y+57}" fill="none" stroke="#333" stroke-width="1.5"/>'
    return o
def W(ch,y,x0=70,x1=530,hi=22,c='#0f766e',init=0):
    d=f'M{x0} {y-hi*init}';cur=init
    for x,v in ch:
        d+=f' L{x} {y-hi*cur} L{x} {y-hi*v}';cur=v
    return f'<path d="{d} L{x1} {y-hi*cur}" fill="none" stroke="{c}" stroke-width="2.5"/>'
@fig('m2/m2-fsm','fsm_model',"<b>Notice:</b> the only memory is the state register. Moore outputs depend on the state alone; the dashed path (inputs straight to output logic) exists only in a Mealy machine.")
def _():
    b=T(5,64,'Inputs',12,'start')+A(55,60,95,60)+R(95,35,120,60,'Next-state\nlogic',f='#fef3c7')+A(215,65,265,65)+R(265,35,120,60,'State register\n(flip-flops)',f='#e0f2f1')+A(385,65,435,65)+R(435,35,120,60,'Output\nlogic',f='#fef3c7')+A(555,65,585,65)+T(588,69,'Outputs',12,'start')
    b+=Dt(410,65)+P([(410,65),(410,140),(155,140),(155,97)],arrow=True)+T(280,134,'present state',11,fill='#555')
    b+=A(325,185,325,97)+T(335,182,'CLK',12,'start')+P([(75,60),(75,12),(495,12),(495,35)],d=True,arrow=True)+Dt(75,60)+T(285,8,'Mealy only',11,fill='#555',i=True)
    return S(660,195,b,"General finite state machine model")
@fig('m2/m2-ff-dff','msff',"<b>Notice:</b> the master follows D while CLK = 0 and freezes at the rising edge; the slave then copies the master while CLK = 1. Q therefore changes only at the edge.")
def _():
    b=T(5,64,'D',13,'start',b=True)+A(25,60,70,60)+R(70,30,120,60,'Master latch\nE = CLK′',f='#ccfbf1')+A(190,60,250,60)+R(250,30,120,60,'Slave latch\nE = CLK',f='#99f6e4')+A(370,60,430,60)+T(440,64,'Q',13,'start',b=True)
    b+=P([(40,140),(310,140),(310,92)],arrow=True)+Dt(130,140)+P([(130,140),(130,120)])+f'<circle cx="130" cy="113" r="5" fill="#fff" stroke="#333" stroke-width="2"/>'+A(130,108,130,92)+T(30,144,'CLK',12,'start')
    return S(480,160,b,"Master slave D flip-flop")
@fig('m2/m2-ff-dff','dff_wave',"<b>Notice:</b> Q takes the value D had just before each rising edge (dashed lines) and ignores changes in between, such as D falling at the 150 mark.")
def _():
    b=T(5,40,'CLK',12,'start',b=True)+T(5,100,'D',12,'start',b=True)+T(5,160,'Q',12,'start',b=True)
    edges=[100,180,260,340,420];clk=[]
    for e in edges: clk+=[(e,1),(e+40,0)]
    b+=W(clk,50,x1=520)+W([(85,1),(150,0),(235,1),(310,0),(395,1)],110,x1=520)+W([(100,1),(180,0),(260,1),(340,0),(420,1)],170,x1=520)
    for e in edges: b+=f'<line x1="{e}" y1="20" x2="{e}" y2="178" stroke="#bbb" stroke-dasharray="4 3"/>'
    return S(540,190,b,"D flip-flop timing")
@fig('m2/m2-timing-setup','setwin',"<b>Notice:</b> data must be steady from t<sub>su</sub> before the clock edge until t<sub>h</sub> after it. The green D is safe; the red D changes inside the window, which can cause metastability.")
def _():
    b=T(5,40,'CLK',12,'start',b=True)+T(5,100,'D (good)',12,'start',b=True)+T(5,160,'D (bad)',12,'start',b=True)
    b+=f'<rect x="215" y="12" width="90" height="170" fill="#fde68a" opacity="0.5"/>'
    b+=W([(260,1),(330,0)],50,x0=100,x1=470)+W([(150,1),(400,0)],110,x0=100,x1=470)+W([(285,1),(400,0)],170,x0=100,x1=470,c='#c0392b')
    b+=A(215,196,260,196)+T(238,214,'t_su',12)+A(305,196,260,196)+T(283,214,'t_h',12)+f'<line x1="260" y1="12" x2="260" y2="185" stroke="#333" stroke-dasharray="4 3"/>'
    return S(500,225,b,"Setup and hold window")
@fig('m2/m2-timing-fmax','crit',"<b>Notice:</b> one clock period must hold t<sub>cq</sub> + t<sub>comb</sub> + t<sub>su</sub>. With the example values: 2 + 5 + 1 = 8 ns, so f<sub>max</sub> = 125 MHz.")
def _():
    b=R(20,20,90,50,'FF1',f='#e0f2f1')+A(110,45,180,45)+R(180,20,150,50,'Combinational\nlogic',f='#fef3c7')+A(330,45,400,45)+R(400,20,90,50,'FF2',f='#e0f2f1')
    b+=R(20,110,100,34,'t_cq = 2 ns',f='#ccfbf1',fs=12)+R(120,110,250,34,'t_comb,max = 5 ns',f='#fde68a',fs=12)+R(370,110,100,34,'t_su = 1 ns',f='#fecaca',fs=12)
    b+=P([(20,170),(470,170)],arrow=True)+T(245,190,'T_clk ≥ 8 ns  →  f_max = 125 MHz',13,b=True)
    return S(520,200,b,"Critical path timing budget")
@fig('m2/m2-fsm-mm','moore101',"<b>Notice:</b> the Moore machine needs an extra state S3 whose circle carries the output 1. Output is written inside the state, transitions carry only the input.")
def _():
    xs=[60,180,300,420];b=''
    lab=[('S0\n0'),('S1\n0'),('S2\n0'),('S3\n1')]
    for i,x in enumerate(xs): b+=Ci(x,90,26,lab[i],f='#99f6e4' if i==3 else '#fff')
    b+=A(86,82,154,82)+T(120,76,'1',12)+A(206,82,274,82)+T(240,76,'0',12)+A(326,82,394,82)+T(360,76,'1',12)
    b+=Q(398,112,360,150,326,104)+T(362,150,'0',12)+Q(405,115,300,200,205,112)+T(300,190,'1',12)+Q(285,114,170,175,82,108)+T(170,168,'0',12)
    b+=f'<path d="M48 70 C20 20 80 20 72 70" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(60,22,'0',12)+f'<path d="M168 70 C140 20 200 20 192 70" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(180,22,'1',12)
    return S(480,215,b,"Moore state diagram for the 101 detector")
@fig('m2/m2-fsm-analysis','analysis_sd',"<b>Notice:</b> each arrow is labelled input/output (x/z). The machine toggles on x = 1, and z = 1 only on the 1 → 0 toggle.")
def _():
    b=Ci(100,90,32,'Q = 0',f='#fff')+Ci(300,90,32,'Q = 1',f='#fff')
    b+=Q(130,70,200,40,270,70)+T(200,45,'x=1 / z=0',12)+Q(270,110,200,145,130,110)+T(200,150,'x=1 / z=1',12)
    b+=f'<path d="M80 62 C40 5 120 5 118 60" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(100,12,'x=0 / z=0',12)+f'<path d="M280 62 C240 5 320 5 318 60" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(300,12,'x=0 / z=0',12)
    return S(400,170,b,"State diagram of the analysed circuit")
def chain(n,labels,y=50,x0=90,dx=105,pin='D'):
    return ''
@fig('m2/m2-reg-shift','sipo',"<b>Notice:</b> every flip-flop's D is the previous flip-flop's Q, all on one clock. After 4 clocks the four serial bits sit side by side on Q3…Q0.")
def _():
    b=T(5,79,'Serial\nin',11,'start')+A(40,75,100,75)
    for i in range(4):
        x=100+i*110;b+=FF(x,50,f'FF{3-i}')+T(x+80,38,f'Q{3-i}',12,b=True)
        if i<3: b+=A(x+80,72,x+110,72)
        b+=P([(x+92,72),(x+92,52),(x+92,40)],arrow=False) if False else ''
    ck=P([(60,170),(560,170)])
    for i in range(4):
        x=100+i*110;ck+=P([(x-20,170),(x-20,100),(x,100)],arrow=True)+Dt(x-20,170)
    b+=ck+T(10,174,'CLK',12,'start',b=True)
    return S(580,190,b,"4-bit SIPO shift register")
@fig('m2/m2-reg-ring','ringjohn',"<b>Notice:</b> the ring counter feeds the last output straight back; the Johnson counter feeds it back inverted (the small bubble), doubling the number of states.")
def _():
    b=T(5,20,'Ring',13,'start',b=True)+T(5,140,'Johnson',13,'start',b=True)
    for r,y in enumerate([30,150]):
        for i in range(4):
            x=90+i*100;b+=FF(x,y,f'Q{3-i}',h=60)+(A(x+80,y+22,x+100,y+22) if i<3 else '')
        xl=90+300;x0=90
        b+=P([(xl+80,y+22),(xl+95,y+22),(xl+95,y+80),(x0-20,y+80),(x0-20,y+22),(x0,y+22)],arrow=True)
        if r==1: b+=f'<circle cx="{xl+95}" cy="{y+51}" r="5" fill="#fff" stroke="#333" stroke-width="2"/>'
    return S(560,250,b,"Ring and Johnson counters")
@fig('m2/m2-cnt-sync','sync3',"<b>Notice:</b> all three flip-flops share one clock. T0 = 1, T1 = Q0, T2 = Q1·Q0, so a bit toggles only when every lower bit is 1.")
def _():
    b=T(20,100,'1',13,b=True)+A(28,97,60,97)+T(10,10,'',1)
    for i,x in enumerate([60,230,400]): b+=FF(x,75,f'Q{i}',pin='T')+T(x+80,69,f'Q{i}',12,b=True) 
    b+=A(140,97,230,97)+Dt(180,97)+P([(180,97),(180,40),(340,40)])
    g,_,_,_=G('and',340,30);b+=g+P([(325,97),(325,60),(340,60)])+Dt(325,97)+P([(390,50),(380,50),(380,97),(400,97)],arrow=True)+A(480,97,530,97)
    ck=P([(20,185),(500,185)]);
    for x in [60,230,400]: ck+=P([(x-25,185),(x-25,125),(x,125)],arrow=True)+Dt(x-25,185)
    b+=ck+T(20,180,'CLK',12,'start',b=True)
    return S(560,200,b,"3-bit synchronous counter")
@fig('m2/m2-cnt-async','ripplec',"<b>Notice:</b> the clock drives only the first flip-flop; each Q clocks the next. This is why the outputs ripple and the counter is slower than the synchronous one.")
def _():
    b=T(5,100,'1 (T = 1)',11,'start')
    for i,x in enumerate([90,230,370]): b+=FF(x,70,f'Q{i}',pin='T')+T(x+80,64,f'Q{i}',12,b=True)
    b+=A(25,120,90,120)+T(10,142,'CLK',12,'start',b=True)+P([(170,92),(200,92),(200,120),(230,120)],arrow=True)+P([(310,92),(340,92),(340,120),(370,120)],arrow=True)+A(450,92,500,92)
    return S(540,170,b,"3-bit ripple counter")
@fig('m2/m2-cnt-modn','mod6',"<b>Notice:</b> NAND(Q2, Q1) goes low the instant the count reaches 110 (6) and clears every flip-flop, so the counter runs 0…5.")
def _():
    b=''
    for i,x in enumerate([60,200,340]): b+=FF(x,40,f'Q{i}',pin='T')+T(x+80,34,f'Q{i}',12,b=True)
    b+=A(5,90,60,90)+T(5,110,'CLK',12,'start',b=True)+P([(140,62),(170,62),(170,90),(200,90)],arrow=True)+P([(280,62),(310,62),(310,90),(340,90)],arrow=True)+A(420,62,470,62)+T(475,66,'Q2',12,'start',b=True)
    b+=R(190,150,70,40,'NAND',f='#fef3c7')+Dt(295,62)+P([(295,62),(295,160),(260,160)],arrow=True)+Dt(445,62)+P([(445,62),(445,180),(260,180)],arrow=True)
    b+=P([(190,170),(170,170),(170,215),(380,215)])
    for x in [100,240,380]: b+=A(x,215,x,112,c='#c0392b',d=True)
    b+=T(210,232,'CLR′ (asynchronous clear to all flip-flops)',12,fill='#c0392b')
    return S(540,245,b,"Mod 6 counter with asynchronous clear")
@fig('m2/m2-ff-conv','ffconv',"<b>Notice:</b> a JK flip-flop becomes a T flip-flop by tying J and K together, and a D flip-flop by driving K with the inverse of J.")
def _():
    b=T(100,16,'T from JK',13,b=True)+T(380,16,'D from JK',13,b=True)
    for x,lab in [(100,'JK FF'),(380,'JK FF')]:
        b+=R(x,40,80,80,lab,f='#e0f2f1')+T(x+6,66,'J',11,'start')+T(x+6,100,'K',11,'start')+T(x+74,66,'Q',11,'end')+A(x+80,60,x+130,60)
    b+=A(20,60,100,60)+Dt(50,60)+P([(50,60),(50,94),(100,94)],arrow=True)+T(8,56,'T',13,'start',b=True)
    b+=A(300,60,380,60)+T(288,56,'D',13,'start',b=True)+Dt(330,60)+P([(330,60),(330,94)])+f'<circle cx="330" cy="99" r="5" fill="#fff" stroke="#333" stroke-width="2"/>'+P([(330,104),(330,110),(380,110),(380,96)] if False else [(330,104),(330,94+0)] ,arrow=False)+P([(335,99),(380,99)],arrow=True)
    return S(540,140,b,"Flip-flop conversion")
