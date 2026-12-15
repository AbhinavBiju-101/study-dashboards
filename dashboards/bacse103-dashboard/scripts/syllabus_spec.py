M1 = dict(n=1,key="m1",title="Digital Systems and Combinational Circuits",short="Digital & Combinational",hours=7,color="#3b4a9c",accent_dk="#27327a",scope="Full module",
 syllabus="Number system, Data representation: Fixed and Floating point, Logic Gates, Simplification of Boolean function using K-Map, Design of combinational circuit: Adder, Carry look-ahead adder, Encoder and Decoder, Multiplexer and Demultiplexer.",
 topics=[
 ("hist","History and foundations of digital logic","From Aristotle to the transistor: where Boolean logic and digital design came from.",[
  ("ancient","Early roots: Aristotle and Leibniz","Syllogisms, and the first binary arithmetic."),
  ("boole","George Boole and the algebra of logic","Boole, De Morgan and Jevons turn reasoning into algebra."),
  ("shannon","Claude Shannon: logic meets switching circuits","Series = AND, parallel = OR; the 1937 thesis."),
  ("hw","From relays to chips: a timeline","Relay, vacuum tube, transistor, IC, microprocessor."),
  ("whybinary","Analog vs digital and why binary","Noise margins and two voltage levels.")]),
 ("numrep","Number systems and data representation","How computers write numbers: bases, arithmetic, signed integers, floating point.",[
  ("base","Number systems and conversions","Binary, octal, hex, decimal; converting between them."),
  ("binarith","Binary arithmetic and fractions","Adding, subtracting by complement, overflow, binary fractions."),
  ("fixed","Fixed-point representation","Sign-magnitude, 1's and 2's complement, range and overflow."),
  ("float","Floating-point representation","IEEE 754 single precision: sign, exponent, mantissa.")]),
 ("codes","Binary codes","Other ways to encode values: BCD, Gray and error-detecting parity.",[
  ("bcd","BCD and excess-3","Decimal digits in 4 bits; the add-6 correction."),
  ("gray","Gray code","One bit changes per step; why K-maps use it."),
  ("parity","Parity and error detection","Even/odd parity bits and what they can and cannot catch.")]),
 ("logic","Logic gates and Boolean simplification","Gates, Boolean algebra, canonical forms and K-maps.",[
  ("gates","Logic gates","AND, OR, NOT, NAND, NOR, XOR, XNOR; universal gates."),
  ("boolalg","Boolean algebra: laws and theorems","The laws table, duality, De Morgan, consensus and algebraic simplification."),
  ("canon","Canonical forms: minterms and maxterms","SOP, POS, the sigma and pi notations."),
  ("univ","NAND-only and NOR-only implementation","Converting AND-OR into NAND-NAND."),
  ("kmap","Simplification using K-Map","Grouping 1s in a Gray-coded grid to get minimal SOP.")]),
 ("comb","Combinational circuit design","Adders, subtractors, decoders and multiplexers.",[
  ("adder","Half adder, full adder and ripple adder","Adding bits with carry; chaining full adders."),
  ("subtr","Subtractors and the adder-subtractor","Borrow logic, and one adder doing both jobs."),
  ("cla","Carry look-ahead adder","Generate/propagate signals to remove the ripple delay."),
  ("encdec","Encoder and Decoder","One-hot decoding and priority encoding."),
  ("mux","Multiplexer and Demultiplexer","Data selectors, and using a MUX to implement a function.")])])

