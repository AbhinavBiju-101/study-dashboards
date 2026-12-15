from svgkit import *


def cls(s, x, y, w, h, label, fill=F_BLUE, stroke=BLUE, size=12.5):
    s.box(x, y, w, h, label, fill, stroke, size, True, "bold", rx=6)


def up(s, x1, y1, x2, y2, color=GREY):
    s.line(x1, y1, x2, y2, color, 2, arrow=True)


def inheritance_types():
    s = Svg("inheritance_types", 620, 340, "The five inheritance patterns: single, multiple, multilevel, hierarchical and multipath (diamond); arrows point from derived class to base class")
    T = lambda x, t: s.text(x, 18, t, 13, "middle", INK, "bold")
    # single
    T(100, "Single"); cls(s, 60, 34, 80, 32, "A"); cls(s, 60, 110, 80, 32, "B", F_GREEN, GREEN); up(s, 100, 110, 100, 68)
    s.text(100, 164, "B : A", 11.5, "middle", GREY, mono=True)
    # multiple
    T(310, "Multiple"); cls(s, 245, 34, 60, 32, "A"); cls(s, 325, 34, 60, 32, "B"); cls(s, 285, 110, 60, 32, "C", F_GREEN, GREEN)
    up(s, 305, 110, 280, 68); up(s, 325, 110, 350, 68); s.text(310, 164, "C : A, B", 11.5, "middle", GREY, mono=True)
    # multilevel
    T(520, "Multilevel"); cls(s, 480, 28, 80, 28, "A"); cls(s, 480, 82, 80, 28, "B", F_AMB, AMB); cls(s, 480, 136, 80, 28, "C", F_GREEN, GREEN)
    up(s, 520, 82, 520, 58); up(s, 520, 136, 520, 112); s.text(520, 184, "B : A,  C : B", 11.5, "middle", GREY, mono=True)
    # hierarchical
    T(100, "Hierarchical") if False else s.text(100, 208, "Hierarchical", 13, "middle", INK, "bold")
    cls(s, 60, 222, 80, 28, "A"); cls(s, 8, 286, 60, 28, "B", F_GREEN, GREEN); cls(s, 72, 286, 60, 28, "C", F_GREEN, GREEN); cls(s, 136, 286, 60, 28, "D", F_GREEN, GREEN)
    up(s, 38, 286, 84, 252); up(s, 102, 286, 100, 252); up(s, 166, 286, 118, 252)
    # multipath
    s.text(330, 208, "Multipath (diamond)", 13, "middle", INK, "bold")
    cls(s, 300, 222, 60, 26, "A"); cls(s, 240, 262, 60, 26, "B", F_AMB, AMB); cls(s, 360, 262, 60, 26, "C", F_AMB, AMB); cls(s, 300, 304, 60, 26, "D", F_GREEN, GREEN)
    up(s, 318, 262, 326, 250); up(s, 372, 262, 344, 250); up(s, 318, 304, 276, 290); up(s, 342, 304, 384, 290)
    s.rect(470, 226, 144, 100, F_GREY, GREY, 8)
    s.text(542, 248, "arrow = \"inherits from\"", 11.5, "middle", INK, "bold"); s.text(542, 268, "points from the derived\nclass up to its base", 11, "middle", GREY, italic=True)
    s.text(542, 306, "hybrid = any mix", 11, "middle", GREY, italic=True)
    return s.render()


def derived_layout():
    s = Svg("derived_layout", 620, 300, "A Student object contains a complete Person part with name and id, followed by Student's own member cgpa")
    s.text(14, 20, "class Student : public Person { double cgpa; };", 12.5, "start", INK, "bold", True)
    s.rect(30, 40, 300, 220, F_GREEN, GREEN, 10, 2.5); s.text(44, 62, "Student object", 13, "start", GREEN, "bold", True)
    s.rect(46, 74, 268, 100, F_BLUE, BLUE, 8, 2); s.text(58, 94, "Person part (inherited)", 12, "start", BLUE, "bold", True)
    s.box(60, 106, 112, 54, "name\n(protected)", PAPER, BLUE, 11.5, True); s.box(184, 106, 112, 54, "id\n(private, hidden)", PAPER, RED, 10.5, True)
    s.rect(46, 186, 268, 62, F_AMB, AMB, 8, 2); s.text(58, 206, "Student part (own)", 12, "start", AMB, "bold", True)
    s.box(60, 214, 236, 28, "cgpa", PAPER, AMB, 12, True)
    s.text(350, 76, "A derived object IS-A base object:", 12.5, "start", INK, "bold")
    s.text(350, 98, "the whole Person part sits inside it,", 12, "start", INK); s.text(350, 116, "so a Student can be used wherever", 12, "start", INK); s.text(350, 134, "a Person is expected.", 12, "start", INK)
    s.text(350, 170, "Inherited: data and ordinary functions.", 12, "start", GREEN, "bold")
    s.text(350, 190, "Not inherited: constructors, destructor,", 12, "start", RED, "bold"); s.text(350, 208, "assignment operator, friends.", 12, "start", RED, "bold")
    s.text(350, 240, "The derived class cannot touch the", 11.5, "start", GREY, italic=True); s.text(350, 256, "base's private id directly.", 11.5, "start", GREY, italic=True)
    return s.render()


