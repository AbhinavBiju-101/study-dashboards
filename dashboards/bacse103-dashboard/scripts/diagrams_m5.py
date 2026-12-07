from figlib import *
import math
def Wv(ch,y,x0,x1,hi=22,c='#0e7490',init=0):
    d=f'M{x0} {y-hi*init}';cur=init
    for x,v in ch: d+=f' L{x} {y-hi*cur} L{x} {y-hi*v}';cur=v
    return f'<path d="{d} L{x1} {y-hi*cur}" fill="none" stroke="{c}" stroke-width="2.5"/>'
def gnd(x,y): return P([(x,y),(x,y+8)])+P([(x-10,y+8),(x+10,y+8)])+P([(x-6,y+13),(x+6,y+13)])+P([(x-2,y+18),(x+2,y+18)])
@fig('m5/m5-mcu-vsmpu','mcu_blk',"<b>Notice:</b> everything inside the dashed boundary is one chip. Only the pins leave it. A microprocessor would have just the CPU in that box.")
def _():
    b='<rect x="8" y="8" width="520" height="215" rx="10" fill="none" stroke="#0e7490" stroke-dasharray="6 4" stroke-width="2"/>'+T(18,24,'Microcontroller chip',11,'start',b=True,fill='#0e7490')
    b+=P([(25,110),(510,110)],w=5)+T(480,102,'bus',11)
    top=[('CPU\ncore',25),('Flash\n(program)',140),('SRAM\n(data)',255)]
    for l,x in top: b+=R(x,40,90,50,l,f='#cffafe',fs=11)+P([(x+45,90),(x+45,110)],w=3)
    bot=[('GPIO',25),('Timers\nPWM',125),('ADC',225),('UART',325),('Other\n(SPI, I2C)',425)]
    for l,x in bot: b+=R(x,130,80,44,l,f='#e0f2fe',fs=11)+P([(x+40,110),(x+40,130)],w=3)+A(x+40,174,x+40,215)
    b+=T(270,238,'pins to LEDs, buttons, sensors, Bluetooth module',11,fill='#555')
    return S(540,250,b,"Microcontroller block diagram")
@fig('m5/m5-mcu-gpio','led_ckt',"<b>Notice:</b> the button input has a pull-up to 3.3 V (reads 1 until pressed, then 0); the output pin drives the LED through a 150 Ω resistor.")
def _():
    b=R(10,20,90,200,'MCU',f='#cffafe',fs=14)+T(94,66,'Pin A',10,'end')+T(94,174,'Pin B',10,'end')
    b+=P([(100,62),(220,62)])+Dt(220,62)+P([(220,62),(220,48)])+R(205,22,30,26,'10k',fs=10)+T(220,16,'3.3 V',11)+P([(220,62),(220,82)])+R(205,82,30,30,'SW',f='#fef3c7',fs=10)+gnd(220,112)
    b+=P([(100,170),(150,170)])+R(150,157,60,26,'150 Ω',fs=11)+P([(210,170),(250,170)])+f'<polygon points="250,158 250,182 274,170" fill="#fde68a" stroke="#333" stroke-width="2"/>'+P([(276,158),(276,182)])+P([(276,170),(330,170)])+gnd(330,170)
    b+=T(262,152,'LED',11)+A(285,150,305,135,c='#f59e0b')+A(298,155,318,140,c='#f59e0b')
    return S(380,235,b,"LED and button circuit")
@fig('m5/m5-mcu-timer','pwm_w',"<b>Notice:</b> the period is the same in all three; only the on-time changes. The average voltage equals duty cycle × supply (5 V here).")
def _():
    b='';x0=110
    for r,(d,avg) in enumerate([(0.25,'1.25 V'),(0.5,'2.5 V'),(0.75,'3.75 V')]):
        y=45+r*60;ch=[]
        for k in range(4): ch+=[(x0+k*80,1),(x0+k*80+80*d,0)]
        b+=T(8,y-6,f'{int(d*100)}% duty',12,'start',b=True)+T(8,y+10,f'avg = {avg}',11,'start',fill='#555')+Wv(ch,y,x0,x0+320,init=0)
    b+=A(x0,185,x0+80,185)+A(x0+80,185,x0,185)+T(x0+40,200,'one period',11)
    return S(460,210,b,"PWM waveforms")
