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
