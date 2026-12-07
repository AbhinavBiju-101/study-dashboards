from figlib import *
@fig('m4/m4-mem-types','cells',"<b>Notice:</b> a DRAM cell is just one transistor and one capacitor (small, cheap, but the charge leaks), while an SRAM cell is a latch that holds its value as long as power is on (bigger, faster).")
def _():
    b=T(130,16,'DRAM cell',13,b=True)+A(10,70,40,70)+T(8,64,'bit line',10,'start')+R(40,50,70,40,'Access\ntransistor',f='#ede9fe',fs=11)+A(110,70,150,70)+R(150,50,80,40,'Capacitor\n(stores 1 bit)',f='#ddd6fe',fs=11)+A(75,10,75,50,d=True)+T(80,28,'word line',10,'start')
    b+=T(430,16,'SRAM cell',13,b=True)+R(350,45,150,50,'Cross-coupled inverters\n(a latch)',f='#ddd6fe',fs=11)+R(300,50,40,40,'T',f='#ede9fe')+R(510,50,40,40,'T',f='#ede9fe')+A(340,70,350,70)+A(510,70,500,70)+A(320,10,320,50,d=True)+A(530,10,530,50,d=True)+A(320,130,320,92)+A(530,130,530,92)+T(320,146,'bit',10)+T(530,146,'bit′',10)+T(425,30,'word line',10)
    return S(580,160,b,"DRAM and SRAM cells")
@fig('m4/m4-mem-addr','chipblk',"<b>Notice:</b> n address lines select one of 2ⁿ words through a decoder, and w data lines carry the word. Chip select enables the chip; write enable chooses read or write.")
def _():
    b=A(15,100,80,100)+T(8,92,'n address\nlines',11,'start')+R(80,60,90,80,'Row\ndecoder',f='#ede9fe')+A(170,100,230,100)+R(230,40,150,120,'Memory array\n2ⁿ words × w bits',f='#ddd6fe')+A(380,100,450,100)+T(458,104,'w data lines',11,'start')
    b+=A(305,10,305,40)+T(310,8,'Chip select (CS)',10,'start')+A(305,200,305,160)+T(310,212,'Write enable (WE)',10,'start')
    return S(580,225,b,"Memory chip block diagram")
@fig('m4/m4-mem-interleave','interl',"<b>Notice:</b> with four banks, words 0–3 start together and words 4–7 follow, so eight accesses take 80 ns instead of 320 ns (ideal case, 40 ns per access).")
def _():
    b=T(5,16,'Four banks (address mod 4):',12,'start',b=True)
    for k in range(4): b+=R(10+k*100,26,90,38,f'Bank {k}\n{k}, {k+4}, {k+8}…',f='#ede9fe',fs=11)
    b+=T(5,100,'One bank: 8 accesses × 40 ns = 320 ns',12,'start',b=True)
    for i in range(8): b+=R(10+i*60,108,58,26,f'w{i}',f='#fecaca',fs=11,rx=2)
    b+=T(5,168,'Four banks: 2 rounds × 40 ns = 80 ns',12,'start',b=True)
    for k in range(4):
        for r in range(2): b+=R(10+r*60,176+k*30,58,26,f'w{k+4*r}',f='#bbf7d0',fs=11,rx=2)
    return S(500,305,b,"Interleaving timeline")
@fig('m4/m4-design-map','memmap_b',"<b>Notice:</b> the top two address bits pick the row; each row owns a contiguous 4K range. Address 2A7C lands in Row 2.")
def _():
    b=''
    cols=['#ede9fe','#ddd6fe','#c4b5fd','#a78bfa']
    for i in range(4):
        y=20+i*50;b+=R(100,y,160,50,f'Row {i}\nA13A12 = {i:02b}',f=cols[i],rx=0,fs=11)+T(95,y+5,f'{i*0x1000:04X}',11,'end')
    b+=T(95,225,'3FFF',11,'end')+A(330,115,262,115)+T(335,119,'2A7C → Row 2',12,'start',b=True)
    return S(480,240,b,"Memory map")
