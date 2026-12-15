from svgkit import *
from diagrams_f import cls, up


def exc_flow():
    s = Svg("exc_flow", 620, 340, "Control flow of try and catch: statements run until one throws, the rest of the try block is skipped and control jumps to the matching catch; with no exception the catch block is skipped")
    s.text(14, 20, "try { ... }  catch (const runtime_error &e) { ... }", 12.5, "start", INK, "bold", True)
    s.rect(20, 36, 250, 232, F_BLUE, BLUE, 10, 2); s.text(32, 56, "try block", 12.5, "start", BLUE, "bold", True)
    items = [("statement 1", F_GREEN, GREEN, "runs"), ("statement 2", F_GREEN, GREEN, "runs"), ("throw ...;", F_RED, RED, "THROWN"), ("statement 3", "#ece8dd", "#b8b2a2", "skipped")]
    for i, (t, f, c, n) in enumerate(items):
        y = 70 + i * 48
        s.rect(36, y, 218, 36, f, c, 6, 2); s.text(46, y + 23, t, 11.5, "start", INK if c != "#b8b2a2" else GREY, mono=True); s.text(246, y + 23, n, 10.5, "end", c, "bold")
        if i < 3: s.line(145, y + 36, 145, y + 48, GREY, 1.6, arrow=True)
    s.rect(350, 70, 250, 100, F_AMB, AMB, 10, 2); s.text(362, 92, "catch (runtime_error &e)", 12, "start", AMB, "bold", True)
    s.text(362, 116, "type matches the thrown", 11.5, "start", INK); s.text(362, 134, "object: handler runs", 11.5, "start", INK); s.text(362, 152, "e.what() gives the message", 11.5, "start", INK)
    s.path("M254,166 C300,166 300,120 348,120", RED, 2.8, arrow=True); s.text(300, 150, "jump", 11.5, "middle", RED, "bold")
    s.rect(350, 210, 250, 58, F_GREY, GREY, 10, 2); s.text(475, 234, "code after the catch", 12.5, "middle", INK, "bold"); s.text(475, 254, "(execution resumes here)", 11, "middle", GREY, italic=True)
    s.line(475, 172, 475, 208, GREEN, 2.4, arrow=True)
    s.path("M254,52 L330,52 L330,238 L348,238", GREEN, 2, dash="5 3", arrow=True); s.text(334, 46, "no exception: catch is skipped", 10.5, "start", GREEN, italic=True)
    s.text(14, 296, "thrown object -> nearest matching catch -> handler runs -> flow resumes after it", 11.5, "start", INK, "bold")
    s.text(14, 316, "no handler anywhere up the call chain: std::terminate ends the program", 11.5, "start", RED, italic=True)
    return s.render()


def stack_unwinding():
    s = Svg("stack_unwinding", 620, 350, "Stack unwinding: an exception thrown in inner() pops the frames of inner and outer, running their destructors, until main's catch handles it")
    frames = [("inner()", "Guard g(\"inner\"); throw ...", F_RED, RED, 50, "1  throw happens here"), ("outer()", "Guard g(\"outer\"); inner();", F_AMB, AMB, 130, ""), ("main()", "try { outer(); } catch (...) { }", F_GREEN, GREEN, 210, "")]
    s.text(150, 22, "call stack (top = newest)", 12, "middle", GREY, "bold")
    for n, c, f, col, y, note in frames:
        s.rect(20, y, 260, 62, f, col, 8, 2); s.text(34, y + 24, n, 13, "start", INK, "bold", True); s.text(34, y + 46, c, 10.5, "start", GREY, mono=True)
    steps = [(70, "1", "throw in inner(): no handler here", RED), (118, "2", "inner popped: ~Guard(\"inner\") runs", AMB),
             (166, "3", "outer: no handler, popped: ~Guard(\"outer\")", AMB), (214, "4", "main's catch matches: handler runs", GREEN)]
    for y, n, t, c in steps:
        s.rect(310, y, 24, 24, c, c, 12); s.text(322, y + 17, n, 12, "middle", PAPER, "bold"); s.text(344, y + 17, t, 11.5, "start", INK)
    s.path("M284,80 L300,80 L300,236 L284,236", RED, 2.4, arrow=True)
    s.text(14, 300, "output order:  acquire outer, acquire inner, release inner, release outer, caught", 11.5, "start", INK, "bold", True)
    s.text(14, 322, "destructors run automatically on the way: wrap resources in classes (RAII)", 11.5, "start", GREY, italic=True)
    return s.render()