def inherit_access():
    s = Svg("inherit_access", 620, 320, "Matrix showing the access level a base class member has in the derived class for public, protected and private inheritance")
    s.text(14, 22, "How the INHERITANCE MODE changes what a derived class (and the outside) sees", 12.5, "start", INK, "bold")
    heads = ["class D : public B", "class D : protected B", "class D : private B"]
    for j, h in enumerate(heads):
        s.rect(170 + j * 148, 36, 144, 34, F_GREY, GREY, 4); s.text(242 + j * 148, 58, h, 11, "middle", INK, "bold", True)
    rows = [("public in B", [("public", GREEN, F_GREEN), ("protected", AMB, F_AMB), ("private", RED, F_RED)]),
            ("protected in B", [("protected", AMB, F_AMB), ("protected", AMB, F_AMB), ("private", RED, F_RED)]),
            ("private in B", [("inaccessible", GREY, "#e9e5da")] * 3)]
    for i, (lab, cells) in enumerate(rows):
        y = 76 + i * 56
        s.rect(14, y, 150, 50, F_BLUE, BLUE, 4); s.text(89, y + 30, lab, 12, "middle", INK, "bold", True)
        for j, (t, c, f) in enumerate(cells):
            s.rect(170 + j * 148, y, 144, 50, f, c, 4, 1.8); s.text(242 + j * 148, y + 30, t, 13, "middle", c, "bold")
    s.text(14, 262, "cell = the member's access level inside D.  \"private in D\" still lets D's own functions use it;", 11.5, "start", GREY, italic=True)
    s.text(14, 280, "it only blocks D's own derived classes and outside code.  \"inaccessible\" = even D cannot name it.", 11.5, "start", GREY, italic=True)
    s.text(14, 304, "public inheritance is the normal choice: it models \"D is a B\".", 12, "start", GREEN, "bold")
    return s.render()


def multiple_layout():
    s = Svg("multiple_layout", 620, 300, "An object of class C inheriting from A and B contains an A part and a B part; both have val(), so c.val() is ambiguous while c.A::val() is not")
    s.text(14, 20, "class C : public A, public B { ... };", 12.5, "start", INK, "bold", True)
    s.rect(20, 40, 240, 230, F_GREEN, GREEN, 10, 2.5); s.text(34, 62, "object c  (class C)", 13, "start", GREEN, "bold", True)
    s.rect(36, 74, 208, 56, F_BLUE, BLUE, 6, 2); s.text(48, 94, "A part", 12, "start", BLUE, "bold", True); s.text(48, 116, "int val() const", 11.5, "start", INK, mono=True)
    s.rect(36, 140, 208, 56, F_AMB, AMB, 6, 2); s.text(48, 160, "B part", 12, "start", AMB, "bold", True); s.text(48, 182, "int val() const", 11.5, "start", INK, mono=True)
    s.rect(36, 206, 208, 50, F_PUR, PUR, 6, 2); s.text(48, 226, "C part (own members)", 12, "start", PUR, "bold", True)
    s.rect(300, 52, 300, 44, F_RED, RED, 6, 2); s.text(312, 72, "c.val();", 13, "start", INK, "bold", True); s.text(312, 88, "error: request for 'val' is ambiguous", 11, "start", RED, "bold")
    s.line(298, 74, 246, 106, RED, 2, dash="5 3", arrow=True); s.line(298, 74, 246, 164, RED, 2, dash="5 3", arrow=True)
    s.rect(300, 120, 300, 44, F_GREEN, GREEN, 6, 2); s.text(312, 140, "c.A::val();   c.B::val();", 13, "start", INK, "bold", True); s.text(312, 156, "name the base explicitly: fixed", 11, "start", GREEN, "bold")
    s.rect(300, 188, 300, 68, F_GREY, GREY, 6)
    s.text(312, 208, "int total() const {", 11.5, "start", INK, mono=True); s.text(312, 226, "  return A::val() + B::val();", 11.5, "start", INK, mono=True); s.text(312, 244, "}", 11.5, "start", INK, mono=True)
    s.text(300, 284, "Only an actual use of val() is an error.", 11.5, "start", GREY, italic=True)
    return s.render()