M1["blurb"]="From the history of Boolean logic to number systems, codes, gates, minimisation, adders, decoders and multiplexers. Original examples, verified by code; cross-check with Mano, Digital Logic and Computer Design."
M2 = dict(n=2,key="m2",title="Sequential Circuits",short="Sequential",hours=9,color="#0f766e",accent_dk="#0b4f4a",scope="Full module",
 blurb="Circuits with memory: latches, flip-flops, state machines, registers, counters and timing. Original examples, verified by code.",
 syllabus="Flip Flops, Sequential circuit design and Analysis: Finite State Machines-Mealy and Moore, Registers, and Counters: Synchronous and Asynchronous, Timing Sequences",
 topics=[
 ("seq","Memory in digital circuits: latches","Why feedback gives memory, and the basic SR and D latches.",[
  ("comb","Combinational vs sequential circuits","Outputs that depend on past inputs; state and clocks."),
  ("srlatch","SR latch","Cross-coupled NOR gates; set, reset, hold and the forbidden input."),
  ("dlatch","Gated D latch","Level-sensitive storage and the transparency problem.")]),
 ("ff","Flip-flops","Edge-triggered storage elements and their characteristic and excitation tables.",[
  ("dff","D flip-flop","Master-slave construction and edge triggering."),
  ("jk","JK flip-flop","The universal flip-flop and the race-around problem."),
  ("tff","T flip-flop","Toggle behaviour; the basis of counters."),
  ("conv","Excitation tables and flip-flop conversion","What inputs produce a wanted transition; converting one type to another.")]),
 ("fsm","Finite state machines","Analysing and designing clocked sequential circuits.",[
  ("analysis","Analysis of sequential circuits","From circuit to state table and state diagram."),
  ("mm","Mealy and Moore machines","Where the output comes from, and how the two differ."),
  ("design","Sequential circuit design procedure","A full sequence-detector design from diagram to gates.")]),
 ("reg","Registers","Groups of flip-flops that store and move words.",[
  ("shift","Shift registers (SISO, SIPO, PISO, PIPO) and the universal register","Serial and parallel loading and reading."),
  ("ring","Ring and Johnson counters","Circulating shift registers as counters.")]),
 ("cnt","Counters","Asynchronous and synchronous counters, mod-N and up/down.",[
  ("async","Asynchronous (ripple) counters","Each stage clocks the next; frequency division and delay."),
  ("sync","Synchronous counters","One common clock; T and D flip-flop designs."),
  ("modn","Mod-N counters","Truncating the count with reset or load."),
  ("updown","Up/down counters","Adding a direction control.")]),
 ("timing","Timing sequences","Clock, delays and the limits on speed.",[
  ("setup","Timing diagrams, setup and hold","Reading waveforms; the data-stable window around the edge."),
  ("fmax","Propagation delay and maximum clock frequency","How much logic fits between flip-flops.")])])

M3 = dict(n=3,key="m3",title="Computer Architectures and Arithmetic Algorithms",short="Architecture & Arithmetic",hours=10,color="#9a3412",accent_dk="#6b230b",scope="Full module",
 blurb="How a computer is organised, how it multiplies and divides, how instructions are encoded and executed, and how a datapath is built. Instruction formats follow the ARM (LEGv8) style of the Patterson and Hennessy ARM edition; every algorithm table is generated by code.",
 syllabus="Introduction to Von Neumann machine and Harvard architecture, Fixed point arithmetic operations: Multiplication (Booths, Modified Booths), Division (restoring and non-restoring). Instruction set architecture, Instruction formats, Instruction types, addressing modes, Instruction cycle, Single cycle Datapath design, Multicycle Datapath design.",
 topics=[
 ("arch","Computer architecture models","The stored-program idea, the two classic organisations and how performance is measured.",[
  ("vn","Von Neumann architecture","One memory for instructions and data; the bottleneck."),
  ("harvard","Harvard and modified Harvard architecture","Separate instruction and data memories."),
  ("cpu","CPU organisation: registers, ALU and buses","PC, IR, MAR, MDR, accumulator and how they connect."),
  ("perf","Performance: CPU time, CPI and Amdahl's law","Extra: measuring and comparing designs.")]),
 ("mult","Fixed-point multiplication","From pencil-and-paper to Booth's algorithm.",[
  ("shiftadd","Shift-and-add multiplication","The unsigned baseline algorithm and hardware."),
  ("booth","Booth's algorithm","Signed multiplication by recoding runs of 1s."),
  ("mbooth","Modified Booth (radix-4) algorithm","Halving the number of partial products.")]),
 ("div","Fixed-point division","Restoring and non-restoring algorithms.",[
  ("restoring","Restoring division","Subtract, test, and undo if it went negative."),
  ("nonrestoring","Non-restoring division","Never restore; add or subtract by sign.")]),
 ("isa","Instruction set architecture","What the programmer sees: formats, types, modes and the instruction cycle.",[
  ("concept","ISA, RISC and CISC","The hardware-software contract and two design philosophies."),
  ("formats","Instruction formats","R, I, D, B and CB formats with an encoding example."),
  ("types","Instruction types","Data transfer, arithmetic/logic, control transfer."),
  ("modes","Addressing modes","Immediate, direct, indirect, register, indexed, relative."),
  ("cycle","Instruction cycle","Fetch, decode, execute, and interrupts.")]),
 ("dp","Datapath design","Building a processor that executes the instruction set.",[
  ("alu","ALU and ALU control","The functions the datapath needs and how control selects them."),
  ("single","Single-cycle datapath","One instruction per clock; control signals and clock period."),
  ("multi","Multicycle datapath","Break each instruction into steps; reuse hardware; CPI.")])])