def exc_hierarchy():
    s = Svg("exc_hierarchy", 620, 350, "Standard exception hierarchy: exception at the root, logic_error and runtime_error families, plus bad_alloc and bad_cast, with the library functions that throw them")
    cls(s, 250, 12, 120, 30, "exception", F_PUR, PUR)
    cols = [("logic_error", 10, F_BLUE, BLUE, [("invalid_argument", "stoi(\"abc\")"), ("out_of_range", "vector::at, substr"), ("length_error", "string too long")]),
            ("runtime_error", 215, F_AMB, AMB, [("overflow_error", "arithmetic overflow"), ("range_error", "result out of range"), ("underflow_error", "arithmetic underflow")]),
            ("bad_alloc", 420, F_GREEN, GREEN, []), ]
    for n, x, f, c, kids in cols:
        cls(s, x, 84, 190, 30, n, f, c); s.line(x + 95, 84, 310, 44, GREY, 1.8, arrow=True)
        for i, (k, note) in enumerate(kids):
            y = 130 + i * 56
            s.rect(x + 20, y, 170, 46, f, c, 6, 1.6); s.text(x + 30, y + 20, k, 11, "start", INK, "bold", True); s.text(x + 30, y + 36, note, 9.5, "start", GREY, italic=True)
            s.line(x + 10, y + 23, x + 20, y + 23, c, 1.6)
        if kids: s.line(x + 10, 116, x + 10, 130 + (len(kids) - 1) * 56 + 23, c, 1.6)
    s.text(430, 142, "thrown by new when", 11, "start", GREY, italic=True); s.text(430, 158, "memory runs out", 11, "start", GREY, italic=True)
    s.text(430, 196, "bad_cast (also under exception):", 11, "start", GREY, italic=True); s.text(430, 212, "dynamic_cast to a wrong", 11, "start", GREY, italic=True); s.text(430, 228, "reference type", 11, "start", GREY, italic=True)
    s.rect(14, 308, 592, 32, F_GREY, GREY, 6)
    s.text(24, 328, "catch (const exception &e) catches ALL of these; e.what() returns the message text.", 11, "start", INK, "bold")
    return s.render()


def custom_exception_tree():
    s = Svg("custom_exception_tree", 620, 320, "Custom exception classes InvalidAgeException, LowIncomeException and LoanLimitExceeded derive from LoanException which derives from std::exception; catch handlers must go from most specific to most general")
    cls(s, 235, 12, 150, 30, "std::exception", F_PUR, PUR); cls(s, 220, 80, 180, 30, "LoanException", F_BLUE, BLUE); s.line(310, 80, 310, 44, GREY, 1.8, arrow=True)
    kids = [("InvalidAgeException", 14), ("LowIncomeException", 214), ("LoanLimitExceeded", 414)]
    for n, x in kids:
        cls(s, x, 150, 192, 30, n, F_GREEN, GREEN, 11.5); s.line(x + 96, 150, 310, 112, GREY, 1.8, arrow=True)
    s.text(414 + 96, 200, "+ extra data: allowed limit", 10.5, "middle", GREY, italic=True)
    s.text(14, 236, "catch order matters: the FIRST matching handler wins", 12.5, "start", INK, "bold")
    order = [("1", "catch (const LoanLimitExceeded &e)", "most specific: can use e.getAllowed()", GREEN), ("2", "catch (const LoanException &e)", "any other loan problem", AMB), ("3", "catch (const exception &e)", "anything standard (most general)", RED)]
    for i, (n, c, d, col) in enumerate(order):
        y = 246 + i * 24
        s.rect(14, y, 20, 18, col, col, 4); s.text(24, y + 14, n, 11, "middle", PAPER, "bold"); s.text(42, y + 14, c, 11, "start", INK, mono=True); s.text(330, y + 14, d, 10.5, "start", GREY, italic=True)
    return s.render()


