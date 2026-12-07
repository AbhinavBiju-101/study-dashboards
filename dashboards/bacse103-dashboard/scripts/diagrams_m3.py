from figlib import *
@fig('m3/m3-mult-shiftadd','sa_hw',"<b>Notice:</b> one adder is reused every step. Q0 decides whether M is added; then A:Q shifts right, and Q fills up with product bits as the multiplier bits are used.")
def _():
    b=R(170,10,130,34,'M (multiplicand)',f='#ffedd5')+A(235,44,235,92)+R(170,92,130,36,'n-bit adder',f='#fed7aa')
    b+=R(50,170,150,40,'A (accumulator)',f='#ffedd5')+R(230,170,170,40,'Q (multiplier)',f='#ffedd5')
    b+=P([(120,170),(120,110),(170,110)],arrow=True)+P([(235,128),(235,150),(150,150),(150,170)],arrow=True)
    b+=A(200,190,230,190)+T(215,222,'shift right',11)+A(370,170,370,128)+R(340,92,170,36,'Control: Q0 = 1 → add',f='#fef3c7',fs=11)+A(340,110,300,110)
    b+=T(265,242,'(A has n+1 bits to keep the carry)',11,fill='#555')
    return S(530,252,b,"Shift and add multiplier hardware")
@fig('m3/m3-mult-booth','booth_fc',"<b>Notice:</b> the pair (Q0, Q−1) picks subtract, add or nothing, and every step ends with an arithmetic shift that keeps the sign bit.")
def _():
    b=R(110,5,180,30,'A = 0, Q−1 = 0, count = n',rx=15,f='#ffedd5')+A(200,35,200,60)+D(200,100,190,70,'Q0 Q−1 = ?',f='#fef3c7')
    b+=P([(105,100),(80,100),(80,170)],arrow=True)+T(70,95,'10',12,b=True)+A(200,135,200,170)+T(212,152,'00 / 11',11,'start')+P([(295,100),(320,100),(320,170)],arrow=True)+T(330,95,'01',12,b=True)
    b+=R(20,170,120,40,'A ← A − M')+R(140,170,120,40,'no change')+R(260,170,120,40,'A ← A + M')
    b+=P([(80,210),(80,232),(320,232)])+P([(200,210),(200,232)])+P([(320,210),(320,232)])+A(200,232,200,255)
    b+=R(105,255,190,40,'Arithmetic shift right\nA, Q, Q−1',f='#ffedd5')+A(200,295,200,322)+D(200,355,190,60,'count − 1 = 0 ?',f='#fef3c7')
    b+=A(200,385,200,412)+T(212,402,'yes',11,'start')+R(110,412,180,32,'A:Q = product',rx=15,f='#bbf7d0')
    b+=P([(295,355),(430,355),(430,48),(205,48)],arrow=True)+T(340,348,'no',11)
    return S(470,455,b,"Booth algorithm flowchart")
@fig('m3/m3-div-restoring','rest_fc',"<b>Notice:</b> if A − M is negative the divisor did not fit: the quotient bit is 0 and A is restored. Otherwise the quotient bit is 1.")
def _():
    b=R(100,5,200,30,'A = 0, Q = dividend, count = n',rx=15,f='#ffedd5')+A(200,35,200,58)+R(120,58,160,34,'Shift A:Q left',f='#ffedd5')+A(200,92,200,112)+R(120,112,160,34,'A ← A − M',f='#ffedd5')+A(200,146,200,168)
    b+=D(200,205,170,70,'A < 0 ?',f='#fef3c7')+P([(115,205),(70,205),(70,262)],arrow=True)+T(80,198,'yes',11,'start')+P([(285,205),(330,205),(330,262)],arrow=True)+T(300,198,'no',11,'start')
    b+=R(10,262,120,44,'Q0 ← 0\nA ← A + M',f='#fecaca',fs=11)+R(270,262,120,34,'Q0 ← 1',f='#bbf7d0')
    b+=P([(70,306),(70,325),(330,325)])+P([(330,296),(330,325)])+A(200,325,200,332)+D(200,362,170,60,'count − 1 = 0 ?',f='#fef3c7')
    b+=P([(285,362),(410,362),(410,75),(280,75)],arrow=True)+T(350,355,'no',11)+A(200,392,200,418)+T(212,410,'yes',11,'start')+R(80,418,240,34,'Q = quotient,  A = remainder',rx=15,f='#bbf7d0')
    return S(440,462,b,"Restoring division flowchart")
