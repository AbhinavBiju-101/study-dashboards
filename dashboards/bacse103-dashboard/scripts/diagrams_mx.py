from figlib import *
def Wf(ch,y,x0,x1,hi=22,c='#3b4a9c',init=0):
    d=f'M{x0} {y-hi*init}';cur=init
    for x,v in ch: d+=f' L{x} {y-hi*cur} L{x} {y-hi*v}';cur=v
    return f'<path d="{d} L{x1} {y-hi*cur}" fill="none" stroke="{c}" stroke-width="2.5"/>'
@fig('m1/m1-logic-kmapx','kmap4',"<b>Notice:</b> X (don't-care) cells are used only when they enlarge a group: the X at m5 joins the green 2×2 group (w′z); the Xs at m0 and m2 are not needed. F = yz + w′z.")
def _():
    b=T(45,40,'wx\\yz',12)
    for j,l in enumerate(['00','01','11','10']): b+=T(120+j*60,40,l,13,b=True)
    vals=[['X',1,1,'X'],[0,'X',1,0],[0,0,1,0],[0,0,1,0]]
    for r,l in enumerate(['00','01','11','10']):
        b+=T(60,78+r*45,l,13,'end',b=True)
        for c in range(4): b+=R(90+c*60,50+r*45,60,45,'',rx=0)+T(120+c*60,80+r*45,vals[r][c],16,b=vals[r][c]!=0,fill='#888' if vals[r][c]=='X' else '#222')
    b+=R(214,54,52,172,'',f='none',s='#c0392b',rx=22)+R(154,54,112,82,'',f='none',s='#1e8449',rx=18)
    b+=T(90,250,'red = yz',12,'start',fill='#c0392b')+T(180,250,'green = w′z (uses X at m5)',12,'start',fill='#1e8449')
    return S(420,265,b,"Four variable K-map with don't cares")
@fig('m1/m1-logic-hazard','hazard_w',"<b>Notice:</b> when A falls, AB drops before A′C rises (the inverter is slower), so F briefly dips to 0. Adding the consensus term BC keeps F at 1 throughout.")
def _():
    b=''
    sig=[('A',1,[(200,0)],'#3b4a9c'),('A′',0,[(222,1)],'#3b4a9c'),('AB',1,[(212,0)],'#0f766e'),('A′C',0,[(238,1)],'#0f766e'),('F = AB + A′C',1,[(217,0),(241,1)],'#c0392b')]
    for i,(n,init,ch,c) in enumerate(sig):
        y=45+i*50;b+=T(5,y-4,n,12,'start',b=True)+Wf(ch,y,110,430,init=init,c=c)
    b+='<rect x="217" y="12" width="24" height="248" fill="#c0392b" opacity="0.15"/>'+T(229,274,'glitch',11,fill='#c0392b',b=True)
    return S(450,285,b,"Static one hazard waveforms")
@fig('m1/m1-comb-compare','cmp2',"<b>Notice:</b> the two-bit comparator looks at the high bits first; only if they are equal do the low bits decide.")
def _():
    b=R(150,25,140,110,'2-bit\ncomparator',f='#e0e7ff',fs=14)+A(60,55,150,55)+T(55,59,'A1 A0',12,'end',b=True)+A(60,105,150,105)+T(55,109,'B1 B0',12,'end',b=True)
    for i,l in enumerate(['A > B','A = B','A < B']): b+=A(290,50+i*32,360,50+i*32)+T(368,54+i*32,l,13,'start',b=True)
    b+=T(10,165,'EQ = (A1⊙B1)(A0⊙B0)      GT = A1B1′ + (A1⊙B1)·A0B0′      LT = A1′B1 + (A1⊙B1)·A0′B0',11,'start',fill='#444')
    return S(470,180,b,"Two bit magnitude comparator")
@fig('m1/m1-codes-ascii','ascii_b',"<b>Notice:</b> 'A' and 'a' differ only in bit 5 (value 0x20), which is why flipping that one bit changes case.")
def _():
    b=''
    for r,(ch,bits) in enumerate([("'A' = 0x41",'01000001'),("'a' = 0x61",'01100001')]):
        y=34+r*60;b+=T(5,y+22,ch,13,'start',b=True)
        for i,v in enumerate(bits): b+=R(120+i*42,y,40,34,v,f='#fecaca' if i==2 else '#f1f5f9',fs=15,rx=3,s='#c0392b' if i==2 else '#333',b=(i==2))
    for i in range(8): b+=T(140+i*42,24,f'b{7-i}',10,fill='#555')
    return S(470,130,b,"ASCII bit patterns for A and a")