def multilevel_chain():
    s = Svg("multilevel_chain", 620, 320, "Multilevel inheritance Vehicle then Car then SportsCar: each level adds a member and an info function that calls the level above")
    s.text(14, 20, "Vehicle  <-  Car  <-  SportsCar", 13, "start", INK, "bold", True)
    s.rect(20, 36, 300, 270, F_GREEN, GREEN, 10, 2.5); s.text(34, 58, "SportsCar object", 12.5, "start", GREEN, "bold", True)
    s.rect(34, 68, 272, 188, F_AMB, AMB, 8, 2); s.text(46, 88, "Car part", 12.5, "start", AMB, "bold", True)
    s.rect(48, 98, 244, 80, F_BLUE, BLUE, 6, 2); s.text(60, 118, "Vehicle part", 12, "start", BLUE, "bold", True); s.box(62, 130, 216, 36, "int wheels", PAPER, BLUE, 12, True)
    s.box(48, 188, 244, 28, "int doors", PAPER, AMB, 12, True)
    s.box(34, 264, 272, 30, "int topSpeed", PAPER, GREEN, 12, True)
    steps = [("SportsCar::info()", "prints top speed, then calls", GREEN, F_GREEN), ("Car::info()", "prints doors, then calls", AMB, F_AMB), ("Vehicle::info()", "prints wheels", BLUE, F_BLUE)]
    for i, (a, b, c, f) in enumerate(steps):
        y = 56 + i * 82
        s.rect(350, y, 250, 60, f, c, 8, 2); s.text(362, y + 24, a, 12.5, "start", INK, "bold", True); s.text(362, y + 44, b, 11.5, "start", GREY)
        if i < 2: s.line(475, y + 60, 475, y + 80, c, 2.2, arrow=True)
    s.text(350, 308, "members accumulate down the chain", 11.5, "start", GREY, italic=True)
    return s.render()


def hier_tree():
    s = Svg("hier_tree", 620, 320, "Hierarchical inheritance: Manager, Engineer and Intern all derive from Employee and share its members but add their own")
    s.rect(200, 20, 220, 90, F_BLUE, BLUE, 8, 2); s.text(310, 42, "class Employee", 13, "middle", BLUE, "bold", True)
    s.text(310, 66, "string name;", 12, "middle", INK, mono=True); s.text(310, 86, "double base;", 12, "middle", INK, mono=True)
    kids = [("Manager", "double bonus;", "pay = base + bonus", 14), ("Engineer", "int overtime;", "pay = base + overtime*100", 218), ("Intern", "int hours;", "pay = hours * 50", 422)]
    for n, m, p, x in kids:
        s.rect(x, 190, 184, 100, F_GREEN, GREEN, 8, 2); s.text(x + 92, 212, "class " + n, 12.5, "middle", GREEN, "bold", True)
        s.text(x + 92, 238, m, 12, "middle", INK, mono=True); s.text(x + 92, 262, p, 10.5, "middle", GREY, mono=True)
        s.line(x + 92, 190, 310, 112, GREY, 2, arrow=True)
    s.text(310, 160, "each derived class: its own extra members + the shared base part", 11.5, "middle", GREY, italic=True)
    s.text(310, 312, "siblings know nothing about each other; a change in Employee affects all three", 11.5, "middle", GREY, italic=True)
    return s.render()