def rethrow_layers():
    s = Svg("rethrow_layers", 620, 340, "Layered error handling: parseQty detects and throws ParseError, loadLine catches it, logs and rethrows with throw;, and process finally decides what to do")
    layers = [("process()", "top: decide what to do", "catch (const DataError &e) -> reject line", F_GREEN, GREEN, 20),
              ("loadLine()", "middle: add context, pass it on", "catch (ParseError &e) { log; throw; }", F_AMB, AMB, 124),
              ("parseQty()", "bottom: detect the problem", "throw ParseError(\"bad quantity\")", F_RED, RED, 228)]
    for n, role, code, f, c, y in layers:
        s.rect(20, y, 330, 80, f, c, 8, 2); s.text(34, y + 24, n, 13.5, "start", INK, "bold", True); s.text(34, y + 44, role, 11.5, "start", c, "bold"); s.text(34, y + 64, code, 10.5, "start", GREY, mono=True)
    s.line(185, 228, 185, 206, RED, 3, arrow=True); s.text(196, 222, "throw", 11.5, "start", RED, "bold", True)
    s.line(185, 124, 185, 102, AMB, 3, arrow=True); s.text(196, 118, "throw;  (same object)", 11.5, "start", AMB, "bold", True)
    s.rect(380, 30, 230, 118, F_GREEN, GREEN, 8, 2); s.text(392, 52, "throw;", 14, "start", GREEN, "bold", True)
    s.text(392, 74, "rethrows the ORIGINAL object,", 11.5, "start", INK); s.text(392, 92, "keeping its real type", 11.5, "start", INK); s.text(392, 110, "(ParseError stays ParseError).", 11.5, "start", INK); s.text(392, 132, "Use it in a catch block.", 11, "start", GREY, italic=True)
    s.rect(380, 166, 230, 118, F_RED, RED, 8, 2); s.text(392, 188, "throw e;", 14, "start", RED, "bold", True)
    s.text(392, 210, "throws a COPY of e as the", 11.5, "start", INK); s.text(392, 228, "catch parameter's type:", 11.5, "start", INK); s.text(392, 246, "a ParseError caught as DataError", 11.5, "start", INK); s.text(392, 264, "is SLICED to a DataError.", 11.5, "start", RED, "bold")
    s.text(14, 326, "Each layer handles what it can and passes on the rest: low levels report, high levels decide.", 11.5, "start", INK, "bold")
    return s.render()


def template_instantiation():
    s = Svg("template_instantiation", 620, 330, "One function template maxOf is instantiated by the compiler into separate functions for int, double and string according to the calls")
    s.rect(180, 14, 260, 64, F_PUR, PUR, 8, 2.5); s.text(310, 36, "template <typename T>", 12.5, "middle", PUR, "bold", True); s.text(310, 58, "T maxOf(T a, T b) { ... }", 12, "middle", INK, mono=True)
    calls = [("maxOf(3, 7)", "T = int", "int maxOf(int, int)", 14), ("maxOf(2.5, 1.5)", "T = double", "double maxOf(double, double)", 214), ("maxOf(s1, s2)", "T = string", "string maxOf(string, string)", 414)]
    for c, t, g, x in calls:
        s.rect(x, 130, 192, 34, F_GREY, GREY, 6); s.text(x + 96, 152, c, 12, "middle", INK, "bold", True)
        s.line(310, 80, x + 96, 128, PUR, 1.8, dash="5 3", arrow=True); s.text(x + 96, 118, t, 10.5, "middle", PUR, "bold", True)
        s.line(x + 96, 164, x + 96, 192, GREEN, 2.2, arrow=True)
        s.rect(x, 194, 192, 54, F_GREEN, GREEN, 6, 2); s.text(x + 96, 216, "generated:", 10, "middle", GREEN, "bold"); s.text(x + 96, 236, g, 9.5, "middle", INK, mono=True)
    s.text(310, 280, "The compiler writes each version at compile time: no run-time cost, one set of machine code per type used.", 11.5, "middle", INK, "bold")
    s.text(310, 302, "maxOf(3, 4.5) fails: T cannot be both int and double (write maxOf<double>(3, 4.5)).", 11.5, "middle", RED, italic=True)
    return s.render()