@fig('m5/m5-mcu-serial','uart_fr',"<b>Notice:</b> the line idles high; a 0 start bit begins the frame, 8 data bits follow least-significant first (0x41 = 'A' = 01000001, sent 1,0,0,0,0,0,1,0), then a 1 stop bit.")
def _():
    bits=[1,0]+[1,0,0,0,0,0,1,0]+[1,1];lab=['idle','start']+[f'D{i}' for i in range(8)]+['stop','idle'];w=38;x0=50;ch=[];cur=bits[0]
    for i,v in enumerate(bits):
        if v!=cur: ch.append((x0+i*w,v));cur=v
    b=Wv(ch,70,x0,x0+len(bits)*w,hi=36,c='#0e7490',init=bits[0])
    for i,l in enumerate(lab): b+=f'<line x1="{x0+i*w}" y1="20" x2="{x0+i*w}" y2="95" stroke="#ccc" stroke-dasharray="3 3"/>'+T(x0+i*w+w/2,110,l,10)+T(x0+i*w+w/2,126,str(bits[i]),11,b=True)
    b+=T(5,70,'TX',12,'start',b=True)
    return S(500,140,b,"UART frame for the letter A")
@fig('m5/m5-arm-regs','regfile',"<b>Notice:</b> R0–R3 carry arguments and results; R4–R11 must be preserved by a called function; R13, R14 and R15 have special roles. The four flag bits sit at the top of the status register.")
def _():
    roles=['#bfdbfe']*4+['#fef3c7']*8+['#fecaca']*3+['#fecaca'];names=[f'R{i}' for i in range(13)]+['R13 = SP','R14 = LR','R15 = PC']
    b=''
    for i,n in enumerate(names):
        col=i//8;row=i%8;f=['#bfdbfe']*4+['#fef3c7']*8+['#fecaca']*4
        f=(['#bfdbfe']*4+['#fef3c7']*8+['#e5e7eb']+['#fecaca']*3)[i]
        b+=R(10+col*150,10+row*28,140,26,n,f=f,fs=12,rx=3)
    b+=R(310,10,170,26,'CPSR (status)',f='#e5e7eb',fs=12,rx=3)
    for k,(l,x) in enumerate([('N',310),('Z',352),('C',394),('V',436)]): b+=R(x,40,42,28,l,f='#fde68a',fs=14,rx=3,b=True)+T(x+21,82,str(31-k),10)
    b+=T(310,100,'bit 31 → 28: Negative, Zero, Carry, oVerflow',10,'start',fill='#555')+R(310,120,16,12,'',f='#bfdbfe',rx=2,sw=1)+T(332,130,'arguments / result',10,'start')+R(310,138,16,12,'',f='#fef3c7',rx=2,sw=1)+T(332,148,'callee-saved (R4–R11) / scratch (R12)',10,'start')+R(310,156,16,12,'',f='#fecaca',rx=2,sw=1)+T(332,166,'special: SP, LR, PC',10,'start')
    return S(580,240,b,"ARM register file and status flags")
@fig('m5/m5-arm-versions','armver',"<b>Notice:</b> architecture versions (top) are different things from cores (below). From ARMv7 on there are A, R and M profiles; AArch64 arrived with ARMv8. Core examples are from Arm documentation lists.")
def _():
    v=[('ARMv4T','Thumb added'),('ARMv5','DSP ext.'),('ARMv6','v6-M for M0'),('ARMv7','A | R | M\nThumb-2'),('ARMv8','A | R | M\nAArch64'),('ARMv9','v9-A')]
    c=['ARM7TDMI','ARM926EJ-S','ARM1176JZF-S,\nCortex-M0','Cortex-A8,\nR4, M3','Cortex-A53,\nR52, M33','']
    b=''
    for i,(t,d) in enumerate(v):
        x=10+i*95;b+=R(x,20,85,60,t+'\n'+d,f='#cffafe',fs=11)+(A(x+85,50,x+95,50) if i<5 else '')+(T(x+42,112,c[i],10) if c[i] else '')
    b+=T(5,14,'Architecture versions →',11,'start',b=True,fill='#0e7490')+T(5,100,'Example cores:',10,'start',fill='#555')
    return S(590,150,b,"ARM architecture versions")