def diamond_problem():
    s = Svg("diamond_problem", 620, 340, "Without virtual inheritance a TA object contains two separate Person parts, one inside Student and one inside Employee, so t.age is ambiguous")
    s.text(14, 14, "class Student : public Person {};   class Employee : public Person {};", 11, "start", INK, "bold", True)
    s.text(14, 30, "class TA : public Student, public Employee {};", 11, "start", INK, "bold", True)
    s.rect(20, 40, 330, 288, F_GREEN, GREEN, 10, 2.5); s.text(34, 60, "TA object  t", 13, "start", GREEN, "bold", True)
    s.rect(34, 68, 302, 108, F_BLUE, BLUE, 8, 2); s.text(46, 88, "Student part", 12, "start", BLUE, "bold", True)
    s.rect(52, 98, 266, 66, F_RED, RED, 6, 2); s.text(64, 118, "Person part  (copy #1)", 11.5, "start", RED, "bold", True); s.box(74, 126, 120, 28, "int age", PAPER, RED, 12, True)
    s.rect(34, 186, 302, 108, F_AMB, AMB, 8, 2); s.text(46, 206, "Employee part", 12, "start", AMB, "bold", True)
    s.rect(52, 216, 266, 66, F_RED, RED, 6, 2); s.text(64, 236, "Person part  (copy #2)", 11.5, "start", RED, "bold", True); s.box(74, 244, 120, 28, "int age", PAPER, RED, 12, True)
    s.rect(380, 60, 224, 60, F_RED, RED, 6, 2); s.text(392, 82, "t.age = 5;", 13, "start", INK, "bold", True); s.text(392, 102, "ambiguous: which age?", 11.5, "start", RED, "bold")
    s.line(378, 82, 320, 144, RED, 2, dash="5 3", arrow=True); s.line(378, 82, 320, 262, RED, 2, dash="5 3", arrow=True)
    s.rect(380, 140, 224, 80, F_GREEN, GREEN, 6, 2); s.text(392, 162, "t.Student::age = 20;", 12, "start", INK, "bold", True); s.text(392, 182, "t.Employee::age = 30;", 12, "start", INK, "bold", True); s.text(392, 204, "two independent values", 11.5, "start", GREEN, "bold")
    s.text(380, 250, "ONE person, but TWO ages!", 12, "start", RED, "bold"); s.text(380, 270, "wasted memory and an inconsistent", 11.5, "start", GREY, italic=True); s.text(380, 286, "state. That is the diamond problem.", 11.5, "start", GREY, italic=True)
    return s.render()


def diamond_virtual():
    s = Svg("diamond_virtual", 620, 340, "With virtual inheritance Student and Employee share a single Person part inside the TA object")
    s.text(14, 20, "class Student : virtual public Person {};   class Employee : virtual public Person {};", 11, "start", INK, "bold", True)
    s.rect(20, 36, 380, 290, F_GREEN, GREEN, 10, 2.5); s.text(34, 58, "TA object  t", 13, "start", GREEN, "bold", True)
    s.rect(34, 70, 170, 84, F_BLUE, BLUE, 8, 2); s.text(46, 90, "Student part", 12, "start", BLUE, "bold", True); s.text(46, 112, "(+ hidden link to", 10.5, "start", GREY, italic=True); s.text(46, 126, "the shared Person)", 10.5, "start", GREY, italic=True)
    s.rect(220, 70, 170, 84, F_AMB, AMB, 8, 2); s.text(232, 90, "Employee part", 12, "start", AMB, "bold", True); s.text(232, 112, "(+ hidden link to", 10.5, "start", GREY, italic=True); s.text(232, 126, "the shared Person)", 10.5, "start", GREY, italic=True)
    s.rect(80, 200, 260, 100, F_PUR, PUR, 8, 2.5); s.text(210, 224, "ONE shared Person part", 13, "middle", PUR, "bold", True); s.box(130, 242, 160, 38, "int age", PAPER, PUR, 13, True)
    s.line(119, 156, 170, 198, PUR, 2.2, arrow=True); s.line(305, 156, 250, 198, PUR, 2.2, arrow=True)
    s.rect(420, 70, 190, 150, F_GREEN, GREEN, 6, 2)
    for i, t in enumerate(["t.age = 25;", "t.Student::age  -> 25", "t.Employee::age -> 25", "no ambiguity: there is", "only one age"]):
        s.text(432, 94 + i * 26, t, 11.5, "start", INK if i < 3 else GREEN, "bold" if i in (0, 3, 4) else "normal", i < 3)
    s.text(420, 252, "The most-derived class (TA) is", 11.5, "start", GREY, italic=True); s.text(420, 268, "responsible for constructing the", 11.5, "start", GREY, italic=True); s.text(420, 284, "shared base exactly once.", 11.5, "start", GREY, italic=True)
    return s.render()