def class_template():
    s = Svg("class_template", 620, 330, "A class template Stack<T> is a blueprint for classes; Stack<int> and Stack<string> are separate unrelated types with their own data")
    s.rect(160, 14, 300, 84, F_PUR, PUR, 8, 2.5); s.text(310, 36, "template <typename T> class Stack", 12, "middle", PUR, "bold", True)
    s.text(310, 60, "T *data;   int n;", 12, "middle", INK, mono=True); s.text(310, 80, "void push(const T &);  T pop();", 11.5, "middle", INK, mono=True)
    for n, T, x, fill, c, ex in (("Stack<int>", "int", 30, F_BLUE, BLUE, "[ 5 | 4 | 3 ]"), ("Stack<string>", "string", 330, F_GREEN, GREEN, "[ \"hello\" | \"world\" ]")):
        s.line(310, 100, x + 130, 146, PUR, 2, dash="5 3", arrow=True); s.text(x + 130, 134, "T = " + T, 11, "middle", PUR, "bold", True)
        s.rect(x, 148, 260, 100, fill, c, 8, 2); s.text(x + 130, 170, "class " + n, 12.5, "middle", c, "bold", True)
        s.text(x + 130, 194, "int n;", 11, "middle", INK, mono=True); s.text(x + 130, 212, T + " *data;", 11, "middle", INK, mono=True); s.text(x + 130, 234, ex, 11, "middle", GREY, mono=True)
    s.text(310, 274, "Stack<int> si;      Stack<string> ss;      // two unrelated classes", 11.5, "middle", INK, "bold", True)
    s.text(310, 296, "You cannot assign a Stack<int> to a Stack<string>: different types.", 11.5, "middle", RED, italic=True)
    s.text(310, 316, "Class templates always need the <type> written (or deduced since C++17 for constructors).", 11, "middle", GREY, italic=True)
    return s.render()


def type_params():
    s = Svg("type_params", 620, 330, "Template parameters: T is a type parameter and N a non-type parameter; each different combination, such as FixedArray<int,5> and FixedArray<int,6>, is a different class")
    s.text(14, 22, "template <typename T, int N, typename U = int>", 13.5, "start", INK, "bold", True)
    parts = [("typename T", "TYPE parameter", "any type (class T also works)", BLUE, F_BLUE, 14), ("int N", "NON-TYPE parameter", "a compile-time constant value", GREEN, F_GREEN, 214), ("U = int", "default argument", "used when the user gives none", AMB, F_AMB, 414)]
    for t, h, d, c, f, x in parts:
        s.rect(x, 40, 192, 74, f, c, 8, 2); s.text(x + 96, 62, t, 12.5, "middle", INK, "bold", True); s.text(x + 96, 82, h, 11.5, "middle", c, "bold"); s.text(x + 96, 100, d, 9.5, "middle", GREY)
    s.text(14, 150, "FixedArray<T, N>  instantiations (each one is its OWN class):", 12.5, "start", INK, "bold")
    inst = [("FixedArray<int, 5>", "T a[5]  ->  int a[5]", F_BLUE, BLUE), ("FixedArray<int, 6>", "int a[6]", F_GREEN, GREEN), ("FixedArray<double, 5>", "double a[5]", F_AMB, AMB)]
    for i, (n, d, f, c) in enumerate(inst):
        x = 14 + i * 200
        s.rect(x, 164, 186, 64, f, c, 8, 2); s.text(x + 93, 188, n, 11.5, "middle", INK, "bold", True); s.text(x + 93, 210, d, 11, "middle", GREY, mono=True)
    s.text(14, 256, "N must be known at compile time:  FixedArray<int, 5>  yes;   FixedArray<int, n>  (variable n)  no.", 11.5, "start", INK)
    s.text(14, 278, "T must support whatever the template does with it: sum() needs  +  and a default value  T().", 11.5, "start", INK)
    s.text(14, 300, "A missing operation is reported when you instantiate, not when you write the template.", 11.5, "start", RED, italic=True)
    return s.render()