@fig('m2/m2-reg-loadreg','loadreg_d',"<b>Notice:</b> each flip-flop's D comes from a 2:1 MUX. LD = 1 selects the parallel input I; LD = 0 feeds Q back, so the value is held.")
def _():
    b=P([(10,16),(560,16)])+T(10,12,'LD',12,'start',b=True)
    for k,(x0,nm) in enumerate([(70,'1'),(350,'0')]):
        y0=40;b+=R(x0,y0,50,60,'2:1\nMUX',f='#fef3c7',fs=11)+A(x0-30,y0+15,x0,y0+15)+T(x0-34,y0+19,'I'+nm,12,'end',b=True)+A(x0+25,16,x0+25,y0+3)+Dt(x0+25,16)
        b+=A(x0+50,y0+30,x0+90,y0+30)+R(x0+90,y0+10,80,50,'D FF',f='#e0f2f1')+A(x0+170,y0+30,x0+215,y0+30)+T(x0+222,y0+34,'Q'+nm,12,'start',b=True)
        b+=P([(x0+195,y0+30),(x0+195,y0+85),(x0-15,y0+85),(x0-15,y0+45),(x0,y0+45)],arrow=True)+Dt(x0+195,y0+30)+T(x0+90,y0+100,'hold path',10,fill='#555')
    return S(620,150,b,"Register with load")
@fig('m2/m2-cnt-decade','decade_c',"<b>Notice:</b> the decade counter resets when it first reaches 1010 (NAND of Q3 and Q1). The carry Q3·Q0 is high only in state 9 and advances the tens decade.")
def _():
    b=R(40,25,150,70,'Units decade\n0 → 9',f='#ccfbf1',fs=13)+A(5,60,40,60)+T(5,52,'clock',11,'start')+A(190,60,260,60)+T(225,52,'carry',11)+T(225,72,'(at 9)',10)+R(260,25,150,70,'Tens decade\n0 → 9',f='#99f6e4',fs=13)+A(410,60,470,60)+T(475,64,'carry out',11,'start')
    b+=R(95,125,40,34,'3',f='#fff',fs=18,b=True)+A(115,95,115,125)+T(115,178,'units digit',11)+R(315,125,40,34,'7',f='#fff',fs=18,b=True)+A(335,95,335,125)+T(335,178,'tens digit',11)
    b+=T(280,200,'after 73 clocks the display reads 73; after 100 it wraps to 00 and carries out',11,'middle',fill='#555')
    return S(560,212,b,"Cascaded decade counters")
@fig('m2/m2-timing-meta','sync2',"<b>Notice:</b> FF1 may go metastable when the asynchronous input changes near the edge, but it has a full clock period to settle before FF2 samples it.")
def _():
    b=T(5,64,'Async\ninput',11,'start')+A(45,60,100,60)+R(100,30,80,60,'FF1',f='#fecaca',fs=14)+A(180,60,240,60)+R(240,30,80,60,'FF2',f='#e0f2f1',fs=14)+A(320,60,390,60)+T(395,64,'Synchronized',12,'start',b=True)+T(210,22,'FF1 may be metastable',10,fill='#c0392b')
    b+=P([(60,130),(340,130)])+T(30,134,'CLK',12,'start',b=True)
    for x in (140,280): b+=P([(x,130),(x,90)],arrow=True)+Dt(x,130)
    b+=f'<line x1="75" y1="10" x2="75" y2="115" stroke="#999" stroke-dasharray="5 4"/>'+T(75,8,'other clock domain | this clock domain',10,'start',fill='#666')
    return S(500,150,b,"Two flip flop synchronizer")
@fig('m3/m3-mult-addsub','ovf_d',"<b>Notice:</b> V = c(n−1) XOR c(n): the carry into the sign-bit stage compared with the carry out of it. Different carries mean the result left the representable range.")
def _():
    b=R(180,40,120,90,'Full adder\nbit n−1\n(sign bit)',f='#e0e7ff',fs=12)+A(120,85,180,85)+T(115,80,'c(n−1)',12,'end',b=True)+A(300,85,360,85)+T(365,89,'c(n)',12,'start',b=True)
    b+=A(225,22,225,40)+T(222,16,'A(n−1)',10,'end')+A(255,22,255,40)+T(258,16,'B(n−1)',10,'start')+A(240,130,240,160)+T(246,160,'S(n−1)',10,'start')
    g,a,c,o=G('xor',200,185);b+=g+P([(145,85),(145,195),(200,195)],arrow=True)+Dt(145,85)+P([(330,85),(330,215),(200,215)],arrow=True)+Dt(330,85)+A(250,205,320,205)+T(326,209,'V (overflow)',12,'start',b=True)
    return S(520,245,b,"Overflow detection circuit")