def inherit_ctor_order():
    s = Svg("inherit_ctor_order", 620, 340, "Construction order: base class, then member objects, then the derived constructor body; destruction runs in exactly the reverse order")
    s.text(14, 20, "class Derived : public Base { Engine e; ... };      Derived d;", 12, "start", INK, "bold", True)
    s.text(150, 52, "constructing", 13, "middle", BLUE, "bold"); s.text(470, 52, "destroying", 13, "middle", RED, "bold")
    con = [("1", "Base()", "the base part first", F_BLUE, BLUE), ("2", "Engine()", "member objects, in declaration order", F_AMB, AMB), ("3", "Derived() body", "the derived constructor's own code", F_GREEN, GREEN)]
    for i, (n, a, b, f, c) in enumerate(con):
        y = 66 + i * 78
        s.rect(20, y, 260, 62, f, c, 8, 2); s.text(36, y + 26, n, 18, "start", c, "bold", True); s.text(66, y + 26, a, 13.5, "start", INK, "bold", True); s.text(66, y + 46, b, 11, "start", GREY)
    des = [("1", "~Derived() body", "the derived destructor first", F_GREEN, GREEN), ("2", "~Engine()", "member objects, reverse order", F_AMB, AMB), ("3", "~Base()", "the base part last", F_BLUE, BLUE)]
    for i, (n, a, b, f, c) in enumerate(des):
        y = 66 + i * 78
        s.rect(340, y, 260, 62, f, c, 8, 2); s.text(356, y + 26, n, 18, "start", c, "bold", True); s.text(386, y + 26, a, 13.5, "start", INK, "bold", True); s.text(386, y + 46, b, 11, "start", GREY)
    s.line(282, 97, 338, 253, GREY, 1.4, dash="4 4", arrow=True) if False else None
    s.text(310, 316, "Multiple bases: constructed in the order they are DECLARED (virtual bases first); destroyed in reverse.", 11, "middle", GREY, italic=True)
    s.text(310, 334, "Rule: build the foundation first, tear it down last.", 11.5, "middle", GREY, italic=True)
    return s.render()


def overload_resolution():
    s = Svg("overload_resolution", 620, 362, "Calls to print are matched to overloaded versions by argument types: exact match, promotion or conversion")
    s.text(14, 20, "call", 12, "start", GREY, "bold"); s.text(380, 20, "overloaded functions", 12, "start", GREY, "bold")
    calls = [("print(5)", 0, "exact", GREEN), ("print(2.5)", 1, "exact", GREEN), ("print('A')", 0, "promotion char->int", AMB), ("print(\"hi\")", 2, "conversion to string", PUR), ("print(3, 4)", 3, "two arguments", GREEN)]
    funcs = ["void print(int)", "void print(double)", "void print(const string &)", "void print(int, int)"]
    for i, f in enumerate(funcs):
        y = 38 + i * 64
        s.rect(380, y, 230, 46, F_BLUE, BLUE, 6, 2); s.text(395, y + 29, f, 12, "start", INK, "bold", True)
    for i, (c, t, why, col) in enumerate(calls):
        y = 38 + i * 50
        s.rect(14, y, 150, 38, F_GREY, GREY, 6); s.text(89, y + 25, c, 13, "middle", INK, "bold", True)
        s.line(166, y + 19, 378, 38 + t * 64 + 23, col, 2.2, dash=None if col == GREEN else "5 3", arrow=True)
        s.text(200, y + 14 if False else y + 12, "", 1)
    s.rect(14, 324, 596, 30, F_GREY, GREY, 6)
    s.text(24, 344, "preference:  exact match  >  promotion (char->int, float->double)  >  standard/user conversion  >  ambiguity (error)", 10.5, "start", INK, "bold")
    s.rect(14, 296, 12, 12, GREEN, GREEN, 2); s.text(32, 306, "exact", 10.5, "start"); s.rect(90, 296, 12, 12, AMB, AMB, 2); s.text(108, 306, "promotion (dashed)", 10.5, "start"); s.rect(250, 296, 12, 12, PUR, PUR, 2); s.text(268, 306, "conversion (dashed)", 10.5, "start")
    return s.render()