def specialization():
    s = Svg("specialization", 620, 340, "The compiler chooses the most specialised matching template: maxOf for const char* uses a specialization, Printer<bool> a full specialization and Printer<int*> a partial one")
    s.text(155, 18, "function template", 13, "middle", PUR, "bold"); s.text(465, 18, "class template Printer<T>", 13, "middle", PUR, "bold")
    s.rect(20, 34, 270, 50, F_PUR, PUR, 8, 2); s.text(155, 56, "general:  template <typename T>", 11, "middle", INK, "bold", True); s.text(155, 74, "T maxOf(T a, T b) { return a > b ? a : b; }", 9.5, "middle", GREY, mono=True)
    s.rect(20, 104, 270, 50, F_GREEN, GREEN, 8, 2); s.text(155, 126, "specialization for const char *", 11, "middle", INK, "bold", True); s.text(155, 144, "template <> ... uses strcmp", 9.5, "middle", GREY, mono=True)
    s.box(20, 190, 120, 30, "maxOf(3, 9)", F_GREY, GREY, 11.5, True); s.line(80, 190, 100, 86, PUR, 2.2, arrow=True)
    s.box(160, 190, 140, 30, "maxOf(\"pear\",\"apple\")", F_GREY, GREY, 9.5, True); s.line(230, 190, 200, 156, GREEN, 2.2, arrow=True)
    s.text(155, 244, "without the specialization the second call would", 11, "middle", RED, italic=True); s.text(155, 260, "compare two ADDRESSES, not the text", 11, "middle", RED, italic=True)
    rows = [("Printer<int> p;", "general template", F_PUR, PUR), ("Printer<bool> p;", "full: template <> class Printer<bool>", F_GREEN, GREEN), ("Printer<int *> p;", "partial: class Printer<T *>", F_AMB, AMB)]
    for i, (a, b, f, c) in enumerate(rows):
        y = 34 + i * 72
        s.rect(330, y, 280, 62, f, c, 8, 2); s.text(342, y + 24, a, 12.5, "start", INK, "bold", True); s.text(342, y + 46, b, 9.5, "start", GREY)
    s.text(470, 270, "most specialised match wins", 12, "middle", INK, "bold")
    s.rect(14, 288, 592, 40, F_GREY, GREY, 6); s.text(24, 306, "Full specialization: all parameters fixed.  Partial (classes only): a pattern such as T *.  For functions,", 10.5, "start", INK); s.text(24, 321, "plain overloading is usually preferred: maxOf(const char *, const char *) as an ordinary function.", 10.5, "start", INK)
    return s.render()


def stl_overview():
    s = Svg("stl_overview", 620, 330, "The STL has three parts: containers that hold data, iterators that walk through them, and algorithms that work on iterator ranges, so every algorithm works with every suitable container")
    cols = [("Containers", "hold the data", ["vector", "list", "set", "map"], F_BLUE, BLUE, 14, "vector list set map"), ("Iterators", "the glue", ["begin()", "end()", "++it  *it", "it->member"], F_AMB, AMB, 224, "(built into each container)"),
            ("Algorithms", "do the work", ["sort", "find", "count_if", "accumulate"], F_GREEN, GREEN, 434, "algorithm  numeric")]
    for t, sub, items, f, c, x, hdr in cols:
        s.rect(x, 14, 172, 210, f, c, 10, 2.5); s.text(x + 86, 40, t, 15, "middle", c, "bold"); s.text(x + 86, 58, sub, 11.5, "middle", GREY, italic=True)
        for i, it in enumerate(items):
            s.box(x + 18, 72 + i * 36, 136, 28, it, PAPER, c, 12, True)
        s.text(x + 86, 242, hdr, 9.5, "middle", GREY, mono=True)
    s.line(188, 118, 222, 118, GREY, 2.4, arrow=True); s.line(222, 150, 188, 150, GREY, 2.4, arrow=True)
    s.line(398, 118, 432, 118, GREY, 2.4, arrow=True); s.line(432, 150, 398, 150, GREY, 2.4, arrow=True)
    s.text(310, 276, "sort(v.begin(), v.end());   find(l.begin(), l.end(), 7);", 11, "middle", INK, "bold", True)
    s.text(310, 298, "An algorithm only needs a range [first, last): it does not care which container supplies it.", 11.5, "middle", INK)
    s.text(310, 318, "M containers + N algorithms need M + N pieces of code, not M x N, because iterators connect them.", 11.5, "middle", GREY, italic=True)
    return s.render()