@fig('m5/m5-isa-dataproc','barrel',"<b>Notice:</b> the second operand passes through the barrel shifter before the ALU, so the shift costs no extra instruction: ADD R0, R1, R2, LSL #2 = R1 + 4 × R2.")
def _():
    b=R(20,25,80,32,'Rn = R1',f='#cffafe')+R(20,105,80,32,'Rm = R2',f='#cffafe')+A(100,41,300,60)+A(100,121,150,121)+R(150,100,120,42,'Barrel shifter\nLSL #2',f='#fde68a',fs=11)+A(270,121,300,100)
    b+=R(300,40,90,80,'ALU\nADD',f='#fed7aa',fs=13)+A(390,80,440,80)+R(440,64,80,32,'Rd = R0',f='#cffafe')+T(270,175,'R1 = 10, R2 = 3  →  shifter gives 12  →  ALU adds → R0 = 22',11)
    return S(540,190,b,"Barrel shifter datapath")
@fig('m5/m5-isa-ldst','ldst_am',"<b>Notice:</b> pre-indexed updates R1 first, then accesses the new address; post-indexed accesses the old address, then updates R1. Plain offset never changes R1.")
def _():
    rows=[('[R1, #4]  offset',['access 0x1004','R1 stays 0x1000'],0),('[R1, #4]!  pre-indexed',['R1 ← 0x1004','access 0x1004'],1),('[R1], #4  post-indexed',['access 0x1000','R1 ← 0x1004'],1)]
    b=T(5,16,'R1 = 0x1000 before each:',11,'start',b=True)
    for i,(t,bx,ar) in enumerate(rows):
        y=34+i*52;b+=T(8,y+17,t,12,'start',b=True)+R(210,y,130,32,bx[0],f='#cffafe',fs=11)+(A(340,y+16,380,y+16) if ar else '')+R(380 if ar else 360,y,130,32,bx[1],f='#fef3c7' if ar else '#e5e7eb',fs=11)
    return S(540,200,b,"Load store addressing modes")
@fig('m5/m5-stack-rec','rec_stack',"<b>Notice:</b> each non-leaf call pushes {R4, LR}: 8 bytes. fact(4), fact(3), fact(2) push; fact(1) returns directly, so the deepest stack use is 3 × 8 = 24 bytes.")
def _():
    slots=[('main’s R4','#e5e7eb'),('LR → main','#e5e7eb'),('R4 = 4 (n)','#bfdbfe'),('LR → in fact(4)','#bfdbfe'),('R4 = 3 (n)','#fde68a'),('LR → in fact(3)','#fde68a')]
    b=T(100,14,'higher addresses',10,fill='#555')
    for i,(l,f) in enumerate(slots): b+=R(40,24+i*28,150,28,l,f=f,fs=11,rx=0,sw=1.5)
    for k,(l,y0,c) in enumerate([('pushed by fact(4)',24,'#6b7280'),('pushed by fact(3)',80,'#1e40af'),('pushed by fact(2)',136,'#92400e')]): b+=P([(200,y0+3),(208,y0+3),(208,y0+53),(200,y0+53)])+T(214,y0+32,l,11,'start',fill=c)
    b+=A(14,178,38,178,c='#0e7490')+T(10,172,'SP',12,'start',b=True,fill='#0e7490')+T(100,204,'lower addresses (stack grows down)',10,fill='#555')
    return S(380,215,b,"Stack frames of recursive factorial")
@fig('m5/m5-stack-sub','callflow',"<b>Notice:</b> BL stores the return address in LR and jumps; BX LR jumps back to the instruction after the BL.")
def _():
    b=R(10,20,200,120,'Caller\nMOV R0, #6\nMOV R1, #7\nBL mul_add\n(next instruction)',f='#ccfbf1',fs=12)+R(310,20,200,120,'mul_add (callee)\nMUL R0, R0, R1\nADD R0, R0, #1\nBX LR',f='#fef3c7',fs=12)
    b+=Q(210,70,260,40,310,60,c='#0e7490')+T(260,14,'BL: LR ← return address',10,fill='#0e7490')+Q(310,105,260,150,210,118,c='#c0392b')+T(262,165,'BX LR: PC ← LR',10,fill='#c0392b')
    return S(530,180,b,"Subroutine call and return")