@fig('m4/m4-design-expand','expand_c',"<b>Notice:</b> two chips side by side make a 16-bit word; four such rows give 16K words. A 2-to-4 decoder on A13 A12 enables exactly one row (the dashed group).")
def _():
    b=R(30,50,90,120,'2-to-4\ndecoder',f='#ede9fe')+A(5,90,30,90)+T(3,84,'A13',10,'start')+A(5,130,30,130)+T(3,124,'A12',10,'start')
    b+=T(330,14,'A11…A0 and R/W go to every chip',11,fill='#555')+T(255,34,'D15…D8',11)+T(375,34,'D7…D0',11)
    for r in range(4):
        y=44+r*52;ob=65+r*28
        b+=f'<rect x="200" y="{y-4}" width="230" height="44" rx="6" fill="none" stroke="#7c3aed" stroke-dasharray="5 4" stroke-width="1.5"/>'+R(210,y,90,36,'4K × 8',f='#ddd6fe')+R(330,y,90,36,'4K × 8',f='#ddd6fe')
        b+=P([(120,ob),(160,ob),(160,y+18),(200,y+18)],arrow=True)+T(445,y+22,f'Row {r}',11,'start')
    return S(540,262,b,"16K by 16 memory from 4K by 8 chips")
@fig('m4/m4-cache-direct','dm_lookup',"<b>Notice:</b> the index picks one line (highlighted); its stored tag is compared with the address tag; a match and a set valid bit give a hit, and the offset picks the word.")
def _():
    b=R(10,30,120,32,'Tag',f='#ede9fe')+R(130,30,100,32,'Index',f='#ddd6fe')+R(230,30,80,32,'Offset',f='#c4b5fd')
    for i in range(4):
        y=80+i*30;f='#fde68a' if i==3 else '#f1f5f9'
        b+=R(150,y,30,30,'V',f=f,fs=11,rx=0)+R(180,y,70,30,f'tag {i}',f=f,fs=11,rx=0)+R(250,y,90,30,f'block {i}',f=f,fs=11,rx=0)
    b+=P([(180,62),(180,72),(120,72),(120,185),(150,185)],arrow=True)+T(95,68,'index',10)
    b+=P([(70,62),(70,282),(400,282),(400,242)],arrow=True)+T(75,277,'tag from address',10,'start')
    b+=P([(215,200),(215,222),(380,222)],arrow=True)+Ci(400,222,20,'=',fs=18)
    b+=P([(165,200),(165,264),(480,264),(480,242)],arrow=True)+T(170,259,'valid bit',10,'start')
    b+=R(450,202,60,40,'AND',f='#fef3c7')+A(420,222,450,222)+A(510,222,550,222)+T(555,226,'HIT',13,'start',b=True)
    b+=P([(340,185),(360,185),(360,125),(380,125)],arrow=True)+R(380,100,90,50,'MUX\n(offset)',f='#fef3c7',fs=11)+A(470,125,520,125)+T(525,129,'word',12,'start',b=True)+P([(270,30),(270,12),(425,12),(425,100)],arrow=True)
    return S(600,292,b,"Direct-mapped cache lookup")
@fig('m4/m4-cache-assoc','sa2',"<b>Notice:</b> both ways are searched in parallel, so a block can sit in either. Two comparators and an OR give the hit signal; a MUX (not drawn) passes data from the way that hit.")
def _():
    b=R(60,10,100,30,'Tag',f='#ede9fe')+R(160,10,80,30,'Index',f='#ddd6fe')+R(240,10,70,30,'Offset',f='#c4b5fd')
    b+=P([(200,40),(200,58),(135,58)])+P([(200,58),(315,58)])+A(135,58,135,80)+A(315,58,315,80)
    b+=R(60,80,150,70,'Way 0\nV | tag | data per set',f='#f1f5f9',fs=11)+R(240,80,150,70,'Way 1\nV | tag | data per set',f='#f1f5f9',fs=11)
    b+=Ci(135,195,16,'=')+Ci(315,195,16,'=')+A(135,150,135,179)+A(315,150,315,179)
    b+=P([(75,40),(40,40),(40,195),(119,195)],arrow=True)+P([(40,222),(40,222)])+P([(40,195),(40,228),(375,228),(375,195),(331,195)],arrow=True)
    b+=P([(135,211),(135,255),(190,255)],arrow=True)+P([(315,211),(315,255),(270,255)],arrow=True)+R(190,240,80,30,'OR',f='#fef3c7')+A(230,270,230,292)+T(240,300,'HIT',13,'start',b=True)
    b+=T(410,115,'data from the\nway that hit',11,'start',fill='#555')
    return S(520,310,b,"Two-way set-associative cache")