def vector_layout():
    s = Svg("vector_layout", 620, 340, "A vector stores elements contiguously with size 5 and capacity 8; when full, push_back allocates a bigger buffer, copies the elements and frees the old one")
    s.text(14, 20, "vector<int> v;   size() = 5,  capacity() = 8", 12.5, "start", INK, "bold", True)
    for i in range(8):
        used = i < 5
        s.box(30 + i * 70, 44, 70, 38, str((i + 1) * 10) if used else "", F_BLUE if used else "#f4f1ea", BLUE if used else "#c9c3b5", 14, True, rx=0)
        s.text(65 + i * 70, 98, f"[{i}]", 10.5, "middle", GREY, mono=True)
    s.path("M32,108 L32,116 L378,116 L378,108", GREEN, 1.8); s.text(205, 134, "size = 5 (in use)", 11.5, "middle", GREEN, "bold")
    s.path("M382,108 L382,116 L588,116 L588,108", GREY, 1.8); s.text(485, 134, "spare room (capacity 8)", 11.5, "middle", GREY, italic=True)
    s.text(14, 168, "when size == capacity,  v.push_back(x):", 12.5, "start", RED, "bold")
    for i in range(4):
        s.box(30 + i * 70, 184, 70, 34, str((i + 1) * 10), F_BLUE, BLUE, 13, True, rx=0)
    s.text(14, 242, "1  allocate a new buffer (about 2x the capacity)", 11.5, "start", INK); s.text(14, 260, "2  copy / move every element across", 11.5, "start", INK); s.text(14, 278, "3  free the old buffer, add the new element", 11.5, "start", INK)
    for i in range(8):
        s.box(330 + i * 34, 196, 34, 30, str((i + 1) * 10) if i < 5 else "", F_GREEN if i < 5 else "#f4f1ea", GREEN if i < 5 else "#c9c3b5", 10, True, rx=0)
    s.line(312, 202, 328, 206, GREEN, 2, arrow=True) if False else None
    s.text(30, 232, "old buffer (full)", 10.5, "start", GREY, italic=True); s.text(330, 232, "new buffer (bigger)", 10.5, "start", GREY, italic=True)
    s.text(14, 310, "Amortised O(1) push_back, O(1) v[i], but old pointers/iterators are invalid after a reallocation.", 11.5, "start", GREY, italic=True)
    s.text(14, 328, "reserve(n) allocates once up front and avoids repeated reallocation.", 11.5, "start", GREY, italic=True)
    return s.render()


def list_nodes():
    s = Svg("list_nodes", 620, 320, "A list is a chain of nodes each with prev and next pointers; inserting 15 between 10 and 20 only changes four pointers and moves no elements")
    s.text(14, 20, "list<int>:  doubly linked nodes", 12.5, "start", INK, "bold")
    xs = [30, 230, 430]
    for x, v in zip(xs, (10, 20, 30)):
        s.rect(x, 40, 150, 44, F_BLUE, BLUE, 4, 2); s.line(x + 40, 40, x + 40, 84, BLUE, 1.2); s.line(x + 110, 40, x + 110, 84, BLUE, 1.2)
        s.text(x + 20, 67, "prev", 8.5, "middle", GREY); s.text(x + 75, 68, str(v), 15, "middle", INK, "bold", True); s.text(x + 130, 67, "next", 8.5, "middle", GREY)
    for x in xs[:2]:
        s.line(x + 130, 52, x + 200 + 20, 52, BLUE, 2, arrow=True); s.line(x + 200 + 20, 74, x + 130, 74, GREEN, 2, arrow=True) if False else None
    s.line(180, 52, 230, 52, BLUE, 2, arrow=True); s.line(230, 72, 180, 72, GREEN, 2, arrow=True); s.line(380, 52, 430, 52, BLUE, 2, arrow=True); s.line(430, 72, 380, 72, GREEN, 2, arrow=True)
    s.text(14, 126, "insert 15 before 20:   l.insert(it, 15)", 12.5, "start", INK, "bold")
    s.rect(30, 150, 150, 44, F_BLUE, BLUE, 4, 2); s.text(105, 178, "10", 15, "middle", INK, "bold", True)
    s.rect(230, 224, 150, 44, F_GREEN, GREEN, 4, 2); s.text(305, 252, "15  (new node)", 13, "middle", INK, "bold", True)
    s.rect(430, 150, 150, 44, F_BLUE, BLUE, 4, 2); s.text(505, 178, "20", 15, "middle", INK, "bold", True)
    s.line(180, 166, 428, 166, "#cfc8b8", 1.2, dash="4 3")
    s.line(150, 196, 250, 224, GREEN, 2.4, arrow=True); s.text(160, 222, "10.next", 10.5, "start", GREEN, "bold", True)
    s.line(250, 270, 120, 198, GREEN, 2.4, arrow=True) if False else None
    s.line(360, 226, 470, 196, GREEN, 2.4, arrow=True); s.text(430, 226, "15.next", 10.5, "start", GREEN, "bold", True)
    s.text(14, 294, "4 pointer updates (10.next, 15.prev, 15.next, 20.prev). Nothing is shifted or copied,", 11.5, "start", INK)
    s.text(14, 312, "and existing iterators to 10 and 20 stay valid. But there is no l[i]: reaching the k-th node takes k steps.", 11.5, "start", INK)
    return s.render()