def operator_translate():
    s = Svg("operator_translate", 620, 320, "The compiler rewrites operator expressions as calls to operator functions, either members or non-members")
    s.text(14, 20, "you write", 12, "start", GREY, "bold"); s.text(320, 20, "the compiler calls", 12, "start", GREY, "bold")
    rows = [("a + b", "a.operator+(b)", "member", GREEN, F_GREEN), ("-a", "a.operator-()", "member", GREEN, F_GREEN), ("a++", "a.operator++(0)", "member, dummy int", GREEN, F_GREEN),
            ("a[i]", "a.operator[](i)", "member", GREEN, F_GREEN), ("a == b", "a.operator==(b)", "member", GREEN, F_GREEN),
            ("2 * a", "operator*(2, a)", "non-member", PUR, F_PUR), ("cout << a", "operator<<(cout, a)", "non-member", PUR, F_PUR)]
    for i, (a, b, c, col, f) in enumerate(rows):
        y = 32 + i * 40
        s.rect(14, y, 170, 32, F_GREY, GREY, 6); s.text(99, y + 22, a, 13, "middle", INK, "bold", True)
        s.line(186, y + 16, 316, y + 16, col, 2.2, arrow=True)
        s.rect(320, y, 290, 32, f, col, 6, 1.8); s.text(332, y + 22, b, 12.5, "start", INK, "bold", True); s.text(520, y + 21, c, 9.5, "start", GREY, italic=True) if False else None
        s.text(602, y + 21, c, 10, "end", GREY, italic=True)
    s.text(14, 314, "a op b  is  a.operator op(b)  or  operator op(a, b): no new syntax, only new meanings.", 11, "start", GREY, italic=True)
    return s.render()


def static_vs_dynamic():
    s = Svg("static_vs_dynamic", 620, 340, "Without virtual, a call through an Animal pointer runs Animal::speak, decided at compile time; with virtual the real object type Dog decides at run time")
    s.text(155, 20, "non-virtual: static binding", 13, "middle", RED, "bold"); s.text(465, 20, "virtual: dynamic binding", 13, "middle", GREEN, "bold")
    for x0, c, f, res, who in ((0, RED, F_RED, "Animal::speak()  prints \"...\"", "decided by the POINTER's type"), (310, GREEN, F_GREEN, "Dog::speak()  prints \"Woof\"", "decided by the OBJECT's real type")):
        s.box(x0 + 20, 50, 130, 40, "Animal *p", F_AMB, AMB, 13, True)
        s.rect(x0 + 180, 40, 110, 64, F_BLUE, BLUE, 8, 2); s.text(x0 + 235, 60, "Dog object", 12, "middle", BLUE, "bold", True); s.text(x0 + 235, 82, "(Animal + Dog)", 10.5, "middle", GREY, italic=True)
        s.line(x0 + 152, 70, x0 + 178, 70, AMB, 2.4, arrow=True)
        s.text(x0 + 155, 130, "p->speak();", 14, "middle", INK, "bold", True)
        s.line(x0 + 155, 140, x0 + 155, 178, c, 2.6, arrow=True)
        s.rect(x0 + 20, 180, 270, 52, f, c, 8, 2); s.text(x0 + 155, 204, res, 12.5, "middle", INK, "bold", True); s.text(x0 + 155, 222, who, 11, "middle", c, "bold")
    s.text(155, 256, "compile time: the compiler sees\nthe type Animal * and fixes the call", 11.5, "middle", GREY, italic=True)
    s.text(465, 256, "run time: the program looks at the\nactual object (via its vptr, 5.2)", 11.5, "middle", GREY, italic=True)
    s.text(310, 316, "virtual keyword on Animal::speak()  =  the only difference between the two panels", 12, "middle", INK, "bold")
    s.line(310, 14, 310, 300, "#cfc8b8", 1, dash="5 4")
    return s.render()


