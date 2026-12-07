from figlib import *
import math
@fig('m1/m1-logic-gates','gates',"<b>Notice:</b> a bubble means inversion (NAND, NOR, NOT). XOR is OR with an extra curved line on its input side; XNOR is XOR with a bubble.")
def _():
    b='';names=[('and',"AND  Y = A·B"),('or',"OR  Y = A+B"),('not',"NOT  Y = A′"),('nand',"NAND  Y = (A·B)′"),('nor',"NOR  Y = (A+B)′"),('xor',"XOR  Y = A⊕B")]
    for i,(k,l) in enumerate(names):
        x=50+(i%3)*165;y=30+(i//3)*100;o,a,c,out=G(k,x,y);b+=o
        b+=f'<line x1="{x-25}" y1="{a[1]}" x2="{a[0]}" y2="{a[1]}" stroke="#333" stroke-width="2"/>'
        if c: b+=f'<line x1="{x-25}" y1="{c[1]}" x2="{c[0]}" y2="{c[1]}" stroke="#333" stroke-width="2"/>'
        b+=f'<line x1="{out[0]}" y1="{out[1]}" x2="{out[0]+25}" y2="{out[1]}" stroke="#333" stroke-width="2"/>'+T(x+25,y+62,l,12)
    return S(540,210,b,"Logic gate symbols")
@fig('m1/m1-comb-adder','fulladder',"<b>Notice:</b> P = A⊕B is shared: it makes the sum (with Cin) and decides whether an incoming carry is passed on. Cout = AB + P·Cin.")
def _():
    b=T(10,44,'A',13,'start')+T(10,64,'B',13,'start')+T(10,239,'Cin',13,'start')
    x1,a1,b1,o1=G('xor',100,30);x2,a2,b2,o2=G('xor',260,70);n1,a3,b3,o3=G('and',200,130);n2,a4,b4,o4=G('and',200,190);r,a5,b5,o5=G('or',330,160)
    b+=x1+x2+n1+n2+r
    b+=P([(30,40),(100,40)])+P([(30,60),(100,60)])+P([(60,40),(60,140),(200,140)])+P([(80,60),(80,160),(200,160)])+Dt(60,40)+Dt(80,60)
    b+=P([(150,50),(180,50),(180,80),(260,80)])+P([(180,80),(180,200),(200,200)])+Dt(180,80)+T(160,44,'P',11)
    b+=P([(30,235),(165,235),(165,100),(260,100)])+P([(165,220),(200,220)])+Dt(165,220)
    b+=P([(250,150),(290,150),(290,170),(330,170)])+P([(250,210),(290,210),(290,190),(330,190)])
    b+=A(310,90,390,90)+T(405,94,'S',13,'start',b=True)+A(380,180,440,180)+T(455,184,'Cout',13,'start',b=True)
    return S(520,260,b,"Full adder logic circuit")
@fig('m1/m1-comb-encdec','decoder',"<b>Notice:</b> each output is one AND gate fed by the inputs or their complements, i.e. one minterm per output (D0 = A′B′ … D3 = AB).")
def _():
    b=T(8,19,'A',13,'start')+T(8,39,'B',13,'start')
    b+=P([(25,15),(60,15),(60,225)])+P([(25,35),(140,35),(140,245)])
    n1,_,_,_=G('not',68,50);b+=n1+P([(60,70),(68,70)])+P([(118,70),(118,135)])
    n2,_,_,_=G('not',148,80);b+=n2+P([(140,100),(148,100)])+P([(198,100),(198,200)])
    b+=T(124,62,'A′',11)+T(204,92,'B′',11)
    ys=[80,125,170,215];taps=[((118,90),(198,110)),((118,135),(140,155)),((60,180),(198,200)),((60,225),(140,245))]
    for k,y in enumerate(ys):
        o,a,c,out=G('and',220,y);b+=o;(p1,p2)=taps[k]
        b+=P([p1,(220,p1[1])])+P([p2,(220,p2[1])])+Dt(*p1)+Dt(*p2)+A(270,y+20,320,y+20)+T(330,y+25,f'D{k}',13,'start',b=True)
    return S(400,270,b,"2 to 4 decoder circuit")
@fig('m1/m1-comb-mux','mux_f',"<b>Notice:</b> with A, B as selects, each data input only needs C, C′, 0 or 1. This is the implementation of F = Σm(1,2,6,7) from the example below.")
def _():
    b=R(0,0,0,0)  # noop
    b=f'<polygon points="170,20 270,45 270,155 170,180" fill="#fff" stroke="#333" stroke-width="2"/>'
    for i,l in enumerate(['C',"C′",'0','1']):
        y=52+i*32;b+=A(110,y,170,y)+T(105,y+4,l,13,'end',b=True)+T(180,y+4,f'I{i}',11,'start')
    b+=A(270,100,340,100)+T(350,104,'F',14,'start',b=True)+T(220,110,'4:1\nMUX',13)
    b+=A(200,215,200,168)+A(240,215,240,163)+T(200,232,'S1 = A',12)+T(245,232,'S0 = B',12,'start')
    return S(420,245,b,"4 to 1 MUX implementing a function")
@fig('m1/m1-comb-cla','cla',"<b>Notice:</b> every carry comes straight out of the look-ahead block, so no stage waits for the one before it. Each sum bit is Sᵢ = Pᵢ ⊕ Cᵢ.")
def _():
    b=''
    for i in range(4):
        x=40+i*115;b+=T(x+40,14,f'A{i} B{i}',11)+A(x+40,18,x+40,40)+R(x,40,80,34,f'PG{i}',f='#e0e7ff')+A(x+25,74,x+25,102)+A(x+55,74,x+55,102)+T(x+10,92,'P',10,'end')+T(x+68,92,'G',10,'start')
        b+=A(x+40,162,x+40,196)+T(x+48,182,f'C{i}',11,'start')+R(x,196,80,34,f'S{i} = Pᵢ⊕Cᵢ',f='#fef3c7',fs=11)+A(x+40,230,x+40,252)+T(x+40,266,f'S{i}',12,b=True)
    b+=R(30,102,460,60,'Carry look-ahead logic\nC1 = G0 + P0·C0   C2 = G1 + P1·G0 + P1·P0·C0   …   C4',f='#fde68a',fs=12)
    b+=A(5,132,30,132)+T(5,122,'C0',11,'start')+A(490,132,515,132)+T(512,122,'C4',11,'end')
    return S(520,275,b,"Carry look-ahead adder block diagram")
@fig('m1/m1-comb-subtr','addsub',"<b>Notice:</b> M = 0 passes B unchanged and Cin = 0 (add). M = 1 inverts B and adds Cin = 1, which is 2's complement (subtract).")
def _():
    b=P([(40,22),(40,230),(300,230)],arrow=False)+A(300,230,300,213)+T(310,234,'Cin = M',12,'start')+T(40,14,'M',13,b=True)
    for i in range(4):
        y=30+i*45;b+=T(8,y+13,f'B{3-i}',12,'start')+A(30,y+8,95,y+8)+P([(40,y+24),(95,y+24)])+Dt(40,y+24)+R(95,y,55,32,'⊕',f='#fff',fs=16)+A(150,y+16,230,y+16)
    b+=T(300,12,'A[3:0]',12)+A(300,18,300,30)+R(230,30,140,180,'4-bit\nadder',f='#e0e7ff',fs=14)+A(370,60,440,60)+T(450,64,'Cout',12,'start')+A(370,120,440,120)+T(450,124,'S[3:0]',12,'start')
    return S(520,250,b,"Adder subtractor")
@fig('m1/m1-codes-gray','gray',"<b>Notice:</b> the top bit is copied; every other Gray bit is the XOR of two neighbouring binary bits: gᵢ = bᵢ₊₁ ⊕ bᵢ.")
def _():
    xs=[60,170,280,390];b='';
    for j,l in enumerate(['b3','b2','b1','b0']): b+=T(xs[j],22,l,14,b=True)+T(xs[j],165,'g'+str(3-j),14,b=True)
    b+=A(xs[0],30,xs[0],148)
    for j in range(1,4):
        b+=A(xs[j],30,xs[j],72)+P([(xs[j-1]+14,36),(xs[j-1]+14,52),(xs[j]-40,52),(xs[j]-40,90),(xs[j]-17,90)],arrow=True)
        b+=Ci(xs[j],90,16,'⊕',fs=16)+A(xs[j],106,xs[j],148)
    return S(450,180,b,"Binary to Gray code converter")
@fig('m1/m1-logic-canon','kmap3',"<b>Notice:</b> the majority function F = Σm(3,5,6,7) has three overlapping pairs: BC, AC, AB, so F = AB + AC + BC.")
def _():
    b=T(40,52,'A\\BC',12)
    for j,l in enumerate(['00','01','11','10']): b+=T(110+j*60,52,l,13,b=True)
    vals=[[0,0,1,0],[0,1,1,1]]
    for r in range(2):
        b+=T(55,100+r*50,str(r),13,b=True)
        for c in range(4): b+=R(80+c*60,65+r*50,60,50,'',f='#fff',rx=0)+T(110+c*60,95+r*50,vals[r][c],16,b=vals[r][c]==1)
    b+=R(204,69,52,92,'',f='none',s='#c0392b',rx=22)+R(144,119,112,42,'',f='none',s='#1e8449',rx=20)+R(204,114,112,42,'',f='none',s='#7a2e8e',rx=20)
    b+=T(80,190,'red = BC',12,'start',fill='#c0392b')+T(160,190,'green = AC',12,'start',fill='#1e8449')+T(250,190,'purple = AB',12,'start',fill='#7a2e8e')
    return S(340,205,b,"K-map for the majority function")
@fig('m1/m1-logic-univ','nandnand',"<b>Notice:</b> three NAND gates replace AND–OR: the first level builds (AB)′ and (CD)′, the output NAND combines them to AB + CD.")
def _():
    o1,a1,b1,x1=G('nand',90,20);o2,a2,b2,x2=G('nand',90,100);o3,a3,b3,x3=G('nand',250,60)
    b=o1+o2+o3
    for (p,l) in [(a1,'A'),(b1,'B'),(a2,'C'),(b2,'D')]: b+=A(40,p[1],p[0],p[1])+T(35,p[1]+4,l,13,'end',b=True)
    b+=P([(141,40),(200,40),(200,70),(250,70)])+P([(141,120),(200,120),(200,90),(250,90)])+A(301,80,360,80)+T(370,84,'F = AB + CD',13,'start',b=True)
    return S(520,160,b,"NAND-NAND implementation")
@fig('m1/m1-numrep-fixed','wheel',"<b>Notice:</b> the same 4-bit patterns read as 0 to 15 (inner label) or −8 to +7 (outer). Adding 1 walks clockwise, and the wrap from 0111 to 1000 is where signed overflow happens.")
def _():
    cx,cy=210,160;b=Ci(cx,cy,100,'',f='#f8fafc')+T(cx,cy-4,"4-bit",13,b=True)+T(cx,cy+13,"2's complement",12)
    for k in range(16):
        ang=math.radians(-90+k*22.5);x=cx+100*math.cos(ang);y=cy+100*math.sin(ang);sv=k if k<8 else k-16
        b+=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#3b4a9c"/>'
        xi=cx+76*math.cos(ang);yi=cy+76*math.sin(ang);xo=cx+124*math.cos(ang);yo=cy+124*math.sin(ang)
        b+=T(f'{xi:.1f}',f'{yi+4:.1f}',format(k,'04b'),10)+T(f'{xo:.1f}',f'{yo+4:.1f}',('+' if sv>0 else '')+str(sv),12,fill='#c0392b' if sv<0 else '#1e4fa0',b=True)
    return S(420,320,b,"Two's complement number wheel")
@fig('m1/m1-numrep-float','ieee_ex',"<b>Notice:</b> the stored fraction is only the bits after the implied leading 1 (1.10101…), and the exponent field holds 2 + 127 = 129.")
def _():
    b=R(10,30,40,44,'1',f='#f4c7c3')+R(50,30,160,44,'1000 0001',f='#c9daf8')+R(210,30,300,44,'1010 1000 0000 0000 0000 000',f='#d9ead3',fs=11)
    b+=T(30,95,'sign',11)+T(130,95,'exponent = 129',11)+T(360,95,'fraction = .10101',11)+T(260,18,'−6.625  =  −1.10101 × 2²  =  0xC0D40000',13,b=True)
    return S(520,110,b,"IEEE 754 encoding of -6.625")