def set_tree():
    s = Svg("set_tree", 620, 330, "A set stores unique elements in a balanced binary search tree, so an in-order walk gives them sorted; inserting a duplicate is rejected")
    s.text(14, 20, "set<int> s = {50, 20, 40, 20, 10};", 12.5, "start", INK, "bold", True)
    def node(x, y, v, f=F_BLUE, c=BLUE):
        s.oval(x, y, 54, 32, f, c, 2); s.text(x, y + 5, str(v), 14, "middle", INK, "bold", True)
    node(300, 56, 40); node(200, 114, 20); node(400, 114, 50); node(140, 172, 10)
    for a, b in (((300, 72), (200, 98)), ((300, 72), (400, 98)), ((200, 130), (140, 156))):
        s.line(a[0], a[1], b[0], b[1], GREY, 1.8)
    s.text(500, 56, "smaller to the left,", 11.5, "start", GREY, italic=True); s.text(500, 72, "larger to the right", 11.5, "start", GREY, italic=True)
    s.text(14, 222, "in-order walk (left, node, right) = sorted order:", 12.5, "start", INK, "bold")
    for i, v in enumerate([10, 20, 40, 50]):
        s.box(30 + i * 60, 236, 60, 34, str(v), F_GREEN, GREEN, 14, True, rx=0)
    s.rect(290, 234, 316, 70, F_AMB, AMB, 8, 2)
    s.text(302, 254, "s.insert(40) -> pair<it, false>", 11.5, "start", INK, mono=True); s.text(302, 274, "the duplicate is NOT added", 11.5, "start", AMB, "bold"); s.text(302, 294, "find / insert / erase: O(log n)", 11, "start", GREY, italic=True)
    s.text(14, 322, "Elements are const: you cannot change a stored value in place (erase and insert instead).", 11, "start", GREY, italic=True)
    return s.render()


def map_pairs():
    s = Svg("map_pairs", 620, 330, "A map stores key-value pairs sorted by key; an iterator points to a pair whose first is the key and second is the value; operator[] inserts a default value for a missing key")
    s.text(14, 20, "map<string, int> marks;", 12.5, "start", INK, "bold", True)
    s.rect(14, 36, 8, 8, PAPER, PAPER)
    s.text(110, 56, "key (first)", 11.5, "middle", BLUE, "bold"); s.text(250, 56, "value (second)", 11.5, "middle", GREEN, "bold")
    rows = [("\"Asha\"", 90), ("\"Meena\"", 91), ("\"Ravi\"", 72)]
    for i, (k, v) in enumerate(rows):
        y = 64 + i * 44
        s.box(30, y, 160, 38, k, F_BLUE, BLUE, 13, True, rx=0); s.box(190, y, 120, 38, str(v), F_GREEN, GREEN, 14, True, rx=0)
    s.text(40, 214, "sorted by key (alphabetical), keys unique", 11.5, "start", GREY, italic=True)
    s.line(340, 150, 316, 150, AMB, 2.6, arrow=True); s.box(344, 134, 80, 32, "it", F_AMB, AMB, 13, True)
    s.text(440, 146, "it->first   = \"Meena\"", 11.5, "start", INK, mono=True); s.text(440, 166, "it->second  = 91", 11.5, "start", INK, mono=True)
    s.rect(340, 64, 266, 56, F_GREY, GREY, 8); s.text(352, 84, "each element is a", 11.5, "start", INK); s.text(352, 102, "pair<const string, int>", 11.5, "start", INK, "bold", True)
    s.rect(14, 232, 592, 86, F_AMB, AMB, 8, 2)
    s.text(26, 254, "marks[\"Kiran\"]   ->  key missing: INSERTS (\"Kiran\", 0), returns a ref to 0", 11.5, "start", INK, mono=True)
    s.text(26, 276, "marks.at(\"Zed\")   ->  key missing: throws out_of_range (no insertion)", 11.5, "start", INK, mono=True)
    s.text(26, 298, "marks.find(\"Zed\") ->  key missing: returns marks.end()  (safe test; no change)", 11.5, "start", INK, mono=True)
    return s.render()