@fig('m4/m4-cache-write','wpol',"<b>Notice:</b> write-through sends every write to memory; write-back keeps the update in the cache (dirty bit D = 1) and writes memory only when the block is evicted.")
def _():
    b=T(5,16,'Write-through',13,'start',b=True)+R(10,26,70,36,'CPU',f='#ede9fe')+A(80,44,130,44)+R(130,26,90,36,'Cache',f='#ddd6fe')+A(220,44,290,44)+R(290,26,90,36,'Memory',f='#dbeafe')+T(255,38,'every write',10)
    b+=T(5,106,'Write-back',13,'start',b=True)+R(10,116,70,36,'CPU',f='#ede9fe')+A(80,134,130,134)+R(130,116,110,36,'Cache\ndirty bit D',f='#ddd6fe',fs=11)+A(240,134,310,134,d=True)+R(310,116,90,36,'Memory',f='#dbeafe')+T(275,128,'on eviction',10)+T(275,150,'if D = 1',10)
    return S(420,170,b,"Write-through and write-back")
@fig('m4/m4-io-intr','intr_tl',"<b>Notice:</b> the CPU finishes its current instruction, saves state, runs the ISR, restores state and resumes exactly where it left off.")
def _():
    b=T(5,34,'Device',12,'start',b=True)+A(165,20,165,66,c='#c0392b')+T(172,34,'IRQ',11,'start',fill='#c0392b')+T(5,92,'CPU',12,'start',b=True)
    segs=[(60,150,'Program','#bbf7d0'),(210,30,'finish\ninstr.','#e5e7eb'),(240,45,'save\nPC, flags','#fed7aa'),(285,110,'ISR (service\nthe device)','#bfdbfe'),(395,45,'restore,\nreturn','#fed7aa'),(440,130,'Program resumes','#bbf7d0')]
    for x,w,l,f in segs: b+=R(x,70,w,44,l,f=f,fs=10,rx=0,sw=1.5)
    b+=A(60,140,570,140)+T(315,158,'time',11)
    return S(600,168,b,"Interrupt timeline")
@fig('m4/m4-io-dma','io_cmp',"<b>Notice:</b> polling keeps the CPU busy the whole time; interrupts free it between events but cost overhead on every word; DMA costs only a set-up and one completion interrupt.")
def _():
    b=T(5,36,'Polling',12,'start',b=True)+R(90,20,440,26,'CPU spins on the status register (busy-waiting)',f='#fecaca',fs=11,rx=0)
    b+=T(5,86,'Interrupt\nper word',12,'start',b=True)
    for i in range(8): b+=R(90+i*55,70,40,26,'work',f='#bbf7d0',fs=10,rx=0,sw=1)+R(130+i*55,70,15,26,'',f='#fdba74',rx=0,sw=1)
    b+=T(5,146,'DMA',12,'start',b=True)+R(90,130,24,26,'',f='#fdba74',rx=0,sw=1)+R(114,130,392,26,'CPU free for other work while DMA moves the block',f='#bbf7d0',fs=11,rx=0,sw=1)+R(506,130,24,26,'',f='#fdba74',rx=0,sw=1)
    b+=R(90,180,16,14,'',f='#fdba74',rx=0,sw=1)+T(112,191,'= set-up / interrupt overhead',11,'start')+R(300,180,16,14,'',f='#bbf7d0',rx=0,sw=1)+T(322,191,'= useful CPU work',11,'start')
    return S(550,205,b,"Polling versus interrupts versus DMA")
@fig('m4/m4-shared-coherence','mesi',"<b>Notice:</b> simplified MESI (Modified, Exclusive, Shared, Invalid). From any state, a remote write moves a block to Invalid. The write itself needs ownership: from S the writer broadcasts an invalidate.")
def _():
    st={'M':(90,70,'#fecaca'),'E':(400,70,'#bbf7d0'),'S':(400,230,'#bfdbfe'),'I':(90,230,'#e5e7eb')}
    b=''
    for k,(x,y,f) in st.items(): b+=Ci(x,y,28,k,f=f,fs=16)
    b+=A(90,200,90,100)+T(80,155,'write\nmiss',10,'end')
    b+=A(118,70,372,70)+T(245,62,'write hit (no bus traffic)',10)
    b+=A(400,100,400,200)+T(410,155,'remote read',10,'start')
    b+=A(118,230,372,230)+T(245,248,'read, others have it',10)
    b+=A(112,250,112,250)+A(118,215,375,90)+T(190,150,'read, no\nother copy',10,'start')
    b+=A(372,215,118,85,d=True)+T(310,135,'write (invalidate\nothers)',10,'start',fill='#c0392b')
    return S(520,285,b,"Simplified MESI state diagram")