@fig('m3/m3-isa-c2asm','ifelse_fc',"<b>Notice:</b> the compiler tests the opposite condition and branches away: B.NE jumps to Else, otherwise the then-part runs and B Exit skips the else-part.")
def _():
    b=R(110,5,180,32,'SUBS XZR, X22, X23',f='#ffedd5')+A(200,37,200,60)+D(200,95,170,70,'i == j ?\nB.NE Else',f='#fef3c7',fs=11)
    b+=A(200,130,200,160)+T(210,148,'yes (fall through)',10,'start')+R(110,160,180,32,'ADD X19, X20, X21',f='#bbf7d0')+P([(200,192),(200,210),(200,225)])+P([(285,95),(385,95),(385,160)],arrow=True)+T(300,88,'no',11)
    b+=R(300,160,170,32,'Else: SUB X19, X20, X21',f='#fecaca',fs=11)+P([(385,192),(385,249),(270,249)],arrow=True)+P([(200,192),(200,235)],arrow=True)+R(130,235,140,28,'Exit:',f='#e5e7eb',rx=14)
    return S(490,275,b,"If else flowchart")
@fig('m3/m3-dp-pcupdate','pc_logic',"<b>Notice:</b> two adders run in parallel (PC + 4 and PC + offset×4); the branch AND zero decision selects which one becomes the next PC.")
def _():
    b=R(10,105,44,40,'PC',f='#fed7aa')+P([(54,125),(85,125),(85,48),(110,48)],arrow=True)+Dt(85,125)+P([(85,125),(85,168),(110,168)],arrow=True)
    b+=R(110,30,70,36,'Add',f='#ffedd5')+T(145,24,'+ 4',11)+R(110,150,70,36,'Add',f='#ffedd5')+R(5,205,100,34,'Offset (sign-ext.)\n× 4',f='#ffedd5',fs=10)+P([(105,222),(145,222),(145,186)],arrow=True)
    b+=P([(180,48),(250,48),(250,70),(268,70)],arrow=True)+P([(180,168),(250,168),(250,110),(268,110)],arrow=True)+R(268,55,30,70,'M\nu\nx',f='#fff',fs=10)+T(262,64,'0',9,'end')+T(262,116,'1',9,'end')
    g,a,c,o=G('and',200,205);b+=g+T(195,219,'Branch',10,'end')+T(195,239,'Zero',10,'end')+P([(250,225),(283,225),(283,127)],arrow=True)+T(290,150,'PCSrc',10,'start')
    b+=P([(298,90),(340,90),(340,12),(32,12),(32,105)],arrow=True)
    return S(380,250,b,"PC update logic")
@fig('m4/m4-cache-perf','two_lvl',"<b>Notice:</b> each level filters the accesses the previous one missed: 5% reach L2, and only 20% of those (1% overall) reach memory.")
def _():
    b=R(10,30,70,50,'CPU',f='#ede9fe')+A(80,55,130,55)+R(130,30,90,50,'L1 cache',f='#ddd6fe')+A(220,55,290,55)+T(255,48,'5% miss',10)+R(290,30,90,50,'L2 cache',f='#c4b5fd')+A(380,55,450,55)+T(415,48,'20% miss',10)+R(450,30,90,50,'Memory',f='#dbeafe')
    b+=T(175,100,'hit 1 ns',11)+T(335,100,'hit 10 ns',11)+T(495,100,'100 ns',11)+T(280,135,'AMAT = 1 + 0.05 × (10 + 0.2 × 100) = 2.5 ns',13,b=True)
    return S(560,150,b,"Two level cache hierarchy")
@fig('m4/m4-hier-locality','loc_arr',"<b>Notice:</b> arrays are stored row by row. Walking along a row touches neighbouring addresses (good spatial locality); walking down a column jumps by a whole row each step.")
def _():
    b=T(100,16,'Row order (stride 1)',12,b=True)+T(330,16,'Column order (stride 4)',12,b=True)
    for g,x0 in ((0,40),(1,270)):
        for r in range(4):
            for c in range(4): b+=R(x0+c*40,26+r*34,40,34,str(r*4+c),f='#f1f5f9',fs=11,rx=0,sw=1.5)
    for r in range(4): b+=A(44,26+r*34+29,196,26+r*34+29,c='#c0392b')
    for c in range(4): b+=A(270+c*40+34,30,270+c*40+34,160,c='#1e40af')
    b+=T(100,175,'accesses: 0 1 2 3 4 5 …',11,fill='#c0392b')+T(335,175,'accesses: 0 4 8 12 1 5 …',11,fill='#1e40af')
    return S(450,190,b,"Row versus column traversal")