@fig('m5/m5-ilp-hazards','fwd_dp',"<b>Notice:</b> five stages separated by pipeline registers (thin bars). The two forwarding paths feed results from EX/MEM and MEM/WB straight back into the ALU stage, avoiding a wait for write-back.")
def _():
    names=['IF','ID','EX','MEM','WB'];xs=[20,140,260,380,500];b=''
    for n,x in zip(names,xs): b+=R(x,40,80,70,n,f='#cffafe',fs=15,b=True)
    bars=[108,228,348,468]
    for x,l in zip(bars,['IF/ID','ID/EX','EX/MEM','MEM/WB']): b+=R(x,30,10,90,'',f='#6b7280',rx=1)+T(x+5,24,l,9)
    b+=A(100,75,108,75)+A(118,75,140,75)+A(220,75,228,75)+A(238,75,260,75)+A(340,75,348,75)+A(358,75,380,75)+A(460,75,468,75)+A(478,75,500,75)
    b+=P([(353,120),(353,165),(285,165),(285,112)],c='#c0392b',arrow=True)+T(320,180,'forward from EX/MEM',10,fill='#c0392b')+P([(473,120),(473,195),(240,195),(240,150),(240,112)] if False else [(473,120),(473,200),(300,200),(300,112)],c='#1e40af',arrow=True)+T(420,214,'forward from MEM/WB',10,fill='#1e40af')
    return S(600,225,b,"Five stage pipeline with forwarding")
@fig('m5/m5-ilp-branch','bp2',"<b>Notice:</b> the prediction flips only after two wrong outcomes in a row. A loop's single exit therefore does not change the prediction for the next time through.")
def _():
    xs=[70,200,330,460];lab=['00\nstrongly\nnot taken','01\nweakly\nnot taken','10\nweakly\ntaken','11\nstrongly\ntaken'];cols=['#bfdbfe','#dbeafe','#fed7aa','#fdba74'];b=''
    for x,l,c in zip(xs,lab,cols): b+=Ci(x,100,38,l,f=c,fs=10)
    for i in range(3):
        b+=A(xs[i]+38,85,xs[i+1]-38,85)+T((xs[i]+xs[i+1])/2,78,'taken',10)+A(xs[i+1]-38,115,xs[i]+38,115)+T((xs[i]+xs[i+1])/2,132,'not taken',10)
    b+=f'<path d="M50 66 C20 10 100 10 90 64" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(70,14,'not taken',10)+f'<path d="M440 66 C410 10 490 10 480 64" fill="none" stroke="#444" stroke-width="2" marker-end="url(#ARR)"/>'+T(460,14,'taken',10)
    b+=T(135,170,'predict NOT taken',11,fill='#1e40af',b=True)+T(395,170,'predict TAKEN',11,fill='#9a3412',b=True)
    return S(530,185,b,"Two bit branch predictor")
@fig('m5/m5-ilp-super','ss2',"<b>Notice:</b> a 2-wide superscalar starts two instructions per cycle, so six instructions finish in 7 cycles; a scalar pipeline would need 10. Real code rarely keeps both slots full.")
def _():
    st=['IF','ID','EX','MEM','WB'];cols=['#e0f2fe','#cffafe','#bbf7d0','#fef3c7','#fecaca'];b=''
    for c in range(7): b+=T(80+c*52+24,14,str(c+1),11)
    for i in range(6):
        s=i//2;y=24+i*30+(8 if i%2 else 0)*0;b+=T(8,y+17,f'I{i+1}',12,'start',b=True)
        for k in range(5): b+=R(60+(s+k)*52,y,50,26,st[k],f=cols[k],fs=11,rx=2,sw=1.5)
    b+=T(10,212,'cycle →',11,'start',fill='#555')
    return S(470,222,b,"Two wide superscalar pipeline")