def vtable_diagram():
    s = Svg("vtable_diagram", 620, 350, "Each object of a class with virtual functions starts with a hidden vptr that points to that class's vtable, a table of function addresses used for run-time dispatch")
    s.text(14, 20, "Shape *p = new Circle(2);    p->area();", 12.5, "start", INK, "bold", True)
    s.box(14, 44, 80, 36, "p", F_AMB, AMB, 13, True)
    s.rect(130, 40, 190, 80, F_BLUE, BLUE, 8, 2); s.text(225, 58, "Circle object", 11.5, "middle", BLUE, "bold", True)
    s.box(142, 66, 80, 40, "vptr", PAPER, RED, 12, True); s.box(228, 66, 80, 40, "r = 2", PAPER, BLUE, 12, True)
    s.line(96, 62, 128, 62, AMB, 2.4, arrow=True); s.text(112, 98, "1", 12, "middle", AMB, "bold")
    s.rect(380, 40, 230, 116, F_GREY, GREY, 8, 2); s.text(495, 58, "Circle's vtable (one per class)", 11, "middle", INK, "bold")
    for i, (a, b) in enumerate([("[0] ~Circle()", "Circle::~Circle"), ("[1] area()", "Circle::area"), ("[2] name()", "Circle::name")]):
        y = 68 + i * 28
        s.rect(390, y, 210, 24, F_GREEN if i == 1 else PAPER, GREEN if i == 1 else GREY, 3, 1.6 if i == 1 else 1)
        s.text(398, y + 17, a, 11, "start", INK, mono=True); s.text(594, y + 17, b.replace("Circle::", "C::"), 10.5, "end", GREEN if i == 1 else GREY, mono=True)
    s.path("M182,106 L182,134 L380,134 L380,96", RED, 2.2, arrow=True); s.text(260, 150, "2", 12, "middle", RED, "bold")
    steps = [("1", "follow p to the object"), ("2", "read its vptr: where the vtable is"), ("3", "pick the slot for area()"), ("4", "jump to that function: Circle::area")]
    for i, (n, t) in enumerate(steps):
        s.rect(14, 176 + i * 34, 24, 24, AMB, AMB, 12); s.text(26, 193 + i * 34, n, 12, "middle", PAPER, "bold"); s.text(48, 193 + i * 34, t, 12.5, "start", INK)
    s.rect(14, 318, 596, 26, F_GREY, GREY, 6)
    s.text(24, 336, "A Rectangle object has its own vptr to Rectangle's vtable, so the same call p->area() lands on Rectangle::area.", 10.5, "start", INK)
    s.text(330, 220, "cost: one extra pointer per object and one extra", 11.5, "start", GREY, italic=True); s.text(330, 238, "indirection per virtual call (tiny).", 11.5, "start", GREY, italic=True)
    s.text(330, 270, "Slots are fixed per class hierarchy, so the call", 11.5, "start", GREY, italic=True); s.text(330, 288, "needs no search at run time.", 11.5, "start", GREY, italic=True)
    return s.render()


def object_slicing():
    s = Svg("object_slicing", 620, 300, "Copying a Circle into a Shape variable keeps only the Shape part and loses the radius; a reference or pointer keeps the full object")
    s.text(14, 20, "Circle c;     Shape s = c;     // SLICING", 12.5, "start", INK, "bold", True)
    s.rect(20, 40, 220, 100, F_BLUE, BLUE, 8, 2); s.text(30, 58, "Circle c", 12, "start", BLUE, "bold", True)
    s.rect(34, 68, 192, 28, F_GREY, GREY, 4); s.text(130, 87, "Shape part (vptr -> Circle)", 10.5, "middle", INK)
    s.rect(34, 102, 192, 28, F_AMB, AMB, 4); s.text(130, 121, "radius", 11.5, "middle", INK, mono=True)
    s.line(244, 90, 340, 90, RED, 2.6, arrow=True); s.text(292, 80, "copy", 11, "middle", RED, "bold")
    s.rect(344, 40, 200, 100, F_RED, RED, 8, 2); s.text(354, 58, "Shape s", 12, "start", RED, "bold", True)
    s.rect(358, 68, 172, 28, F_GREY, GREY, 4); s.text(444, 87, "Shape part (vptr -> Shape)", 10.5, "middle", INK)
    s.text(444, 124, "radius is gone", 11.5, "middle", RED, "bold")
    s.text(20, 176, "s.name()  ->  \"Shape\"      (the Circle behaviour is lost too)", 12.5, "start", RED, "bold", True)
    s.rect(20, 196, 580, 80, F_GREEN, GREEN, 8, 2)
    s.text(34, 220, "no slicing:", 12.5, "start", GREEN, "bold"); s.text(34, 242, "void show(const Shape &s)  or  Shape *p = &c;   keep the REAL object,", 12, "start", INK, mono=True)
    s.text(34, 262, "so a virtual call still reaches Circle::name().  Pass polymorphic objects by reference or pointer.", 12, "start", INK)
    return s.render()