@fig('m4/m4-vm-paging','pg_tr',"<b>Notice:</b> only the page number is translated; the offset 0xA7C passes through unchanged, so 0x00003A7C becomes 0x00007A7C.")
def _():
    b=T(5,26,'Virtual\naddress',11,'start')+R(70,10,110,34,'VPN = 3',f='#ede9fe')+R(180,10,130,34,'offset = 0xA7C',f='#ddd6fe')
    for i in range(6): b+=R(70,80+i*24,150,24,(f'page {i} → frame 7' if i==3 else f'page {i} → …'),f='#fde68a' if i==3 else '#f1f5f9',fs=11,rx=0,sw=1.5)
    b+=T(5,100,'Page\ntable',11,'start')+P([(125,44),(125,62),(60,62),(60,164),(70,164)],arrow=True)
    b+=T(250,230,'',1)+A(220,164,330,196)+R(330,180,100,34,'frame = 7',f='#bbf7d0')+R(430,180,130,34,'offset = 0xA7C',f='#86efac')+P([(245,44),(245,66),(495,66),(495,180)],arrow=True)+T(330,174,'Physical address',11,'start')+T(445,232,'PA = 0x00007A7C',12,b=True)
    return S(580,245,b,"Virtual to physical address translation")
@fig('m4/m4-vm-tlb','tlb_fc',"<b>Notice:</b> a TLB hit skips the page-table walk; a TLB miss walks the table; only a missing page needs the disk.")
def _():
    b=R(10,10,130,30,'Virtual address',f='#ede9fe')+A(75,40,75,64)+D(75,95,130,62,'TLB hit?',f='#fef3c7')+A(140,95,230,95)+T(185,88,'yes',11)+R(230,80,130,30,'Physical address',f='#bbf7d0')
    b+=A(75,126,75,160)+T(85,148,'no',11,'start')+R(10,160,130,36,'Page-table walk\n(memory access)',f='#ddd6fe',fs=11)+A(75,196,75,222)+D(75,255,140,62,'Page in\nmemory?',f='#fef3c7',fs=11)
    b+=A(145,255,230,255)+T(187,248,'yes',11)+R(230,238,140,34,'Update TLB,\nget frame',f='#ddd6fe',fs=11)+P([(300,238),(300,112)],arrow=True)
    b+=A(75,286,75,310)+T(85,302,'no',11,'start')+R(10,310,200,36,'Page fault: OS loads the\npage from disk',f='#fecaca',fs=11)
    return S(400,360,b,"Translation lookaside buffer flow")
@fig('m4/m4-io-fund','iointf',"<b>Notice:</b> with memory-mapped I/O the controller's registers are just addresses in the same space as RAM, so ordinary loads and stores reach the device.")
def _():
    b=P([(30,100),(470,100)],w=5)+T(240,118,'system bus',11)+R(20,30,80,44,'CPU',f='#ede9fe')+P([(60,74),(60,100)],w=3)+R(130,30,80,44,'Memory',f='#dbeafe')+P([(170,74),(170,100)],w=3)
    b+=R(250,20,150,70,'',f='#fef3c7')+T(325,36,'I/O controller',11,b=True)+R(256,44,44,36,'Status',f='#fff',fs=10)+R(302,44,44,36,'Control',f='#fff',fs=10)+R(348,44,46,36,'Data',f='#fff',fs=10)+P([(325,90),(325,100)],w=3)+A(400,55,440,55)+R(440,35,80,40,'Device',f='#e5e7eb')
    b+=T(10,148,'Address space:',11,'start',b=True)+R(10,156,340,30,'RAM  (0x0000 …)',f='#dbeafe',rx=0)+R(350,156,170,30,'I/O registers (0xFFFF0000 …)',f='#fef3c7',fs=11,rx=0)
    return S(540,200,b,"I/O controller and address map")