@fig('m5/m5-par-speedup','amd',"<b>Notice:</b> speedup flattens at 1/(1−f): 2× for f = 0.5, 10× for f = 0.9. Only a program that is almost completely parallel (f = 0.99) keeps scaling to dozens of processors.")
def _():
    ps=[1,2,4,8,16,32,64];X=lambda i:70+i*70;Y=lambda s:200-s*4.5
    b=P([(70,200),(540,200)])+P([(70,200),(70,15)])+T(300,232,'processors p (1, 2, 4, … 64)',11)+'<text transform="rotate(-90 20 110)" x="20" y="110" font-size="11" text-anchor="middle" fill="#222">speedup</text>'
    for i,p in enumerate(ps): b+=T(X(i),216,str(p),10)
    for s in [10,20,30,40]: b+=P([(66,Y(s)),(70,Y(s))])+T(62,Y(s)+4,str(s),10,'end')
    for f,c in [(0.5,'#6b7280'),(0.9,'#0e7490'),(0.99,'#c2410c')]:
        pts=[(X(i),Y(1/((1-f)+f/p))) for i,p in enumerate(ps)];b+=P(pts,c=c,w=3)
        b+=T(X(6)+6,pts[-1][1]+4,f'f = {f}',11,'start',fill=c,b=True)
    return S(600,245,b,"Amdahl speedup curves")
@fig('m5/m5-tlp-openmp','forkjoin',"<b>Notice:</b> OpenMP's fork–join model: one master thread forks a team at #pragma omp parallel, the threads run, meet at the implicit barrier and join back to one.")
def _():
    b=R(10,98,70,30,'master',f='#cffafe',fs=11)+P([(80,113),(140,113)])
    for k in range(4):
        y=30+k*60 if False else 28+k*52
        b+=P([(140,113),(160,113),(160,y+14),(190,y+14)])+R(190,y,230,28,f'thread {k}  (parallel work)',f='#bbf7d0',fs=11)+P([(420,y+14),(450,y+14),(450,113),(470,113)])
    b+=f'<line x1="440" y1="12" x2="440" y2="215" stroke="#c0392b" stroke-dasharray="5 4" stroke-width="2"/>'+T(440,226,'barrier',11,fill='#c0392b')+P([(470,113),(500,113)])+R(500,98,70,30,'master',f='#cffafe',fs=11)+T(160,10,'fork',11,b=True)+T(470,10,'join',11,b=True)
    return S(590,236,b,"OpenMP fork join model")
@fig('m5/m5-tlp-sync','race_tl',"<b>Notice:</b> both threads load 0 before either stores, so both store 1: the final value is 1, not 2. The red box is the lost update.")
def _():
    b=T(5,40,'Thread 1',12,'start',b=True)+T(5,90,'Thread 2',12,'start',b=True)+T(5,142,'counter',12,'start',b=True)
    t1={1:'load → 0',3:'add → 1',5:'store 1'};t2={2:'load → 0',4:'add → 1',6:'store 1'};cv={1:0,2:0,3:0,4:0,5:1,6:1}
    for t in range(1,7):
        x=80+(t-1)*68;b+=T(x+32,14,f't{t}',10,fill='#555')
        if t in t1: b+=R(x,24,64,28,t1[t],f='#bfdbfe',fs=10,rx=3)
        if t in t2: b+=R(x,74,64,28,t2[t],f='#fde68a',fs=10,rx=3)
        b+=R(x,126,64,28,str(cv[t]),f='#fecaca' if t==6 else '#f1f5f9',fs=12,rx=3,s='#c0392b' if t==6 else '#333')
    b+=T(80,178,'Expected 2; got 1 (lost update)',12,'start',fill='#c0392b',b=True)
    return S(500,190,b,"Race condition timeline")
@fig('m5/m5-tlp-threads','multicore',"<b>Notice:</b> each core has its own L1 cache and (with SMT) several hardware threads; the cores share the L2/L3 cache and main memory, which is where coherence and contention arise.")
def _():
    b=''
    for i in range(4):
        x=15+i*135;b+=R(x,15,125,80,'',f='#cffafe')+T(x+62,32,f'Core {i}',12,b=True)+R(x+8,40,52,22,'thread A',f='#fff',fs=9,rx=2)+R(x+65,40,52,22,'thread B',f='#fff',fs=9,rx=2)+R(x+8,68,109,22,'L1 cache',f='#bbf7d0',fs=11,rx=2)+A(x+62,95,x+62,120)
    b+=R(15,120,530,34,'Shared L2 / L3 cache',f='#fde68a')+A(280,154,280,176)+R(15,176,530,34,'Main memory',f='#dbeafe')
    return S(560,222,b,"Multicore with shared cache")