def iterator_range():
    s = Svg("iterator_range", 620, 320, "Iterator range [begin, end): begin points to the first element and end to one past the last; rbegin and rend walk the same elements backwards")
    s.text(14, 20, "vector<int> v = {10, 20, 30, 40};", 12.5, "start", INK, "bold", True)
    for i, v in enumerate([10, 20, 30, 40]):
        s.box(60 + i * 100, 80, 100, 44, str(v), F_BLUE, BLUE, 16, True, "bold", rx=0)
    s.rect(460, 80, 100, 44, "#f4f1ea", "#c9c3b5", 0, 1.5, "5 3"); s.text(510, 108, "(no element)", 10.5, "middle", GREY, italic=True)
    s.line(110, 62, 110, 78, GREEN, 2.6, arrow=True); s.text(110, 52, "v.begin()", 11.5, "middle", GREEN, "bold", True)
    s.line(510, 62, 510, 78, RED, 2.6, arrow=True); s.text(510, 52, "v.end()", 11.5, "middle", RED, "bold", True); s.text(510, 36, "one PAST the last", 10, "middle", RED, italic=True)
    s.text(130, 144, "*it = element;   ++it moves right;   *v.end() is invalid", 11, "start", GREY, italic=True)
    s.line(410, 214, 410, 128, PUR, 2.6, arrow=True) if False else None
    s.line(410, 204, 410, 128, PUR, 2.6, arrow=True); s.text(410, 222, "v.rbegin()", 11.5, "middle", PUR, "bold", True)
    s.line(60, 204, 60, 128, PUR, 2.2, dash="4 3", arrow=True); s.text(60, 222, "v.rend()", 11.5, "middle", PUR, "bold", True)
    s.text(235, 200, "reverse iterators: ++ moves LEFT", 11, "middle", PUR, italic=True)
    s.rect(14, 246, 592, 62, F_GREY, GREY, 8)
    s.text(24, 266, "for (auto it = v.begin(); it != v.end(); ++it)  cout << *it;", 11.5, "start", INK, "bold", True)
    s.text(24, 286, "use != (works for every container); the half-open range [begin, end) makes an empty container begin() == end().", 10.5, "start", INK)
    s.text(24, 302, "", 1)
    return s.render()


def algo_examples():
    s = Svg("algo_examples", 620, 360, "Effect of common STL algorithms on small arrays: sort, reverse, transform, remove_if with erase, accumulate and count_if")
    rows = [("sort(b, e)", [5, 3, 8, 1], [1, 3, 5, 8], "ascending order"), ("reverse(b, e)", [1, 3, 5, 8], [8, 5, 3, 1], "flip the range"),
            ("transform(.., x*x)", [1, 2, 3], [1, 4, 9], "apply a function to each"), ("erase(remove_if(x>30))", [25, 40, 9, 50], [25, 9], "drop matching, keep order"),
            ("accumulate(b, e, 0)", [1, 2, 3, 4], [10], "sum"), ("count_if(.., even)", [1, 2, 3, 4], [2], "how many match")]
    for i, (n, a, b, note) in enumerate(rows):
        y = 12 + i * 56
        s.text(14, y + 24, n, 10.5, "start", INK, "bold", True)
        for k, v in enumerate(a):
            s.box(170 + k * 34, y + 6, 34, 28, str(v), F_BLUE, BLUE, 11.5, True, rx=0)
        s.line(170 + len(a) * 34 + 6, y + 20, 170 + len(a) * 34 + 30, y + 20, GREY, 2, arrow=True)
        x0 = 170 + len(a) * 34 + 36
        for k, v in enumerate(b):
            s.box(x0 + k * 34, y + 6, 34, 28, str(v), F_GREEN, GREEN, 11.5, True, rx=0)
        s.text(490, y + 24, note, 9.5, "start", GREY, italic=True)
    s.text(14, 352, "Each works on a range [begin, end) of any suitable container; most take a lambda as the 'what to do' part.", 11, "start", INK, "bold")
    return s.render()


def build():
    fns = (exc_flow, stack_unwinding, exc_hierarchy, custom_exception_tree, rethrow_layers, template_instantiation, class_template,
           type_params, specialization, stl_overview, vector_layout, list_nodes, set_tree, map_pairs, iterator_range, algo_examples)
    return {f.__name__: f() for f in fns}