M4 = dict(n=4,key="m4",title="Memory and IO Peripherals",short="Memory & I/O",hours=8,color="#6d28d9",accent_dk="#4c1d95",scope="Full module",
 blurb="How memory is built, organised into a hierarchy and cached, how devices talk to the processor, and how several processors share memory. Extra topics: interleaving and virtual memory. Cache and replacement traces are generated by code.",
 syllabus="Memory Organization, Memory Hierarchy, Memory Design, Cache Memory-Mapping Policies, Replacement Algorithms, I/O Fundamentals- programmed I/O and Interrupt driven I/O, Direct Memory Access, Shared Memory Architectures.",
 topics=[
 ("mem","Memory organization","Types of memory, how words are addressed, and how to make memory faster by interleaving.",[
  ("types","RAM, ROM, SRAM and DRAM","Volatile and non-volatile memory; why DRAM needs refresh."),
  ("addr","Memory addressing and capacity","Address lines, word size and byte addressing."),
  ("interleave","Memory interleaving","Extra: spreading consecutive addresses over banks.")]),
 ("hier","Memory hierarchy","Why computers use several levels of memory.",[
  ("locality","Principle of locality","Temporal and spatial locality."),
  ("levels","Levels of the hierarchy","Registers, cache, main memory, secondary storage.")]),
 ("design","Memory design","Building large memories from small chips.",[
  ("expand","Memory chip expansion","Increasing word length and number of words."),
  ("map","Address decoding and memory map","Chip select logic and address ranges.")]),
 ("cache","Cache memory","Keeping recently used data close to the CPU.",[
  ("basics","Cache basics: hits, misses and AMAT","Block, hit rate, miss penalty, average access time."),
  ("direct","Direct mapping","Each block has exactly one place; tag, index, offset."),
  ("assoc","Fully associative and set-associative mapping","Trading flexibility against hardware cost."),
  ("replace","Replacement algorithms: FIFO, LRU, Optimal","Choosing which block to evict."),
  ("write","Write policies","Write-through, write-back and write-allocate.")]),
 ("io","I/O fundamentals","How the processor communicates with devices.",[
  ("fund","I/O interfaces and addressing","Controllers, ports, memory-mapped and isolated I/O."),
  ("polled","Programmed I/O","Polling a status register."),
  ("intr","Interrupt-driven I/O","Interrupt service routines, vectors and priority."),
  ("dma","Direct memory access","A controller that moves blocks without the CPU.")]),
 ("shared","Shared memory architectures","Several processors using one address space.",[
  ("uma","UMA, NUMA and bus-based systems","Uniform and non-uniform memory access."),
  ("coherence","Cache coherence","The stale-copy problem and snooping.")]),
 ("vm","Virtual memory","Extra: giving each program its own address space.",[
  ("paging","Paging and address translation","Pages, frames and page tables."),
  ("tlb","Translation lookaside buffer","A cache for translations.")])])

M5 = dict(n=5,key="m5",title="Advanced Architecture",short="Advanced Architecture",hours=9,color="#0e7490",accent_dk="#155e75",scope="Full module",
 blurb="Microcontrollers and the ARM architecture, its instruction set, stacks and subroutines, then parallel processing at instruction level (pipelines, superscalar) and thread level (multicore, OpenMP). Linked to Labs 6-12. Pipeline charts and numbers are computed by code.",
 syllabus="Introduction to Microcontroller, ARM Architecture Versions- Instruction Set - Stacks and Subroutines. Parallel processing Techniques: Instruction Level parallelism, and Thread Level Parallelism.",
 topics=[
 ("mcu","Introduction to microcontrollers","A computer on a chip, and the peripherals used in Labs 6 to 8.",[
  ("vsmpu","Microcontroller vs microprocessor","What is on the chip and why it suits embedded systems."),
  ("gpio","GPIO, LEDs and buttons","Digital pins, pull-ups, current-limiting resistors, debouncing."),
  ("timer","Timers, PWM and the ADC","Counting time, simulating analog output, measuring voltage."),
  ("serial","Serial communication and Bluetooth modules","UART framing and baud rate, as used with an HC-05 module.")]),
 ("arm","ARM architecture","Versions, profiles, registers and instruction sets.",[
  ("versions","ARM architecture versions and profiles","From ARMv4 to ARMv9; A, R and M profiles."),
  ("regs","Registers, modes and status flags","R0 to R15 and the N, Z, C, V flags."),
  ("sets","Instruction sets: A32, T32 and A64","How they relate to the LEGv8 used in Module 3.")]),
 ("isa","ARM instruction set","Writing and tracing ARM code.",[
  ("dataproc","Data-processing instructions and the barrel shifter","ADD, SUB, MOV, AND, with a shifted operand."),
  ("flags","Condition codes and flags","CMP, conditional execution and branches."),
  ("ldst","Load/store and addressing modes","Offset, pre-indexed and post-indexed."),
  ("loops","Branches and loops","An array-sum program traced step by step.")]),
 ("stack","Stacks and subroutines","How functions call each other.",[
  ("stack","The stack: PUSH and POP","Full-descending stacks and the stack pointer."),
  ("sub","Subroutines and the calling convention","BL, BX LR, argument and saved registers."),
  ("rec","Nested and recursive calls","Saving LR; stack use of a recursive factorial.")]),
 ("par","Parallel processing fundamentals","Why parallelism, and how to classify and measure it.",[
  ("flynn","Flynn's taxonomy","SISD, SIMD, MISD, MIMD."),
  ("speedup","Speedup, efficiency, Amdahl and Gustafson","Limits of parallel speedup.")]),
 ("ilp","Instruction-level parallelism","Overlapping instructions inside one processor.",[
  ("pipe","Pipelining","Five stages and the speedup formula."),
  ("hazards","Pipeline hazards","Structural, data and control hazards; forwarding and stalls."),
  ("branch","Branch prediction and control hazards","The cost of branches and predictors."),
  ("super","Superscalar, out-of-order and VLIW","Issuing several instructions per cycle.")]),
 ("tlp","Thread-level parallelism","Using many threads and cores (Labs 9 to 12).",[
  ("threads","Threads, multicore and multithreading","Process vs thread; coarse, fine and simultaneous multithreading."),
  ("sync","Race conditions and synchronization","Lost updates, locks and critical sections."),
  ("openmp","OpenMP constructs and measuring speedup","parallel, for, critical, barrier, single, master.")])])
