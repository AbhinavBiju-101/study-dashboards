from svgkit import *


def proc_vs_oop():
    s = Svg("proc_vs_oop", 620, 320, "Procedural style: data and functions are separate and any function can change the data. Object style: data is hidden inside the object and only its public functions can reach it")
    s.text(150, 20, "Procedural (C)", 14, "middle", RED, "bold")
    s.text(465, 20, "Object-oriented (C++)", 14, "middle", GREEN, "bold")
    s.box(80, 130, 140, 50, "balance\n(global data)", F_RED, RED, 12.5, True)
    for i, f in enumerate(["deposit()", "withdraw()", "print()", "buggy_fn()"]):
        x = 14 + i * 74
        s.box(x, 40, 70, 30, f, F_GREY, GREY, 10.5, True, color=RED if i == 3 else INK)
        s.line(x + 35, 70, 150 if i != 3 else 150, 128, RED if i == 3 else GREY, 1.6, arrow=True)
    s.text(150, 214, "every function can reach the data,\nso any bug can corrupt it", 12, "middle", RED, italic=True)
    s.rect(340, 60, 250, 190, F_GREEN, GREEN, 10, 2.5)
    s.text(465, 82, "object Account", 12.5, "middle", GREEN, "bold", True)
    s.rect(380, 150, 170, 60, F_RED, RED, 8, 2, "5 3"); s.text(465, 175, "private:", 11.5, "middle", RED, "bold", True)
    s.text(465, 195, "balance", 13, "middle", INK, "bold", True)
    s.box(380, 100, 80, 30, "deposit()", PAPER, GREEN, 11, True); s.box(470, 100, 80, 30, "getBalance()", PAPER, GREEN, 10.5, True)
    s.text(465, 114, "", 1)
    s.line(420, 130, 420, 150, GREEN, 1.8, arrow=True); s.line(510, 130, 510, 150, GREEN, 1.8, arrow=True)
    s.text(465, 272, "outside code can only call the\npublic functions, which enforce the rules", 12, "middle", GREEN, italic=True)
    s.text(465, 304, "x.balance = -999;  -> compile error", 11.5, "middle", GREY, mono=True)
    s.line(310, 14, 310, 310, "#cfc8b8", 1, dash="5 4")
    return s.render()