def virtual_dtor():
    s = Svg("virtual_dtor", 620, 340, "Deleting a Derived object through a Base pointer: without a virtual destructor only Base's destructor runs and Derived's buffer leaks; with virtual both run")
    s.text(155, 20, "non-virtual ~Base()", 13, "middle", RED, "bold", True); s.text(465, 20, "virtual ~Base()", 13, "middle", GREEN, "bold", True)
    s.text(310, 38, "Base *p = new Derived;      delete p;", 12, "middle", INK, "bold", True)
    for x0, ok in ((0, False), (310, True)):
        c, f = (GREEN, F_GREEN) if ok else (RED, F_RED)
        s.rect(x0 + 20, 54, 270, 104, F_BLUE, BLUE, 8, 2); s.text(x0 + 30, 72, "Derived object", 11.5, "start", BLUE, "bold", True)
        s.rect(x0 + 34, 80, 120, 66, F_AMB, AMB, 4); s.text(x0 + 94, 104, "Base part", 11.5, "middle", INK); s.text(x0 + 94, 124, "~Base", 11, "middle", GREY, mono=True)
        s.rect(x0 + 160, 80, 116, 66, F_PUR, PUR, 4); s.text(x0 + 218, 104, "Derived part", 11, "middle", INK); s.text(x0 + 218, 124, "int *buf -> heap", 10.5, "middle", GREY, mono=True)
        s.text(x0 + 155, 184, "what runs:", 11.5, "middle", GREY, italic=True)
    s.rect(30, 194, 250, 40, F_RED, RED, 6, 2); s.text(155, 219, "~Base() only", 14, "middle", INK, "bold", True)
    s.rect(340, 194, 250, 40, F_GREEN, GREEN, 6, 2); s.text(465, 219, "~Derived()  then  ~Base()", 13.5, "middle", INK, "bold", True)
    s.text(155, 262, "delete[] buf is never called:\nmemory leak (and undefined behaviour)", 12, "middle", RED, "bold")
    s.text(465, 262, "buf released, then the base part:\nclean and correct", 12, "middle", GREEN, "bold")
    s.text(310, 326, "Rule: a class meant to be a base class (has virtual functions) needs a virtual destructor.", 12, "middle", INK, "bold")
    s.line(310, 14, 310, 296, "#cfc8b8", 1, dash="5 4")
    return s.render()


def abstract_classes():
    s = Svg("abstract_classes", 620, 340, "Abstract class Shape with pure virtual functions cannot be instantiated; concrete derived classes Circle and Rectangle implement them and are used through Shape pointers")
    s.rect(180, 14, 260, 84, F_PUR, PUR, 8, 2.5); s.text(310, 34, "abstract class Shape", 13, "middle", PUR, "bold", True)
    s.text(310, 58, "virtual double area() const = 0;", 11, "middle", INK, mono=True); s.text(310, 76, "virtual ~Shape() {}", 11, "middle", INK, mono=True)
    for n, x, m in (("Circle", 40, "area() = 3.14*r*r"), ("Rectangle", 360, "area() = w*h")):
        s.rect(x, 150, 220, 64, F_GREEN, GREEN, 8, 2); s.text(x + 110, 172, "class " + n, 12.5, "middle", GREEN, "bold", True); s.text(x + 110, 196, m, 11.5, "middle", INK, mono=True)
        s.line(x + 110, 150, 310, 100, GREY, 2, arrow=True)
    s.rect(14, 118, 150, 24, F_RED, RED, 4); s.text(89, 135, "Shape s;   NOT allowed", 10.5, "middle", RED, "bold", True)
    s.text(310, 238, "Shape *list[2] = { new Circle(2), new Rectangle(3, 4) };", 11.5, "middle", INK, "bold", True)
    for i, (n, c) in enumerate((("list[0]", "Circle"), ("list[1]", "Rectangle"))):
        x = 100 + i * 250
        s.box(x - 20, 254, 130, 28, n + "->area()", F_AMB, AMB, 10.5, True); s.line(x + 45, 282, x + 45, 302, GREEN, 2.2, arrow=True); s.box(x - 10, 304, 110, 26, c + "::area", F_GREEN, GREEN, 11, True)
    s.text(310, 330, "", 1)
    return s.render()


def build():
    fns = (inheritance_types, derived_layout, inherit_access, multiple_layout, multilevel_chain, hier_tree, diamond_problem, diamond_virtual,
           inherit_ctor_order, overload_resolution, operator_translate, static_vs_dynamic, vtable_diagram, object_slicing, virtual_dtor, abstract_classes)
    return {f.__name__: f() for f in fns}