M6 = dict(n=6,key="m6",title="Contemporary Issues",short="Contemporary Issues",hours=2,color="#be123c",accent_dk="#881337",scope="Full module",
 blurb="The syllabus lists no specific topics for this 2-hour module, so these notes cover widely discussed current themes in computer architecture. Treat them as background reading and follow your instructor's list if it differs; fast-moving details may be out of date.",
 syllabus="(No topics are listed in the syllabus document for this module.)",
 topics=[
 ("power","The power wall and the multicore turn","Why clock speeds stopped rising.",[
  ("dynamic","Dynamic power and why frequency stalled","P = C V^2 f and its consequences.")]),
 ("hetero","Heterogeneous and domain-specific computing","Different processors for different jobs.",[
  ("accel","GPUs and accelerators","Throughput-oriented hardware and AI accelerators."),
  ("biglittle","Big.LITTLE and system-on-chip design","Mixing fast and efficient cores.")]),
 ("open","Open instruction sets","An ISA that anyone can implement.",[
  ("riscv","RISC-V and customisation","Open, modular ISA and why it matters.")]),
 ("sec","Hardware security","When performance tricks leak secrets.",[
  ("spec","Speculative execution attacks","Spectre, Meltdown and Rowhammer.")]),
 ("emerging","Emerging directions","Quantum, in-memory and sustainable computing.",[
  ("quantum","Quantum and neuromorphic computing","What they promise and their limits."),
  ("green","Energy efficiency and sustainability","Performance per watt as the design goal.")])])
MODULES=[M1,M2,M3,M4,M5,M6]

def _add(M,topic,sub):
    for t in M["topics"]:
        if t[0]==topic: t[3].append(sub)
_add(M1,"codes",("ascii","ASCII and Unicode","Character codes: ASCII layout and UTF-8 basics."))
_add(M1,"logic",("kmapx","K-maps: don't-cares and product-of-sums","Using X cells and writing POS from the zeros."))
_add(M1,"logic",("hazard","Hazards in combinational circuits","Glitches from unequal delays; the consensus fix."))
_add(M1,"comb",("compare","Magnitude comparator","Comparing two binary numbers."))
_add(M2,"fsm",("reduce","State reduction and state assignment","Merging equivalent states; binary vs one-hot."))
_add(M2,"reg",("loadreg","Registers with load and enable","Hold, load and shift control."))
_add(M2,"cnt",("decade","Decade (BCD) counters and cascading","Counting 0 to 9, then 00 to 99."))
_add(M2,"timing",("meta","Metastability and synchronizers","Crossing between clock domains safely."))
_add(M3,"mult",("addsub","Addition, subtraction and overflow detection","The hardware overflow rule."))
_add(M3,"isa",("c2asm","Translating C to assembly","if/else and loops in LEGv8 style."))
_add(M3,"dp",("pcupdate","PC update and branch logic","The branch path omitted earlier."))
_add(M4,"cache",("perf","Multi-level caches and the three Cs","AMAT with L1 and L2; kinds of misses."))
_add(M4,"io",("daisy","Interrupt priority and the daisy chain","Who is served first."))
_add(M5,"stack",("nvic","Interrupts on Cortex-M: stacking and the NVIC","What the hardware saves automatically."))
_add(M6,"hetero",("chiplet","Chiplets and advanced packaging","Building big systems from small dies."))
_add(M6,"emerging",("edge","Edge computing, IoT and TinyML","Computing near the sensor."))