def oop_pillars():
    s = Svg("oop_pillars", 620, 330, "Four core ideas of object-oriented programming: encapsulation, abstraction, inheritance and polymorphism, with which module covers them")
    cards = [("Encapsulation", ACC, F_ACC, "Bundle data and the functions that use\nit in one class; hide the internals\nbehind private.", "this module"),
             ("Abstraction", BLUE, F_BLUE, "Show WHAT an object does through a\nsmall public interface; hide HOW\nit does it.", "this module"),
             ("Inheritance", GREEN, F_GREEN, "Build a new class from an existing\none and reuse (and extend) its\ndata and functions.", "Module 4"),
             ("Polymorphism", PUR, F_PUR, "One interface, many forms: the same\ncall behaves differently for different\ntypes of object.", "Module 4")]
    for i, (t, c, f, d, m) in enumerate(cards):
        x = 10 + (i % 2) * 305; y = 14 + (i // 2) * 160
        s.rect(x, y, 295, 148, f, c, 10, 2)
        s.text(x + 14, y + 28, t, 16, "start", c, "bold")
        s.text(x + 14, y + 56, d, 12.5, "start", INK)
        s.rect(x + 14, y + 112, 96, 24, c, c, 12); s.text(x + 62, y + 128, m, 11.5, "middle", PAPER, "bold")
    return s.render()


def ref_vs_ptr():
    s = Svg("ref_vs_ptr", 620, 330, "A reference r is a second name for the same variable x; a pointer p is a separate variable that holds the address of x")
    s.text(14, 20, "int x = 5;", 13, "start", INK, "bold", True)
    s.text(150, 46, "int &r = x;", 13, "middle", GREEN, "bold", True)
    s.rect(80, 62, 140, 56, F_GREEN, GREEN, 0, 2); s.text(150, 98, "5", 22, "middle", INK, "bold", True)
    s.text(110, 140, "x", 13, "middle", GREEN, "bold", True); s.text(190, 140, "r", 13, "middle", GREEN, "bold", True)
    s.text(150, 160, "two names, ONE variable", 11.5, "middle", GREY, italic=True)
    s.text(470, 46, "int *p = &x;", 13, "middle", BLUE, "bold", True)
    s.rect(380, 62, 100, 56, F_AMB, AMB, 0, 2); s.text(430, 98, "5", 22, "middle", INK, "bold", True); s.text(430, 140, "x", 13, "middle", AMB, "bold", True)
    s.rect(520, 62, 90, 56, F_BLUE, BLUE, 0, 2); s.text(565, 96, "&x", 16, "middle", INK, "bold", True); s.text(565, 140, "p", 13, "middle", BLUE, "bold", True)
    s.path("M520,90 L482,90", BLUE, 2.4, arrow=True)
    s.text(470, 160, "a separate variable pointing at x", 11.5, "middle", GREY, italic=True)
    rows = [("", "reference", "pointer"), ("must be initialised", "yes, at declaration", "no (may be wild or NULL)"),
            ("can be NULL / empty", "no", "yes"), ("can be re-pointed later", "no: bound for life", "yes"),
            ("use the target", "just r (auto-dereferenced)", "*p"), ("own storage", "none (an alias)", "yes (holds an address)")]
    for i, r in enumerate(rows):
        y = 184 + i * 24
        b = i == 0
        for j, (t, x) in enumerate(zip(r, (14, 200, 400))):
            s.text(x, y + 16, t, 11.5, "start", INK if (b or j == 0) else (GREEN if j == 1 else BLUE), "bold" if b else "normal")
        s.line(14, y + 22, 606, y + 22, "#e2dac8", 1)
    return s.render()


def class_object():
    s = Svg("class_object", 620, 340, "A class is a blueprint; objects s1 and s2 are instances that each hold their own data while sharing one copy of the member functions")
    s.rect(200, 14, 220, 112, F_PUR, PUR, 8, 2); s.text(310, 34, "class Student  (blueprint)", 12.5, "middle", PUR, "bold", True)
    s.text(214, 58, "data members:", 11, "start", GREY, "bold"); s.text(214, 74, "string name;  int marks;", 11.5, "start", INK, mono=True)
    s.text(214, 96, "member functions:", 11, "start", GREY, "bold"); s.text(214, 112, "void set(...);  void show();", 11.5, "start", INK, mono=True)
    for k, (nm, n, m, x) in enumerate([("s1", "Asha", 88, 40), ("s2", "Ravi", 72, 350)]):
        s.line(310, 126, x + 115, 168, PUR, 1.8, dash="5 3", arrow=True)
        s.rect(x, 170, 230, 84, F_BLUE, BLUE, 8, 2)
        s.text(x + 12, 190, f"object {nm}", 12.5, "start", BLUE, "bold", True)
        s.box(x + 12, 200, 100, 42, f"name\n\"{n}\"", PAPER, BLUE, 11.5, True); s.box(x + 118, 200, 100, 42, f"marks\n{m}", PAPER, BLUE, 11.5, True)
    s.rect(140, 280, 340, 44, F_GREY, GREY, 8, 1.5)
    s.text(310, 300, "ONE copy of set() and show() in memory", 12.5, "middle", INK, "bold")
    s.text(310, 316, "every object calls the same code, using its own data", 11.5, "middle", GREY, italic=True)
    s.line(155, 256, 220, 280, GREY, 1.4, arrow=True); s.line(465, 256, 400, 280, GREY, 1.4, arrow=True)
    s.text(8, 150, "class = type", 11, "start", PUR, italic=True); s.text(8, 164, "object = value", 11, "start", BLUE, italic=True)
    return s.render()


def access_specifiers():
    s = Svg("access_specifiers", 620, 330, "Outside code can call the public functions of a class but the compiler blocks direct access to private data; protected is for derived classes")
    s.rect(250, 20, 350, 290, F_GREY, GREY, 10, 2); s.text(262, 42, "class Account", 13, "start", INK, "bold", True)
    s.rect(266, 56, 318, 70, F_GREEN, GREEN, 8, 2); s.text(278, 76, "public:", 12, "start", GREEN, "bold", True)
    s.text(278, 98, "void deposit(double a);", 12, "start", INK, mono=True); s.text(278, 116, "double getBalance() const;", 12, "start", INK, mono=True)
    s.rect(266, 136, 318, 56, F_AMB, AMB, 8, 2); s.text(278, 156, "protected:", 12, "start", AMB, "bold", True); s.text(278, 176, "(visible to derived classes: Module 4)", 11.5, "start", GREY, italic=True)
    s.rect(266, 202, 318, 92, F_RED, RED, 8, 2); s.text(278, 222, "private:  (the default for class)", 12, "start", RED, "bold", True)
    s.text(278, 246, "double balance;", 12, "start", INK, mono=True); s.text(278, 266, "bool valid(double a) const;", 12, "start", INK, mono=True)
    s.rect(14, 60, 190, 100, F_BLUE, BLUE, 8, 2); s.text(109, 82, "outside code", 12.5, "middle", BLUE, "bold", True); s.text(109, 102, "(main, other classes)", 11, "middle", GREY, italic=True)
    s.text(109, 128, "acc.deposit(50);", 11.5, "middle", INK, mono=True); s.text(109, 146, "acc.balance = 1e9;", 11.5, "middle", INK, mono=True)
    s.line(206, 100, 264, 90, GREEN, 2.6, arrow=True); s.text(230, 80, "OK", 12, "middle", GREEN, "bold")
    s.line(206, 140, 264, 236, RED, 2.6, arrow=True); s.text(206, 190, "error:\n'balance' is\nprivate", 11, "middle", RED, "bold")
    s.line(236, 192, 252, 204, RED, 3)
    s.text(14, 200, "Own member functions\ncan use everything:\nprivate data is hidden from\noutsiders, not from the class.", 11.5, "start", GREY, italic=True)
    return s.render()


def ctor_kinds():
    s = Svg("ctor_kinds", 620, 310, "Four declarations of Box and the constructor each one selects: default, one-argument, three-argument and copy constructor")
    s.text(14, 20, "declaration", 12, "start", GREY, "bold"); s.text(340, 20, "constructor that runs", 12, "start", GREY, "bold")
    rows = [("Box a;", "Box()", "default constructor (no arguments)", BLUE, F_BLUE),
            ("Box b(3);", "Box(int s)", "parameterised: one argument", GREEN, F_GREEN),
            ("Box c(2, 3, 4);", "Box(int, int, int)", "parameterised: three arguments", GREEN, F_GREEN),
            ("Box d = b;", "Box(const Box &o)", "copy constructor (new object from old)", PUR, F_PUR)]
    for i, (dcl, c, d, col, fl) in enumerate(rows):
        y = 36 + i * 62
        s.rect(14, y, 200, 42, F_GREY, GREY, 6); s.text(114, y + 27, dcl, 14, "middle", INK, "bold", True)
        s.line(216, y + 21, 336, y + 21, col, 2.4, arrow=True)
        s.rect(340, y, 266, 42, fl, col, 6, 2); s.text(353, y + 18, c, 13, "start", INK, "bold", True); s.text(353, y + 34, d, 10.5, "start", GREY)
    s.rect(14, 290, 592, 0.1, PAPER, PAPER)
    s.text(14, 296, "The compiler picks by the number and types of arguments (overload resolution).", 11.5, "start", GREY, italic=True)
    return s.render()


def copy_shallow_deep():
    s = Svg("copy_shallow_deep", 620, 350, "Shallow copy makes both objects point at the same heap array; deep copy gives the new object its own array with the same contents")
    s.text(155, 20, "Shallow copy (compiler default)", 13, "middle", RED, "bold")
    s.text(465, 20, "Deep copy (your copy constructor)", 13, "middle", GREEN, "bold")
    for x0, deep in ((0, False), (310, True)):
        s.box(x0 + 20, 50, 110, 44, "a.data", F_BLUE, BLUE, 12.5, True); s.box(x0 + 20, 120, 110, 44, "b.data", F_BLUE, BLUE, 12.5, True)
    s.rect(200, 190, 100, 44, F_AMB, AMB, 0, 2); s.text(250, 217, "10  20  30", 12, "middle", INK, "bold", True)
    s.path("M130,72 L200,200", RED, 2.2, arrow=True); s.path("M130,142 L200,224", RED, 2.2, arrow=True)
    s.text(155, 260, "ONE array, TWO owners", 12.5, "middle", RED, "bold")
    s.text(155, 282, "b.set(0, 99) also changes a;\nwhen both are destroyed the array\nis freed TWICE: crash", 11.5, "middle", GREY, italic=True)
    s.rect(500, 50, 104, 44, F_AMB, AMB, 0, 2); s.text(552, 77, "10  20  30", 12, "middle", INK, "bold", True)
    s.rect(500, 120, 104, 44, F_GREEN, GREEN, 0, 2); s.text(552, 147, "10  20  30", 12, "middle", INK, "bold", True)
    s.line(442, 72, 498, 72, GREEN, 2.2, arrow=True); s.line(442, 142, 498, 142, GREEN, 2.2, arrow=True)
    s.text(465, 190, "TWO arrays, one owner each", 12.5, "middle", GREEN, "bold")
    s.text(465, 212, "copy constructor: new int[n],\nthen copy every element", 11.5, "middle", GREY, italic=True)
    s.text(465, 250, "Buf(const Buf &o)\n : data(new int[o.n]), n(o.n)", 11, "middle", INK, mono=True)
    s.line(310, 14, 310, 340, "#cfc8b8", 1, dash="5 4")
    s.text(310, 338, "Rule of three: if you write a destructor, you almost always need a copy constructor (and copy assignment).", 10.5, "middle", GREY, italic=True)
    return s.render()


def ctor_dtor_order():
    s = Svg("ctor_dtor_order", 620, 320, "Objects are destroyed in the reverse of the order they were constructed: global G first built and last destroyed, locals A, B, C destroyed C, B, A")
    s.text(14, 22, "constructed in this order", 12.5, "start", BLUE, "bold")
    names = ["G", "A", "B", "C"]; tags = ["global", "local", "local", "local"]
    for i, (n, t) in enumerate(zip(names, tags)):
        x = 30 + i * 120
        s.rect(x, 34, 100, 54, F_BLUE, BLUE, 8, 2); s.text(x + 50, 58, f"{i + 1}. {n}", 15, "middle", INK, "bold", True); s.text(x + 50, 78, t, 11, "middle", GREY, italic=True)
        s.line(x + 50, 90, 30 + (3 - i) * 120 + 50, 168, GREY, 1.4, dash="4 4", arrow=True)
    s.text(14, 158, "destroyed in the reverse order", 12.5, "start", RED, "bold")
    for i, n in enumerate(["C", "B", "A", "G"]):
        x = 30 + i * 120
        s.rect(x, 172, 100, 54, F_RED, RED, 8, 2); s.text(x + 50, 205, f"{i + 1}. ~{n}", 15, "middle", INK, "bold", True)
    s.path("M150,248 L150,256 L510,256 L510,248", GREEN, 1.8); s.text(330, 274, "inside main(): A, B, C die when main ends (last built, first destroyed)", 11.5, "middle", GREEN, "bold")
    s.text(330, 296, "G (global) is built BEFORE main starts and destroyed AFTER main returns", 11.5, "middle", GREY, italic=True)
    return s.render()


def this_pointer():
    s = Svg("this_pointer", 620, 330, "Two objects share one copy of the member function; the hidden this pointer tells the function which object it was called on")
    s.rect(14, 70, 170, 80, F_BLUE, BLUE, 8, 2); s.text(99, 92, "c1  @ 1000", 12.5, "middle", BLUE, "bold", True); s.box(34, 104, 130, 34, "n = 11", PAPER, BLUE, 13, True)
    s.rect(14, 190, 170, 80, F_GREEN, GREEN, 8, 2); s.text(99, 212, "c2  @ 2000", 12.5, "middle", GREEN, "bold", True); s.box(34, 224, 130, 34, "n = 20", PAPER, GREEN, 13, True)
    s.rect(300, 120, 300, 100, F_GREY, GREY, 8, 2); s.text(450, 142, "void Counter::show() const", 12, "middle", INK, "bold", True)
    s.text(450, 166, "cout << this->n;", 12.5, "middle", INK, mono=True)
    s.text(450, 188, "(same as  cout << n;)", 11.5, "middle", GREY, italic=True)
    s.text(450, 208, "one copy of this code", 11, "middle", GREY, italic=True)
    s.line(186, 110, 298, 150, BLUE, 2.4, arrow=True); s.text(236, 84, "c1.show()", 12, "middle", BLUE, "bold", True); s.text(236, 100, "this = 1000", 11.5, "middle", BLUE, "bold", True)
    s.line(186, 232, 298, 196, GREEN, 2.4, arrow=True); s.text(232, 258, "c2.show()", 12, "middle", GREEN, "bold", True); s.text(246, 276, "this = 2000", 11.5, "middle", GREEN, "bold", True)
    s.text(14, 22, "The compiler quietly rewrites  c1.show()  as  Counter::show(&c1)", 12.5, "start", INK, "bold")
    s.text(14, 42, "so every non-static member function receives the object's address as a hidden first argument.", 11.5, "start", GREY, italic=True)
    s.text(310, 316, "In a const member function, this has type  const Counter *;  static functions have no this.", 11.5, "middle", GREY, italic=True)
    return s.render()


def static_member():
    s = Svg("static_member", 620, 330, "A static data member exists once for the whole class; each of the three Book objects has its own serial number but they all see the same alive counter")
    s.rect(180, 14, 260, 70, F_PUR, PUR, 8, 2.5); s.text(310, 36, "Book::alive  (static)", 13, "middle", PUR, "bold", True)
    s.text(310, 66, "3", 22, "middle", INK, "bold", True)
    s.text(450, 36, "ONE copy,", 11.5, "start", PUR, italic=True); s.text(450, 52, "belongs to the class", 11.5, "start", PUR, italic=True)
    for i, (n, sr) in enumerate([("a", 1001), ("b", 1002), ("c", 1003)]):
        x = 20 + i * 200
        s.rect(x, 170, 180, 80, F_BLUE, BLUE, 8, 2); s.text(x + 12, 190, f"object {n}", 12.5, "start", BLUE, "bold", True)
        s.box(x + 12, 202, 156, 36, f"serial = {sr}", PAPER, BLUE, 13, True)
        s.line(x + 90, 168, 310, 86, PUR, 1.6, dash="5 3", arrow=True)
    s.text(310, 280, "each object has its OWN serial;  all of them read and update the SAME alive", 12.5, "middle", INK, "bold")
    s.text(310, 302, "static members are not part of the object, so sizeof(Book) does not include them", 11.5, "middle", GREY, italic=True)
    s.text(310, 322, "Book::alive  and  a.alive  name the same variable", 11.5, "middle", PUR, mono=True)
    return s.render()


def object_lifetimes():
    s = Svg("object_lifetimes", 620, 320, "Timeline: a global object lives from before main to after main, a static local object from its first use to program end, an automatic local object only during each call")
    X0, X1 = 140, 590; M0, M1 = 200, 540
    s.rect(M0, 28, M1 - M0, 214, F_GREY, "#cfc8b8", 0, 1, "4 3"); s.text((M0 + M1) / 2, 42, "main() runs", 11, "middle", GREY, italic=True)
    s.text(X0, 18, "before main", 11, "start", GREY, italic=True); s.text(X1, 18, "after main", 11, "end", GREY, italic=True)
    calls = [(260, 310), (400, 450)]
    for a, b in calls:
        s.rect(a, 54, b - a, 188, "#e7e2d4", "#cfc8b8", 0, 1); s.text((a + b) / 2, 66, "f()", 11, "middle", GREY, italic=True)
    rows = [("global  g", [(X0, X1)], BLUE, "constructed before main, destroyed after it"),
            ("static local  s", [(260, X1)], PUR, "constructed on the FIRST call, destroyed at exit"),
            ("auto local  a", calls, ACC, "constructed and destroyed on every call")]
    for i, (nm, segs, c, note) in enumerate(rows):
        y = 84 + i * 52
        s.text(10, y + 17, nm, 12.5, "start", INK, "bold", True)
        for a, b in segs:
            s.rect(a, y, b - a, 24, c, c, 4)
        s.text(X0, y + 40, note, 10.5, "start", GREY, italic=True)
    s.text(310, 270, "destruction order of static-duration objects is the reverse of their construction", 11.5, "middle", GREY, italic=True)
    s.text(310, 290, "(s was built after g, so ~s runs before ~g)", 11.5, "middle", GREY, italic=True)
    return s.render()


def const_member():
    s = Svg("const_member", 620, 320, "Which member functions each kind of object may call: a non-const object may call both kinds, a const object only const member functions")
    s.text(310, 20, "who may call what?", 14, "middle", INK, "bold")
    cols = ["const member function\ndouble getBalance() const", "non-const member function\nvoid deposit(double)"]
    for j, c in enumerate(cols):
        s.rect(190 + j * 210, 36, 200, 50, F_AMB, AMB, 6); s.text(290 + j * 210, 56, c, 11.5, "middle", INK, "bold", False)
    rows = [("Account acc;", "non-const object"), ("const Account fixed;", "const object")]
    cells = [[("OK", GREEN, F_GREEN), ("OK", GREEN, F_GREEN)], [("OK", GREEN, F_GREEN), ("compile error", RED, F_RED)]]
    for i, (a, b) in enumerate(rows):
        y = 100 + i * 80
        s.rect(14, y, 168, 66, F_BLUE, BLUE, 6); s.text(98, y + 28, a, 12, "middle", INK, "bold", True); s.text(98, y + 48, b, 11, "middle", GREY, italic=True)
        for j in range(2):
            t, c, f = cells[i][j]
            s.rect(190 + j * 210, y, 200, 66, f, c, 6, 2); s.text(290 + j * 210, y + 38, t, 15, "middle", c, "bold")
    s.text(310, 280, "const after the parameter list promises: this function will not change the object's data.", 12, "middle", INK)
    s.text(310, 300, "mutable data members are the one exception (e.g. a cache or access counter).", 11.5, "middle", GREY, italic=True)
    return s.render()


def inline_expansion():
    s = Svg("inline_expansion", 620, 320, "A normal call jumps to the function body and back; an inline function has its body pasted into the caller so no jump is needed")
    s.text(150, 20, "Normal call", 14, "middle", RED, "bold"); s.text(465, 20, "Inline expansion", 14, "middle", GREEN, "bold")
    s.rect(30, 40, 240, 120, F_GREY, GREY, 6, 1.5)
    for i, t in enumerate(["x = 3;", "y = square(x);   // call", "z = y + 1;"]):
        s.text(42, 64 + i * 28, t, 12, "start", INK, mono=True)
    s.rect(60, 196, 180, 60, F_BLUE, BLUE, 6, 2); s.text(150, 222, "int square(int a)", 12, "middle", INK, "bold", True); s.text(150, 242, "{ return a * a; }", 12, "middle", INK, mono=True)
    s.path("M250,92 L282,92 L282,224 L242,224", RED, 2.2, arrow=True); s.text(288, 150, "jump", 11, "start", RED, "bold")
    s.path("M60,236 L18,236 L18,120 L38,120", GREEN, 2.2, arrow=True); s.text(8, 180, "return", 11, "start", GREEN, "bold")
    s.text(150, 282, "cost: save state, jump, return", 11.5, "middle", GREY, italic=True)
    s.rect(340, 40, 260, 120, F_GREEN, GREEN, 6, 1.5)
    for i, t in enumerate(["x = 3;", "y = x * x;   // pasted body", "z = y + 1;"]):
        s.text(352, 64 + i * 28, t, 12, "start", INK, mono=True)
    s.text(470, 196, "no call, no jump, no return", 12.5, "middle", GREEN, "bold")
    s.text(470, 218, "faster for tiny functions", 11.5, "middle", GREY)
    s.text(470, 240, "but every use adds a copy of the\nbody: bigger executable", 11.5, "middle", GREY, italic=True)
    s.text(470, 282, "inline is a REQUEST: the compiler decides", 11.5, "middle", GREY, italic=True)
    s.line(310, 14, 310, 310, "#cfc8b8", 1, dash="5 4")
    return s.render()


def friend_access():
    s = Svg("friend_access", 620, 330, "A class with private data: its friend function and friend class may access the private part, an ordinary outside function may not")
    s.rect(14, 30, 250, 270, F_GREY, GREY, 10, 2); s.text(26, 52, "class Meter", 13, "start", INK, "bold", True)
    s.rect(30, 66, 218, 52, F_GREEN, GREEN, 8, 2); s.text(42, 86, "public:", 11.5, "start", GREEN, "bold", True); s.text(42, 106, "Meter(double v);", 12, "start", INK, mono=True)
    s.rect(30, 130, 218, 80, F_RED, RED, 8, 2); s.text(42, 150, "private:", 11.5, "start", RED, "bold", True); s.text(42, 172, "double m;", 12.5, "start", INK, mono=True)
    s.text(42, 198, "friend double total(...);", 11, "start", PUR, mono=True)
    s.text(42, 232, "friend class Mechanic;", 11, "start", PUR, mono=True)
    s.text(139, 270, "friend declarations are\ngranted by the class itself", 11, "middle", GREY, italic=True)
    outs = [("total(m, f)", "friend function", True, 40), ("Mechanic::tune()", "member of a friend class", True, 130), ("other(m)", "ordinary function", False, 220)]
    for t, d, ok, y in outs:
        c, f = (PUR, F_PUR) if ok else (RED, F_RED)
        s.rect(380, y, 226, 70, f, c, 8, 2); s.text(493, y + 28, t, 13, "middle", INK, "bold", True); s.text(493, y + 50, d, 11.5, "middle", GREY, italic=True)
        s.line(378, y + 35, 250, 165, c, 2.4, dash=None if ok else "5 3", arrow=ok)
        s.text(322, y + 22, "OK" if ok else "blocked", 11.5, "middle", c, "bold", True)
    return s.render()


def scope_resolution():
    s = Svg("scope_resolution", 620, 340, "The :: operator selects a name from a specific scope: ::x is the global x, Item::count a class member, Metric::rate a namespace member")
    s.rect(10, 10, 600, 320, F_GREY, GREY, 10, 2); s.text(24, 32, "global scope", 12.5, "start", INK, "bold")
    s.rect(24, 44, 140, 44, F_AMB, AMB, 6, 2); s.text(94, 72, "int x = 100;", 12.5, "middle", INK, "bold", True)
    s.rect(24, 110, 270, 64, F_PUR, PUR, 6, 2); s.text(36, 130, "class Item", 12, "start", PUR, "bold", True)
    s.text(36, 150, "static int count;   int x;", 12, "start", INK, mono=True); s.text(36, 166, "void show() const;", 12, "start", INK, mono=True)
    s.rect(320, 44, 130, 66, F_GREEN, GREEN, 6, 2); s.text(385, 62, "namespace Metric", 11.5, "middle", GREEN, "bold", True); s.text(385, 90, "rate = 1.0", 12.5, "middle", INK, mono=True)
    s.rect(470, 44, 130, 66, F_BLUE, BLUE, 6, 2); s.text(535, 62, "namespace Imperial", 11, "middle", BLUE, "bold", True); s.text(535, 90, "rate = 2.54", 12.5, "middle", INK, mono=True)
    s.rect(24, 198, 576, 118, F_BLUE, BLUE, 8, 2); s.text(36, 218, "int main() {   int x = 5;      // local x hides the global x", 12, "start", BLUE, "bold", True)
    rows = [("x", "5", "the local (nearest scope)"), ("::x", "100", "the GLOBAL x, skipping the local"), ("Item::count", "class member", "static member of Item"),
            ("Metric::rate  vs  Imperial::rate", "1.0  vs  2.54", "different namespaces")]
    for i, (a, b, c) in enumerate(rows):
        y = 238 + i * 19
        s.text(40, y + 4, a, 12, "start", INK, "bold", True); s.text(270, y + 4, "= " + b, 12, "start", INK, mono=True); s.text(410, y + 4, c, 10.5, "start", GREY, italic=True)
    return s.render()


def lambda_anatomy():
    s = Svg("lambda_anatomy", 620, 300, "Anatomy of a lambda expression: capture list in square brackets, parameter list, optional return type, and body")
    s.text(14, 24, "auto f = [base](int x) -> int { return x + base; };", 14, "start", INK, "bold", True)
    parts = [("[base]", "capture list", "which outer variables the body may use, and how (copy / reference)", ACC, F_ACC),
             ("(int x)", "parameters", "inputs, exactly like a normal function", BLUE, F_BLUE),
             ("-> int", "return type (optional)", "usually deduced from the return statement; write it when ambiguous", GREEN, F_GREEN),
             ("{ return x + base; }", "body", "the code that runs on each call", PUR, F_PUR)]
    for i, (t, h, d, c, f) in enumerate(parts):
        y = 44 + i * 54
        s.rect(14, y, 180, 42, f, c, 6, 2); s.text(104, y + 27, t, 12.5, "middle", INK, "bold", True)
        s.text(206, y + 18, h, 12.5, "start", c, "bold"); s.text(206, y + 35, d, 11, "start", GREY)
    s.rect(14, 266, 592, 28, F_GREY, GREY, 6)
    s.text(310, 285, "f(5) calls it.  Its type is an unnamed compiler-generated class with an operator(): auto stores it.", 11.5, "middle", INK)
    return s.render()


def capture_modes():
    s = Svg("capture_modes", 620, 360, "Capture by value copies the variable when the lambda is created; capture by reference refers to the original, so later changes are seen")
    s.text(155, 20, "[x]  capture by value", 13, "middle", BLUE, "bold", True); s.text(465, 20, "[&x]  capture by reference", 13, "middle", GREEN, "bold", True)
    for x0, c, f in ((0, BLUE, F_BLUE), (310, GREEN, F_GREEN)):
        s.box(x0 + 14, 44, 100, 40, "x = 10", F_AMB, AMB, 13, True)
        s.text(x0 + 64, 102, "outer variable", 10.5, "middle", GREY, italic=True)
        s.rect(x0 + 160, 36, 130, 74, f, c, 8, 2); s.text(x0 + 225, 54, "lambda", 11.5, "middle", c, "bold")
    s.box(180, 64, 94, 34, "copy: 10", PAPER, BLUE, 12, True)
    s.line(116, 64, 178, 76, BLUE, 2, dash="4 3", arrow=True); s.text(147, 58, "copy", 10, "middle", BLUE, italic=True)
    s.text(535, 84, "alias of outer x", 11.5, "middle", GREEN, "bold")
    s.line(468, 66, 418, 66, GREEN, 2.4, arrow=True)
    s.text(155, 134, "x = 99;   // outer changes later", 11.5, "middle", INK, mono=True); s.text(465, 134, "x = 99;   // outer changes later", 11.5, "middle", INK, mono=True)
    s.rect(14, 146, 280, 46, F_BLUE, BLUE, 6, 2); s.text(154, 166, "f() still sees 10", 13, "middle", BLUE, "bold", True); s.text(154, 183, "the copy is frozen at creation", 11, "middle", GREY, italic=True)
    s.rect(324, 146, 280, 46, F_GREEN, GREEN, 6, 2); s.text(464, 166, "f() now sees 99", 13, "middle", GREEN, "bold", True); s.text(464, 183, "same variable; f() may modify it", 11, "middle", GREY, italic=True)
    forms = [("[ ]", "capture nothing"), ("[=]", "copy what the body uses"), ("[&]", "reference what the body uses"),
             ("[x] [&x]", "just x: by copy / by reference"), ("[=, &y]", "copy all, y by reference"), ("[this]", "the current object")]
    for i, (a, b) in enumerate(forms):
        y = 214 + (i % 3) * 30; x = 14 + (i // 3) * 300
        s.rect(x, y, 86, 24, F_AMB, AMB, 4); s.text(x + 43, y + 17, a, 11.5, "middle", INK, "bold", True); s.text(x + 94, y + 17, b, 11, "start", INK)
    s.text(310, 326, "By-value captures are read-only inside the lambda unless it is declared mutable.", 11.5, "middle", GREY, italic=True)
    s.text(310, 346, "A reference capture dangles if the lambda outlives the variable (e.g. returned from a function).", 11.5, "middle", RED, italic=True)
    return s.render()


def build():
    fns = (proc_vs_oop, oop_pillars, ref_vs_ptr, class_object, access_specifiers, ctor_kinds, copy_shallow_deep, ctor_dtor_order,
           this_pointer, static_member, object_lifetimes, const_member, inline_expansion, friend_access, scope_resolution,
           lambda_anatomy, capture_modes)
    return {f.__name__: f() for f in fns}