@fig('m3/m3-isa-formats','fmt_bits',"<b>Notice:</b> bit widths are drawn to scale. Every format is 32 bits, and Rn, Rd and Rt always sit in the same low-order positions.")
def _():
    F=[('R',[('opcode',11),('Rm',5),('shamt',6),('Rn',5),('Rd',5)]),('I',[('opcode',10),('immediate',12),('Rn',5),('Rd',5)]),('D',[('opcode',11),('address',9),('op2',2),('Rn',5),('Rt',5)]),('B',[('opcode',6),('address',26)]),('CB',[('opcode',8),('address',19),('Rt',5)])]
    col=lambda n:'#e0e7ff' if n=='opcode' else ('#fef3c7' if n in('Rn','Rm','Rd','Rt') else '#dcfce7');b=''
    for i,(nm,fs) in enumerate(F):
        y=26+i*52;b+=T(10,y+24,nm,14,'start',b=True);x=50;b+=T(50,y-4,'31',10,'start')+T(498,y-4,'0',10,'end')
        for n,w in fs:
            b+=R(x,y,w*14.4,34,n+(f' ({w})' if w>6 else ''),f=col(n),fs=11 if w>6 else 9,rx=0,sw=1.5);x+=w*14.4
    return S(520,290,b,"LEGv8 instruction formats to scale")
@fig('m3/m3-isa-cycle','cyc',"<b>Notice:</b> after every instruction the CPU checks for a pending interrupt, then fetches the next one from the updated PC.")
def _():
    n=[('Fetch\nIR ← M[PC]\nPC ← PC + 4',30,20),('Decode\nread opcode,\nregisters',200,20),('Execute\nALU / address /\nbranch',370,20),('Memory\nload or store',370,130),('Write-back\nRd ← result',200,130),('Interrupt\ncheck',30,130)]
    b=''
    for t,x,y in n: b+=R(x,y,140,60,t,f='#ffedd5',fs=11)
    b+=A(170,50,200,50)+A(340,50,370,50)+A(440,80,440,130)+A(370,160,340,160)+A(200,160,170,160)+A(100,130,100,80)
    b+=T(285,215,'(Memory and write-back apply to loads, stores and ALU results)',11,fill='#555')
    return S(540,230,b,"Instruction cycle")
@fig('m3/m3-isa-modes','modes_d',"<b>Notice:</b> the number of arrows is the number of memory accesses: immediate 0, direct 1, indirect 2, register indirect 1 (plus the register read).")
def _():
    rows=[('Immediate',[('op | 100',0)],'operand = 100 (no memory access)'),('Direct',[('op | 100',0),('M[100] = 200',1)],'operand = 200'),('Indirect',[('op | 100',0),('M[100] = 200',1),('M[200] = 300',1)],'operand = 300'),('Register indirect',[('op | R1',0),('R1 = 4',1),('M[4] = 55',1)],'operand = 55')]
    b=''
    for i,(t,boxes,d) in enumerate(rows):
        y=34+i*62;b+=T(8,y-8,t,12,'start',b=True)
        for k,(l,arr) in enumerate(boxes):
            x=10+k*125;b+=R(x,y,105,30,l,f='#ede9fe' if k==0 else '#fff',fs=11)
            if k: b+=A(x-20,y+15,x,y+15)
        b+=T(10+len(boxes)*125+5,y+19,d,11,'start',fill='#555')
    return S(560,290,b,"Addressing modes")
@fig('m3/m3-dp-multi','mc_fsm',"<b>Notice:</b> every instruction shares Fetch and Decode, then takes its own path; the control unit is this state machine (Module 2). Each finishing state returns to Fetch (arrows omitted).")
def _():
    b=R(10,110,100,36,'S0 Fetch',f='#fed7aa')+A(110,128,130,128)+R(130,110,100,36,'S1 Decode /\nreg read',f='#fed7aa',fs=11)
    b+=R(270,20,100,36,'R-format\nexecute',f='#fff',fs=11)+A(370,38,410,38)+R(410,20,100,36,'R-format\nwrite Rd',f='#bbf7d0',fs=11)
    b+=R(270,100,100,36,'Address\ncalculation',f='#fff',fs=11)+A(370,118,410,118)+R(410,100,100,36,'Memory read\n(LDUR)',f='#fff',fs=11)+A(510,118,540,118)+R(540,100,100,36,'Write-back\nRt ← MDR',f='#bbf7d0',fs=11)
    b+=R(410,180,100,36,'Memory write\n(STUR)',f='#bbf7d0',fs=11)+P([(320,136),(320,198),(410,198)],arrow=True)
    b+=R(270,240,100,36,'CBZ\ncompletion',f='#bbf7d0',fs=11)
    b+=P([(230,128),(250,128),(250,38),(270,38)],arrow=True)+P([(250,128),(250,118),(270,118)],arrow=True)+P([(250,128),(250,258),(270,258)],arrow=True)+Dt(250,128)
    b+=T(256,75,'R',11,'start',fill='#c0392b')+T(256,200,'CBZ',11,'start',fill='#c0392b')+T(374,110,'LDUR',10)+T(340,190,'STUR',10)
    return S(660,285,b,"Multicycle control state machine")
