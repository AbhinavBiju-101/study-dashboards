from figlib import *
import math
def Wy(ch,y,x0,x1,hi=22,c='#3b4a9c',init=0):
    d=f'M{x0} {y-hi*init}';cur=init
    for x,v in ch: d+=f' L{x} {y-hi*cur} L{x} {y-hi*v}';cur=v
    return f'<path d="{d} L{x1} {y-hi*cur}" fill="none" stroke="{c}" stroke-width="2.5"/>'
@fig('m1/m1-numrep-base','div_ladder',"<b>Notice:</b> divide by 2 repeatedly and collect the remainders; read them from the last (top) to the first. 156 = 10011100₂.")
def _():
    n=156;rows=[];b=T(10,14,'Repeated division by 2',12,'start',b=True)+T(250,14,'remainder',12,'start',b=True)
    i=0
    while n>0:
        y=26+i*26;b+=R(10,y,200,24,f'{n} ÷ 2 = {n//2}',f='#f1f5f9',fs=12,rx=3)+R(250,y,40,24,str(n%2),f='#fde68a',fs=13,rx=3,b=True);n//=2;i+=1
    b+=A(320,26+(i-1)*26+12,320,38,c='#c0392b')+T(335,26+(i*26)//2,'read upward\n→ 10011100',12,'start',fill='#c0392b',b=True)
    return S(480,26+i*26+10,b,"Decimal to binary by repeated division")
@fig('m1/m1-logic-boolalg','demorgan',"<b>Notice:</b> De Morgan in gate form: a NAND is an OR with inverted inputs, and a NOR is an AND with inverted inputs. Pushing a bubble through a gate swaps AND and OR.")
def _():
    b=''
    def bub(x,y): return f'<circle cx="{x}" cy="{y}" r="4" fill="#fff" stroke="#333" stroke-width="2"/>'
    o,a,c,out=G('nand',60,30);b+=o+P([(30,a[1]),(a[0],a[1])])+P([(30,c[1]),(c[0],c[1])])+A(out[0],out[1],out[0]+25,out[1])+T(155,56,'=',20,b=True)
    o,a,c,out=G('or',230,30);b+=o+P([(210,a[1]),(a[0]-8,a[1])])+bub(a[0]-4,a[1])+P([(210,c[1]),(c[0]-8,c[1])])+bub(c[0]-4,c[1])+A(out[0],out[1],out[0]+25,out[1])+T(180,100,'(AB)′ = A′ + B′',12,b=True)
    o,a,c,out=G('nor',60,130);b+=o+P([(30,a[1]),(a[0],a[1])])+P([(30,c[1]),(c[0],c[1])])+A(out[0],out[1],out[0]+25,out[1])+T(155,156,'=',20,b=True)
    o,a,c,out=G('and',230,130);b+=o+P([(210,a[1]),(a[0]-8,a[1])])+bub(a[0]-4,a[1])+P([(210,c[1]),(c[0]-8,c[1])])+bub(c[0]-4,c[1])+A(out[0],out[1],out[0]+25,out[1])+T(180,200,'(A + B)′ = A′B′',12,b=True)
    return S(360,215,b,"De Morgan equivalences")
@fig('m1/m1-codes-bcd','bcd_d',"<b>Notice:</b> each decimal digit gets its own 4-bit group; when a 4-bit sum exceeds 9 (1001), adding 0110 skips the six unused codes and produces the decimal carry.")
def _():
    b=T(5,18,'27 + 35 in BCD',12,'start',b=True)
    for i,(d,c) in enumerate([('2','0010'),('7','0111'),('3','0011'),('5','0101')]):
        x=20+(i%2)*120+(i//2)*270;y=34;b+=R(x,y,40,28,d,f='#fff',fs=16,b=True)+A(x+20,y+28,x+20,y+48)+R(x-6,y+48,90,28,c,f='#e0e7ff',fs=14)
    b+=T(260,140,'units: 0111 + 0101 = 1100 (12 > 9)',12)+A(260,146,260,160)+T(260,178,'+ 0110 correction → 1 0010: digit 2, carry 1',12,b=True)+T(260,204,'tens: 0010 + 0011 + 1 = 0110 → digit 6.   Result 0110 0010 = 62',12)
    return S(520,218,b,"BCD addition")
@fig('m1/m1-codes-parity','parity_d',"<b>Notice:</b> an XOR tree computes the parity of the data bits: P = d3 ⊕ d2 ⊕ d1 ⊕ d0 gives even parity. The receiver XORs all bits including P; a 1 means an error.")
def _():
    g1,a1,b1,o1=G('xor',80,20);g2,a2,b2,o2=G('xor',80,100);g3,a3,b3,o3=G('xor',200,60)
    b=g1+g2+g3
    for p,l in [(a1,'d3'),(b1,'d2'),(a2,'d1'),(b2,'d0')]: b+=A(35,p[1],p[0],p[1])+T(30,p[1]+4,l,12,'end',b=True)
    b+=P([(o1[0],o1[1]),(165,o1[1]),(165,70),(200,70)],arrow=True)+P([(o2[0],o2[1]),(165,o2[1]),(165,90),(200,90)],arrow=True)+A(250,80,310,80)+T(318,84,'P (even parity)',12,'start',b=True)
    return S(460,150,b,"Parity generator")
@fig('m1/m1-hist-boole','venn_b',"<b>Notice:</b> Boole's classes as pictures: x·y is the overlap (AND), x + y is everything in either circle (OR), x′ is everything outside x (NOT).")
def _():
    b='';defs='<clipPath id="vcA"><circle cx="70" cy="70" r="40"/></clipPath>'
    cols='#93c5fd'
    # AND
    b+=f'<defs>{defs}</defs><circle cx="70" cy="70" r="40" fill="#fff" stroke="#333" stroke-width="2"/><circle cx="110" cy="70" r="40" fill="#fff" stroke="#333" stroke-width="2"/><circle cx="110" cy="70" r="40" fill="{cols}" clip-path="url(#vcA)"/><circle cx="70" cy="70" r="40" fill="none" stroke="#333" stroke-width="2"/>'+T(55,75,'x',14)+T(125,75,'y',14)+T(90,135,'x · y  (AND)',12,b=True)
    # OR
    b+=f'<circle cx="250" cy="70" r="40" fill="{cols}" stroke="#333" stroke-width="2"/><circle cx="290" cy="70" r="40" fill="{cols}" stroke="#333" stroke-width="2"/>'+T(235,75,'x',14)+T(305,75,'y',14)+T(270,135,'x + y  (OR)',12,b=True)
    # NOT
    b+=f'<rect x="370" y="25" width="120" height="90" fill="{cols}" stroke="#333" stroke-width="2"/><circle cx="430" cy="70" r="32" fill="#fff" stroke="#333" stroke-width="2"/>'+T(430,75,'x',14)+T(430,135,'x′  (NOT)',12,b=True)
    return S(520,150,b,"Venn diagrams of AND OR NOT")
@fig('m2/m2-seq-comb','cmp_seq',"<b>Notice:</b> the only structural difference is the memory in the feedback loop: sequential outputs depend on the stored state as well as the present inputs.")
def _():
    b=T(100,16,'Combinational',13,b=True)+A(10,60,60,60)+T(8,52,'inputs',10,'start')+R(60,35,110,50,'Logic',f='#fef3c7')+A(170,60,230,60)+T(232,64,'outputs',10,'start')
    b+=T(400,16,'Sequential',13,b=True)+A(300,60,350,60)+R(350,35,110,50,'Logic',f='#fef3c7')+A(460,60,520,60)+T(522,64,'outputs',10,'start')+P([(485,60),(485,130),(350,130)],arrow=False)+R(350,112,110,36,'Memory\n(flip-flops)',f='#e0f2f1',fs=11)+P([(350,130),(330,130),(330,72),(350,72)],arrow=True)+P([(460,130),(485,130)])+Dt(485,60)+A(405,175,405,148)+T(405,188,'clock',10)
    return S(580,200,b,"Combinational versus sequential")
@fig('m2/m2-seq-dlatch','dlat_w',"<b>Notice:</b> while E = 1 the output Q follows D (transparent); while E = 0 it holds. D changing at 230 (E low) is ignored, but changes while E is high pass straight through.")
def _():
    b=T(5,44,'E',12,'start',b=True)+T(5,104,'D',12,'start',b=True)+T(5,164,'Q',12,'start',b=True)
    b+=Wy([(100,1),(200,0),(300,1),(400,0)],55,40,470)+Wy([(120,1),(160,0),(230,1),(340,0)],115,40,470)+Wy([(120,1),(160,0),(300,1),(340,0)],175,40,470,c='#0f766e')
    b+='<rect x="100" y="20" width="100" height="165" fill="#fde68a" opacity="0.35"/><rect x="300" y="20" width="100" height="165" fill="#fde68a" opacity="0.35"/>'+T(150,196,'transparent',10)+T(350,196,'transparent',10)
    return S(490,205,b,"D latch waveform")
@fig('m2/m2-ff-jk','jk_w',"<b>Notice:</b> at each rising edge the JK flip-flop sets (J=1,K=0), resets (J=0,K=1), toggles (J=K=1) or holds (J=K=0): here Q goes 1, 0, 1, 0, 0.")
def _():
    edges=[80,160,240,320,400];clk=[]
    for e in edges: clk+=[(e,1),(e+40,0)]
    b=T(5,44,'CLK',12,'start',b=True)+T(5,104,'J',12,'start',b=True)+T(5,164,'K',12,'start',b=True)+T(5,224,'Q',12,'start',b=True)
    b+=Wy(clk,55,40,480)+Wy([(120,0),(200,1),(360,0)],115,40,480,init=1,c='#1e40af')+Wy([(120,1),(360,0)],175,40,480,c='#9a3412')+Wy([(80,1),(160,0),(240,1),(320,0)],235,40,480,c='#0f766e')
    for e,l in zip(edges,['set','reset','toggle','toggle','hold']): b+=f'<line x1="{e}" y1="20" x2="{e}" y2="245" stroke="#bbb" stroke-dasharray="4 3"/>'+T(e+20,262,l,10,fill='#555')
    return S(500,275,b,"JK flip-flop waveform")
@fig('m2/m2-cnt-updown','udsd',"<b>Notice:</b> one ring of 8 states: U = 1 steps clockwise (up), U = 0 steps counter-clockwise (down). 111 wraps to 000 going up; 000 wraps to 111 going down.")
def _():
    cx,cy,r=190,150,112;pts=[(cx+r*math.cos(math.radians(-90+k*45)),cy+r*math.sin(math.radians(-90+k*45))) for k in range(8)];b=''
    for k in range(8):
        x1,y1=pts[k];x2,y2=pts[(k+1)%8];dx,dy=x2-x1,y2-y1;L=math.hypot(dx,dy);ux,uy=dx/L,dy/L;nx,ny=-uy,ux
        s=21
        b+=A(round(x1+ux*s+nx*5,1),round(y1+uy*s+ny*5,1),round(x2-ux*s+nx*5,1),round(y2-uy*s+ny*5,1),c='#1e40af')+A(round(x2-ux*s-nx*5,1),round(y2-uy*s-ny*5,1),round(x1+ux*s-nx*5,1),round(y1+uy*s-ny*5,1),c='#c0392b')
    for k,(x,y) in enumerate(pts): b+=Ci(round(x,1),round(y,1),19,format(k,'03b'),f='#fff',fs=10)
    b+=T(330,60,'blue = up (U=1)',11,'start',fill='#1e40af',b=True)+T(330,78,'red = down (U=0)',11,'start',fill='#c0392b',b=True)
    return S(500,300,b,"Up down counter state diagram")
@fig('m3/m3-mult-mbooth','pp_mb',"<b>Notice:</b> radix-4 Booth needs only two partial products for a 4-bit multiplier. +M at weight 1 plus −M at weight 4 sums to 5 × (−3) = −15 (8-bit 2's complement).")
def _():
    rows=[('PP0 = +1 × M','00000101','#e0e7ff'),('PP1 = −1 × M, shifted 2','11101100','#fde68a'),('Sum = product','11110001','#bbf7d0')];b=''
    for i in range(8): b+=T(215+i*30+14,16,f'b{7-i}',10,fill='#555')
    for r,(l,bits,f) in enumerate(rows):
        y=24+r*38+(8 if r==2 else 0);b+=T(10,y+20,l,12,'start',b=(r==2))
        for i,v in enumerate(bits): b+=R(215+i*30,y,28,28,v,f=f,fs=13,rx=2)
    b+=f'<line x1="205" y1="102" x2="460" y2="102" stroke="#333" stroke-width="2"/>'+T(10,152,'−M = 1011 (2\'s complement of 0101); sign-extended and shifted left 2 gives 11101100',10,'start',fill='#555')
    return S(470,162,b,"Radix 4 Booth partial products")
@fig('m3/m3-div-nonrestoring','nr_fc',"<b>Notice:</b> exactly one add or subtract per step, chosen by the sign of A before the shift; a single correction after the last step if A is negative.")
def _():
    b=R(95,5,210,30,'A = 0, Q = dividend, count = n',rx=15,f='#ffedd5')+A(200,35,200,56)+R(120,56,160,32,'Shift A:Q left',f='#ffedd5')+A(200,88,200,112)+D(200,150,190,70,'A < 0 before shift?',f='#fef3c7',fs=11)
    b+=P([(105,150),(60,150),(60,205)],arrow=True)+T(70,143,'yes',11,'start')+P([(295,150),(340,150),(340,205)],arrow=True)+T(305,143,'no',11,'start')+R(5,205,110,34,'A ← A + M',f='#fecaca')+R(285,205,110,34,'A ← A − M',f='#bbf7d0')
    b+=P([(60,239),(60,258),(340,258)])+P([(340,239),(340,258)])+A(200,258,200,276)+R(90,276,220,34,'Q0 ← 1 if A ≥ 0, else 0',f='#ffedd5')+A(200,310,200,336)+D(200,368,170,58,'count − 1 = 0 ?',f='#fef3c7')
    b+=P([(285,368),(430,368),(430,72),(280,72)],arrow=True)+T(350,361,'no',11)+A(200,397,200,420)+T(212,414,'yes',11,'start')+R(70,420,260,34,'If A < 0 then A ← A + M',f='#fecaca')+A(200,454,200,472)+R(110,472,180,30,'Q = quotient, A = remainder',rx=15,f='#bbf7d0',fs=11)
    return S(450,510,b,"Non restoring division flowchart")
@fig('m4/m4-cache-basics','hitmiss',"<b>Notice:</b> a hit costs only the cache time; a miss adds the whole block fetch from the next level, which is why a small miss rate still dominates AMAT.")
def _():
    b=R(10,40,90,40,'CPU request',f='#ede9fe')+A(100,60,140,60)+D(190,60,100,64,'In cache?',f='#fef3c7')+A(240,60,300,60)+T(268,52,'hit',11)+R(300,40,130,40,'Return data\n(≈ 1 ns)',f='#bbf7d0',fs=11)
    b+=A(190,92,190,130)+T(200,114,'miss',11,'start')+R(110,130,160,40,'Fetch block from memory\n(≈ 100 ns)',f='#fecaca',fs=11)+A(270,150,300,150)+R(300,130,130,40,'Store block in cache,\nthen return data',f='#fde68a',fs=10)
    return S(450,185,b,"Cache hit and miss flow")
@fig('m4/m4-cache-replace','repl_bars',"<b>Notice:</b> on this reference string and 3 frames, Optimal (9 faults) beats LRU (12), which beats FIFO (15). Optimal needs the future, so it is only a benchmark.")
def _():
    b=T(5,16,'Page faults out of 20 references',12,'start',b=True);data=[('FIFO',15,'#fecaca'),('LRU',12,'#fde68a'),('Optimal',9,'#bbf7d0')]
    for i,(n,v,c) in enumerate(data): y=30+i*44;b+=T(70,y+22,n,13,'end',b=True)+R(80,y,v*22,34,str(v),f=c,fs=14,rx=3,b=True)
    return S(470,170,b,"Replacement algorithm comparison")
@fig('m4/m4-io-polled','poll_fc',"<b>Notice:</b> the CPU repeats the status read until the device is ready; all that time it does no other useful work.")
def _():
    b=R(80,10,180,34,'Read status register',f='#ffedd5')+A(170,44,170,66)+D(170,100,170,64,'Device ready?',f='#fef3c7')+P([(85,100),(40,100),(40,27),(80,27)],arrow=True)+T(60,93,'no',11)+A(170,132,170,160)+T(180,150,'yes',11,'start')+R(80,160,180,34,'Read / write data register',f='#bbf7d0',fs=12)
    return S(300,205,b,"Polling loop")
@fig('m5/m5-isa-loops','arr_loop',"<b>Notice:</b> the loop body ends with SUBS, which sets Z when the count reaches 0; BNE then repeats until Z = 1.")
def _():
    b=R(100,5,160,30,'MOV R0, #0   (sum = 0)',f='#ffedd5',fs=11)+A(180,35,180,52)+R(100,52,160,32,'LDR R3, [R1], #4',f='#ccfbf1')+A(180,84,180,102)+R(100,102,160,32,'ADD R0, R0, R3',f='#ccfbf1')+A(180,134,180,152)+R(100,152,160,32,'SUBS R2, R2, #1',f='#ccfbf1')+A(180,184,180,206)+D(180,236,150,56,'BNE: Z = 0 ?',f='#fef3c7',fs=11)
    b+=P([(105,236),(50,236),(50,68),(100,68)],arrow=True)+T(75,229,'yes',11)+A(180,264,180,290)+T(190,282,'no',11,'start')+R(110,290,140,28,'done: sum in R0',rx=14,f='#bbf7d0',fs=11)
    return S(320,325,b,"Array sum loop flowchart")
@fig('m5/m5-arm-sets','armsets',"<b>Notice:</b> a core runs in one execution state at a time. AArch32 offers A32 and T32 instructions; AArch64 uses A64 only. Cortex-M cores implement T32 only.")
def _():
    b=R(10,10,250,120,'',f='#f0f9ff',s='#0e7490')+T(135,28,'AArch32 state (32-bit, R0–R15)',11,b=True,fill='#0e7490')+R(30,45,95,60,'A32 (ARM)\n32-bit instr.',f='#cffafe',fs=11)+R(145,45,95,60,'T32 (Thumb /\nThumb-2)\n16 + 32-bit',f='#a5f3fc',fs=10)
    b+=R(290,10,200,120,'',f='#fff7ed',s='#c2410c')+T(390,28,'AArch64 state (64-bit, X0–X30)',11,b=True,fill='#c2410c')+R(335,45,110,60,'A64\n32-bit instr.\n(LEGv8 subset)',f='#fed7aa',fs=11)
    b+=T(135,150,'Cortex-M: T32 only',11,fill='#555')+T(390,150,'ARMv8-A and later',11,fill='#555')
    return S(500,165,b,"ARM execution states and instruction sets")
@fig('m6/m6-open-riscv','riscv_m',"<b>Notice:</b> a small mandatory base plus optional standard extensions, plus room for custom instructions: a designer picks only what the product needs.")
def _():
    b=R(10,100,490,40,'Base integer ISA: RV32I / RV64I (always present)',f='#fecdd3',fs=13,b=True)
    for i,(k,d) in enumerate([('M','multiply\ndivide'),('A','atomics'),('F','single-\nprecision FP'),('D','double-\nprecision FP'),('C','compressed\n16-bit'),('V','vectors'),('X','custom\nextensions')]): b+=R(10+i*70,35,64,55,k+'\n'+d,f='#fde68a' if k!='X' else '#bbf7d0',fs=10)
    b+=T(250,22,'Optional standard extensions',11,b=True)
    return S(520,155,b,"RISC-V modular ISA")
@fig('m6/m6-emerging-quantum','qbars',"<b>Notice:</b> each added qubit doubles the memory needed to simulate the state (8 bytes per amplitude, illustrative); the bars are on a log scale, so equal steps mean ×1000.")
def _():
    data=[(10,'8 KB',3.9),(20,'8 MB',6.9),(30,'8 GB',9.9),(40,'8 TB',12.9)];b=T(5,16,'Memory to store n-qubit state (log scale)',11,'start',b=True)
    for i,(n,l,v) in enumerate(data):
        h=(v-3)*16;x=60+i*100;b+=R(x,175-h,60,h,'',f='#fecdd3',rx=2)+T(x+30,170-h,l,12,b=True)+T(x+30,192,f'n = {n}',11)
    return S(500,205,b,"Quantum simulation memory growth")
@fig('m6/m6-emerging-green','energy_b',"<b>Notice:</b> Design B takes 2.5× longer but uses half the energy. Which is better depends on whether time or energy is the limit.")
def _():
    b=T(5,16,'Relative to the larger value',11,'start',b=True)
    for g,(name,a,bv,lab) in enumerate([('Time',10,25,('10 s','25 s')),('Energy',500,250,('500 J','250 J'))]):
        x=70+g*200;m=max(a,bv);ha=a/m*110;hb=bv/m*110
        b+=R(x,150-ha,60,ha,'',f='#fecaca',rx=2)+T(x+30,145-ha,lab[0],11,b=True)+R(x+70,150-hb,60,hb,'',f='#99f6e4',rx=2)+T(x+100,145-hb,lab[1],11,b=True)+T(x+65,172,name,12,b=True)
    b+=R(60,185,14,12,'',f='#fecaca',rx=2,sw=1)+T(80,195,'Design A (50 W)',11,'start')+R(220,185,14,12,'',f='#99f6e4',rx=2,sw=1)+T(240,195,'Design B (10 W)',11,'start')
    return S(500,210,b,"Time versus energy for two designs")