@fig('m4/m4-io-dma','dma_seq',"<b>Notice:</b> the CPU takes part only at the start (set-up) and the end (completion interrupt); in between the DMA controller moves each word itself.")
def _():
    xs=[60,180,300,420];nm=['CPU','DMA ctrl','Device','Memory'];b=''
    for x,n in zip(xs,nm): b+=R(x-35,5,70,28,n,f='#ede9fe',fs=11)+f'<line x1="{x}" y1="33" x2="{x}" y2="270" stroke="#aaa" stroke-dasharray="4 3"/>'
    b+=A(60,60,180,60)+T(120,53,'1 set-up: addr, count',10)+A(300,100,180,100)+T(240,93,'2 data ready',10)+A(180,135,420,135)+T(300,128,'3 write word to memory (bus master)',10)
    b+=T(300,165,'… repeat for every word …',10,fill='#555',i=True)+A(180,215,60,215,c='#c0392b')+T(120,208,'4 interrupt: done',10,fill='#c0392b')
    b+=R(52,70,16,130,'',f='#bbf7d0',rx=2,sw=1)+T(95,140,'CPU free',10,'start',fill='#166534')
    return S(480,280,b,"DMA transfer sequence")
@fig('m4/m4-io-daisy','daisychn',"<b>Notice:</b> the acknowledge signal travels through devices in order, so Device 1 has the highest priority and Device 3 the lowest.")
def _():
    b=R(10,70,70,60,'CPU',f='#ede9fe',fs=13)+P([(45,70),(45,30),(400,30)])+T(200,22,'INT request (shared, wired-OR)',10)
    for i in range(3):
        x=150+i*110;b+=R(x,70,80,60,f'Device {i+1}',f='#fef3c7',fs=12)+A(x+40,70,x+40,32)
    b+=A(80,100,150,100,c='#c0392b')+T(115,92,'INTA',10,fill='#c0392b')+A(230,100,260,100,c='#c0392b')+A(340,100,370,100,c='#c0392b')
    b+=T(190,150,'highest priority',10,fill='#555')+T(410,150,'lowest priority',10,fill='#555')
    return S(470,165,b,"Daisy chain interrupt priority")
@fig('m5/m5-stack-nvic','nvic_f',"<b>Notice:</b> hardware pushes these 8 words (32 bytes) before the handler's first instruction. The return address is at SP + 24.")
def _():
    sl=[('xPSR',28),('return PC',24),('LR',20),('R12',16),('R3',12),('R2',8),('R1',4),('R0',0)];b=T(105,14,'higher addresses',10,fill='#555')
    for i,(n,o) in enumerate(sl): b+=R(50,22+i*28,110,28,n,f='#cffafe' if o in(24,28) else '#f1f5f9',fs=12,rx=0,sw=1.5)+T(170,40+i*28,f'SP + {o}',11,'start',fill='#555')
    b+=A(14,22+7*28+14,48,22+7*28+14,c='#0e7490')+T(8,22+7*28+8,'SP',12,'start',b=True,fill='#0e7490')+T(105,262,'lower addresses (SP after entry)',10,fill='#555')
    return S(300,272,b,"Cortex-M exception stack frame")
@fig('m6/m6-hetero-chiplet','chiplet_d',"<b>Notice:</b> several small dies and stacked memory sit side by side on one interposer inside a single package. Small dies yield better (see the example).")
def _():
    b=R(10,10,520,170,'',f='#f8fafc',s='#6b7280')+T(20,28,'Package',11,'start',b=True,fill='#6b7280')+R(25,130,490,36,'Silicon interposer / package substrate',f='#e5e7eb',fs=11)
    for i,(l,f) in enumerate([('CPU\nchiplet','#fecdd3'),('CPU\nchiplet','#fecdd3'),('GPU\nchiplet','#fbcfe8'),('I/O\nchiplet','#d1fae5')]): b+=R(30+i*95,50,85,70,l,f=f,fs=12)
    for k in range(3): b+=R(430,48+k*14,80,14,'HBM layer',f='#bfdbfe',fs=9,rx=1,sw=1)
    b+=R(430,95,80,25,'HBM base',f='#93c5fd',fs=9,rx=1,sw=1)
    return S(540,195,b,"Chiplet package")
@fig('m6/m6-emerging-edge','edge_d',"<b>Notice:</b> doing inference on the device means only a small result crosses the radio, saving latency, bandwidth and energy.")
def _():
    b=R(10,40,80,50,'Sensor',f='#e5e7eb')+A(90,65,130,65)+T(110,55,'raw',10)+R(130,30,140,70,'Microcontroller\nTinyML model\n(8-bit weights)',f='#cffafe',fs=11)+A(270,65,320,65)+T(295,55,'result',10)+R(320,40,70,50,'Radio',f='#fef3c7')+A(390,65,430,65)+R(430,40,80,50,'Cloud',f='#dbeafe')
    b+=T(160,125,'decides locally',11,fill='#0e7490',b=True)+T(350,125,'only small messages are sent',11,fill='#555')
    return S(530,145,b,"Edge inference pipeline")