@fig('m3/m3-dp-single','dp_ctl',"<b>Notice:</b> the control unit reads the opcode and drives the select and enable lines (dashed). PC update logic is omitted here for clarity. The write-back path loops under the register file.")
def _():
    b=R(8,100,44,40,'PC',f='#fed7aa')+A(52,120,78,120)+R(78,90,72,60,'Instr.\nmemory',f='#ffedd5',fs=11)+A(150,120,195,120)
    b+=R(195,90,82,80,'Register\nfile',f='#ffedd5',fs=11)+R(110,190,72,28,'Sign ext.',f='#ffedd5',fs=11)+P([(165,120),(165,190)],arrow=True)+Dt(165,120)
    b+=A(277,115,300,115)+R(300,95,26,60,'M\nu\nx',f='#fff',fs=10)+A(326,125,345,125)+R(345,95,72,70,'ALU',f='#ffedd5',fs=13)+A(417,125,450,125)
    b+=R(450,95,80,70,'Data\nmemory',f='#ffedd5',fs=11)+A(530,125,555,125)+R(555,105,26,50,'M\nu\nx',f='#fff',fs=10)+A(581,130,600,130)
    b+=P([(182,204),(313,204),(313,158)],arrow=True)+P([(600,130),(615,130),(615,245),(236,245),(236,172)],arrow=True)
    b+=R(185,8,300,32,'Control unit',f='#fef3c7',fs=13)+P([(114,90),(114,24),(185,24)],arrow=True)+T(105,70,'opcode',10,'end')
    for x,y in [(236,90),(313,95),(380,95),(490,95),(568,105)]: b+=A(x,40,x,y,c='#c0392b',d=True) if x in(236,313,380,490,568) else ''
    b+=T(492,18,'RegWrite, ALUSrc,\nALUOp, MemRead,\nMemWrite, MemtoReg',10,'start',fill='#c0392b')
    return S(640,260,b,"Single-cycle datapath with control signals")
@fig('m3/m3-arch-cpu','cpu_bus',"<b>Notice:</b> everything shares one internal bus here, so transfers happen one at a time. Registers MAR and MDR are the CPU's only link to memory.")
def _():
    b=P([(20,110),(470,110)],w=5)+T(15,126,'internal bus',11,'start')
    for i,(l,x) in enumerate([('PC',30),('MAR',130),('MDR',230),('IR',330)]): b+=R(x,40,80,40,l,f='#ffedd5',fs=13)+P([(x+40,80),(x+40,110)],w=3)
    b+=R(30,150,110,50,'General\nregisters',f='#ffedd5')+P([(85,110),(85,150)],w=3)+R(170,150,90,50,'ALU',f='#fed7aa',fs=14)+P([(215,110),(215,150)],w=3)+R(300,150,120,50,'Control unit',f='#fef3c7',fs=13)+A(420,175,440,175,d=True)
    b+=T(445,180,'control signals',10,'start',fill='#c0392b')+R(495,50,70,110,'Main\nmemory',f='#dbeafe',fs=13)
    b+=P([(170,40),(170,15),(530,15),(530,50)],arrow=True)+T(350,11,'address',10)+P([(270,40),(270,28),(550,28),(550,50)],arrow=True)+T(420,38,'data',10,fill='#555')
    return S(580,215,b,"CPU registers and internal bus")
@fig('m3/m3-dp-alu','alu_sym',"<b>Notice:</b> the ALU symbol (left) and a 1-bit ALU slice (right): AND, OR and an adder each compute in parallel, and the operation select chooses one result. Inverting B (Binvert) turns the adder into a subtractor.")
def _():
    b='<polygon points="40,20 130,50 130,115 40,145 40,100 62,82 40,64" fill="#ffedd5" stroke="#333" stroke-width="2"/>'+T(95,88,'ALU',15,b=True)
    b+=A(10,40,40,40)+T(8,34,'A',12,'start',b=True)+A(10,125,40,125)+T(8,120,'B',12,'start',b=True)+A(85,175,85,128)+T(85,192,'ALU control (4 bits)',11)+A(130,82,175,82)+T(180,86,'Result',12,'start',b=True)+A(120,45,120,10,)+T(125,8,'Zero',11,'start')
    b+=T(300,15,'1-bit slice',12,b=True)+T(255,45,'a',12,'end')+A(260,42,330,42)+T(255,110,'b',12,'end')+A(260,107,285,107)+R(285,92,34,30,'⊕',fs=15)+T(302,176,'Binvert',10)+A(302,162,302,123)
    b+=R(380,20,70,30,'AND',fs=11)+R(380,62,70,30,'OR',fs=11)+R(380,104,70,50,'Adder',fs=11)
    b+=P([(330,42),(345,42),(345,35),(380,35)],arrow=True)+P([(345,42),(345,77),(380,77)],arrow=True)+P([(345,42),(345,120),(380,120)],arrow=True)+Dt(345,42)
    b+=P([(319,107),(360,107),(360,45),(380,45)],arrow=True)+P([(360,87),(380,87)],arrow=True)+P([(360,107),(360,140),(380,140)],arrow=True)+Dt(360,107)+Dt(360,87)
    b+=R(490,40,40,100,'MUX\nop',f='#fef3c7',fs=11)+A(450,35,490,55)+A(450,77,490,80)+A(450,129,490,115)+A(530,90,570,90)+T(574,94,'result',11,'start')
    b+=A(430,154,430,190)+T(430,204,'CarryOut',10)+A(400,210,400,155)+T(400,224,'CarryIn',10)
    return S(640,240,b,"ALU symbol and one-bit slice")
