from svgkit import *


def prog_structure():
    s = Svg("prog_structure", 620, 400, "A C program drawn as coloured bands: comments, preprocessor, globals, main with declarations and statements, then user-defined functions")
    rows = [
        ("/* Area of a circle */", F_GREY, GREY, ""),
        ("#include <stdio.h>", F_ACC, ACC, ""),
        ("#define PI 3.14159", F_ACC, ACC, ""),
        ("float area(float r);", F_PUR, PUR, "prototype"),
        ("int main(void) {", F_BLUE, BLUE, ""),
        ("    float r = 2.0;", F_GREEN, GREEN, "declaration"),
        ("    printf(\"%.2f\", area(r));", F_AMB, AMB, "statement"),
        ("    return 0;", F_AMB, AMB, "statement"),
        ("}", F_BLUE, BLUE, ""),
        ("float area(float r) { return PI*r*r; }", F_PUR, PUR, ""),
    ]
    y0, h = 16, 36
    for i, (code, f, st, tag) in enumerate(rows):
        y = y0 + i * h
        s.rect(14, y, 360, h - 3, f, st, 4)
        s.text(24, y + 22, code, 13, "start", mono=True)
        if tag:
            s.text(366, y + 21, tag, 11, "end", GREY, italic=True)
    def brace(r1, r2, label, color, sub=""):
        ya, yb = y0 + r1 * h + 2, y0 + (r2 + 1) * h - 5
        s.path(f"M384,{ya} L392,{ya} L392,{yb} L384,{yb}", color, 2)
        ym = (ya + yb) / 2
        s.text(402, ym - (6 if sub else -4), label, 13, "start", color, "bold")
        if sub:
            s.text(402, ym + 10, sub, 11.5, "start", GREY)
    brace(0, 0, "1  Documentation", GREY)
    brace(1, 2, "2  Preprocessor", ACC, "runs before compiling")
    brace(3, 3, "3  Global declarations", PUR, "visible to every function")
    brace(4, 8, "4  main()", BLUE, "execution always starts here;\nreturn 0 tells the OS 'success'")
    brace(9, 9, "5  User-defined function", PUR, "defined after main")
    return s.render()


def pipeline():
    s = Svg("pipeline", 640, 270, "C build pipeline: hello.c is preprocessed, compiled to assembly, assembled to an object file and linked with libraries into an executable")
    names = ["hello.c", "hello.i", "hello.s", "hello.o", "a.out"]
    sub = ["source", "expanded source", "assembly", "object code", "executable"]
    for i, (n, d) in enumerate(zip(names, sub)):
        x = 10 + i * 127
        s.rect(x, 80, 92, 46, F_GREY if i < 4 else F_GREEN, GREY if i < 4 else GREEN, 6)
        s.text(x + 46, 100, n, 13, "middle", mono=True, weight="bold")
        s.text(x + 46, 117, d, 10.5, "middle", GREY)
        if i < 4:
            s.line(x + 94, 103, x + 125, 103, INK, 2, arrow=True)
    steps = [("Preprocessor", "expands #include and\n#define; removes\ncomments"),
             ("Compiler", "checks syntax and types;\nproduces assembly\n(errors appear here)"),
             ("Assembler", "turns assembly into\nmachine code in a\n.o object file"),
             ("Linker", "joins .o files with\nlibrary code (printf)\ninto one program")]
    cols = [ACC, BLUE, GREEN, PUR]; fills = [F_ACC, F_BLUE, F_GREEN, F_PUR]
    for i, (t, d) in enumerate(steps):
        cx = 119.5 + i * 127
        s.rect(cx - 61, 150, 122, 82, fills[i], cols[i], 6)
        s.text(cx, 168, t, 13, "middle", cols[i], "bold")
        s.text(cx, 184, d, 10.5, "middle", INK)
        s.line(cx, 148, cx, 108, cols[i], 1.4, dash="4 3", arrow=True)
    s.rect(440, 10, 150, 32, F_AMB, AMB, 6)
    s.text(515, 31, "libc  (printf, scanf, ...)", 11.5, "middle")
    s.line(515, 42, 515, 98, AMB, 1.6, arrow=True)
    s.text(320, 258, "Run it:  ./a.out  -  the CPU executes the machine code directly.", 12.5, "middle", GREY)
    return s.render()


def compiler_vs_interp():
    s = Svg("compiler_vs_interp", 620, 330, "Side by side: a compiler translates the whole program once then runs the machine code; an interpreter translates and runs one line at a time")
    s.text(155, 24, "Compiler (C, C++)", 15, "middle", BLUE, "bold")
    s.text(465, 24, "Interpreter (Python, JavaScript)", 15, "middle", PUR, "bold")
    s.box(60, 40, 190, 44, "Source program\n(all lines)", F_GREY, GREY, 12.5)
    s.line(155, 84, 155, 108, INK, 2, arrow=True)
    s.box(60, 110, 190, 52, "Compiler\ntranslates EVERYTHING once", F_BLUE, BLUE, 12.5)
    s.line(155, 162, 155, 186, INK, 2, arrow=True)
    s.box(60, 188, 190, 44, "Machine-code file\n(a.out)", F_GREEN, GREEN, 12.5)
    s.line(155, 232, 155, 254, INK, 2, arrow=True)
    s.oval(155, 270, 120, 28, F_ACC, ACC)
    s.text(155, 275, "run (fast)", 12.5)
    for i in range(3):
        y = 40 + i * 44
        s.box(330, y, 80, 34, f"line {i + 1}", F_GREY, GREY, 12.5, True)
        s.line(410, y + 17, 452, 66 + (i - 1) * 8 + 8, PUR, 1.6, arrow=True)
    s.rect(454, 40, 140, 120, F_PUR, PUR, 6)
    s.text(524, 66, "Interpreter", 13, "middle", PUR, "bold")
    s.text(524, 86, "translate line N\nrun it now\nthen go to line N+1", 11.5, "middle")
    s.line(524, 160, 524, 190, PUR, 2, arrow=True)
    s.box(430, 192, 188, 40, "output appears\nas lines execute", F_GREEN, GREEN, 12)
    s.text(155, 304, "all syntax errors reported BEFORE the program runs", 11.5, "middle", GREY, italic=True)
    s.text(465, 262, "a bad line 3 is noticed only when\nexecution reaches line 3", 11.5, "middle", RED, italic=True)
    s.text(465, 304, "no separate build step; slower at run time", 11.5, "middle", GREY, italic=True)
    s.line(310, 36, 310, 316, "#cfc8b8", 1, dash="5 4")
    return s.render()


def variable_box():
    s = Svg("variable_box", 620, 250, "Memory drawn as boxes: the int variable age occupies four bytes at address 1000 and the char variable grade one byte at address 1004")
    s.text(14, 22, "int age = 21;      char grade = 'A';", 14, "start", mono=True, weight="bold")
    s.text(156, 66, "age", 14, "middle", ACC, "bold", mono=True)
    s.text(276, 66, "grade", 14, "middle", BLUE, "bold", mono=True)
    s.line(156, 70, 156, 84, ACC, 1.6, arrow=True)
    s.line(276, 70, 276, 84, BLUE, 1.6, arrow=True)
    s.rect(60, 86, 192, 52, F_ACC, ACC, 0, 2)
    for x in (108, 156, 204):
        s.line(x, 86, x, 138, ACC, 1, dash="3 3")
    s.text(156, 120, "21", 22, "middle", INK, "bold", True)
    s.rect(252, 86, 48, 52, F_BLUE, BLUE, 0, 2)
    s.text(276, 120, "'A'", 16, "middle", INK, "bold", True)
    s.text(60, 156, "1000", 11.5, "start", GREY, mono=True)
    s.text(252, 156, "1004", 11.5, "start", GREY, mono=True)
    s.path("M60,176 L60,182 L252,182 L252,176", ACC, 1.6)
    s.text(156, 200, "int: 4 bytes", 12.5, "middle", ACC)
    s.path("M252,176 L252,182 L300,182 L300,176", BLUE, 1.6)
    s.text(276, 200, "char: 1 byte", 12.5, "middle", BLUE)
    s.text(60, 232, "(addresses are illustrative; real ones are long hex numbers)", 11, "start", GREY, italic=True)
    items = [("name", "label used in code", ACC), ("value", "bits stored in the box", GREEN),
             ("address", "where the box sits: &age", PUR), ("type", "box size + how bits are read", BLUE)]
    for i, (k, v, c) in enumerate(items):
        y = 66 + i * 34
        s.rect(350, y, 14, 14, c, c, 3)
        s.text(372, y + 12, k, 13, "start", c, "bold")
        s.text(430, y + 12, v, 12.5, "start", INK)
    return s.render()


def type_sizes():
    s = Svg("type_sizes", 640, 330, "Byte-width bars for char, short, int, long, float and double with their typical ranges")
    s.text(14, 22, "type", 12, "start", GREY, "bold"); s.text(100, 22, "bytes in memory", 12, "start", GREY, "bold")
    s.text(372, 22, "typical range / precision", 12, "start", GREY, "bold")
    rows = [("char", 1, "-128 to 127  (or 0 to 255 unsigned)", True), ("short", 2, "-32,768 to 32,767", True),
            ("int", 4, "-2,147,483,648 to 2,147,483,647", True), ("long", 8, "about +-9.2 x 10^18  (4 bytes on Windows)", True),
            ("float", 4, "about 6-7 digits, up to 3.4 x 10^38", False), ("double", 8, "about 15-16 digits, up to 1.8 x 10^308", False)]
    for i, (n, b, r, isint) in enumerate(rows):
        y = 34 + i * 42
        s.text(14, y + 23, n, 14, "start", INK, "bold", True)
        c, f = (BLUE, F_BLUE) if isint else (GREEN, F_GREEN)
        for k in range(b):
            s.rect(100 + k * 28, y + 4, 28, 30, f, c, 0, 1.5)
        s.text(100 + b * 28 + 8, y + 24, f"{b}", 12, "start", GREY)
        s.text(372, y + 24, r, 12, "start", INK)
    s.text(14, 306, "Sizes shown are typical for 64-bit Linux/macOS. C only guarantees sizeof(char) == 1 and minimum ranges;\nuse sizeof(type) to find the real size on your machine.", 11.5, "start", GREY, italic=True)
    return s.render()


def bitwise():
    s = Svg("bitwise", 620, 380, "Bit patterns of 12 and 10 and the results of AND, OR, XOR, NOT, left shift and right shift")
    rows = [("a = 12", "01100", "12", None), ("b = 10", "01010", "10", None),
            ("a & b", "01000", "8", "1 only where BOTH are 1"), ("a | b", "01110", "14", "1 where EITHER is 1"),
            ("a ^ b", "00110", "6", "1 where they DIFFER"), ("~a", "10011", "-13", "flip every bit (low 5 shown)"),
            ("a << 1", "11000", "24", "shift left = x 2"), ("a >> 1", "00110", "6", "shift right = / 2")]
    s.text(14, 22, "5-bit view", 12, "start", GREY, "bold"); s.text(330, 22, "decimal", 12, "start", GREY, "bold")
    for i, (lab, bits, dec, note) in enumerate(rows):
        y = 34 + i * 40
        s.text(14, y + 23, lab, 14, "start", INK, "bold", True)
        for k, b in enumerate(bits):
            on = b == "1"
            s.box(110 + k * 38, y + 2, 38, 32, b, F_ACC if on else PAPER, ACC if on else GREY, 15, True, "bold" if on else "normal", rx=0)
        s.text(340, y + 23, dec, 14, "start", INK, "bold", True)
        if note:
            s.text(400, y + 23, note, 11.5, "start", GREY, italic=True)
        if i == 1:
            s.line(14, y + 38, 600, y + 38, "#cfc8b8", 1, dash="4 3")
    return s.render()


def precedence_tree():
    s = Svg("precedence_tree", 620, 370, "Three expression trees: a+b*c groups the multiplication first, a-b-c groups left to right, a=b=c groups right to left")
    def node(x, y, t, op=True):
        s.box(x - 17, y - 14, 34, 28, t, F_ACC if op else F_GREY, ACC if op else GREY, 15, True, "bold")
    def tree(x0, title, expr, root, kids, caption, nums):
        s.text(x0 + 100, 24, title, 13, "middle", INK, "bold")
        s.text(x0 + 100, 44, expr, 14, "middle", ACC, "bold", True)
        for (px, py, cx, cy) in kids["edges"]:
            s.line(x0 + px, py + 14, x0 + cx, cy - 14, GREY, 1.6)
        for (x, y, t, op) in kids["nodes"]:
            node(x0 + x, y, t, op)
        s.text(x0 + 100, 262, caption, 12, "middle", INK)
        s.text(x0 + 100, 306, nums, 11.5, "middle", GREY, italic=True)
    tree(0, "precedence", "a + b * c", "+", {
        "nodes": [(100, 90, "+", True), (45, 160, "a", False), (150, 160, "*", True), (115, 230, "b", False), (185, 230, "c", False)],
        "edges": [(100, 90, 45, 160), (100, 90, 150, 160), (150, 160, 115, 230), (150, 160, 185, 230)]},
        "* ranks higher\na + (b * c)", "a=2, b=3, c=4:\n2 + 12 = 14")
    tree(210, "left-to-right associativity", "a - b - c", "-", {
        "nodes": [(100, 90, "-", True), (50, 160, "-", True), (150, 160, "c", False), (20, 230, "a", False), (85, 230, "b", False)],
        "edges": [(100, 90, 50, 160), (100, 90, 150, 160), (50, 160, 20, 230), (50, 160, 85, 230)]},
        "same rank: left first\n(a - b) - c", "2 - 3 - 4:\n(-1) - 4 = -5")
    tree(410, "right-to-left associativity", "a = b = c", "=", {
        "nodes": [(100, 90, "=", True), (45, 160, "a", False), (150, 160, "=", True), (115, 230, "b", False), (185, 230, "c", False)],
        "edges": [(100, 90, 45, 160), (100, 90, 150, 160), (150, 160, 115, 230), (150, 160, 185, 230)]},
        "assignment: right first\na = (b = c)", "c = 4: b becomes 4,\nthen a becomes 4")
    s.text(310, 358, "The deeper an operator sits in the tree, the earlier it is evaluated.", 12.5, "middle", GREY, italic=True)
    return s.render()


def conversion_ladder():
    s = Svg("conversion_ladder", 620, 340, "Type promotion ladder from char/short up to long double, and three examples: 7/2, 7/2.0 and a cast")
    names = ["char\nshort", "int", "unsigned\nint", "long", "float", "double", "long\ndouble"]
    for i, n in enumerate(names):
        x = 5 + i * 90
        fl, c = (F_BLUE, BLUE) if i < 4 else (F_GREEN, GREEN)
        s.box(x, 34, 70, 46, n, fl, c, 12, True)
        if i < 6:
            s.line(x + 72, 57, x + 88, 57, INK, 2, arrow=True)
    s.text(310, 20, "rank rises  ->  the lower-ranked operand is promoted up to the higher rank", 12.5, "middle", GREY, italic=True)
    s.text(310, 102, "char and short are first promoted to int, then both operands are brought to the same type", 12, "middle", GREY)
    ex = [("7 / 2", ["int / int", "both already int", "integer division", "result: 3"], RED, F_RED, "fraction is thrown away"),
          ("7 / 2.0", ["int / double", "7 becomes 7.0", "real division", "result: 3.5"], GREEN, F_GREEN, "promotion saves the fraction"),
          ("(float)7 / 2", ["cast applies to 7 first", "7.0f / 2 -> 2 becomes 2.0f", "real division", "result: 3.5"], GREEN, F_GREEN, "but (float)(7/2) gives 3.0")]
    for i, (t, ls, c, f, foot) in enumerate(ex):
        x = 6 + i * 205
        s.rect(x, 120, 200, 190, f, c, 8, 1.8)
        s.text(x + 100, 148, t, 17, "middle", INK, "bold", True)
        for k, ln in enumerate(ls):
            s.text(x + 100, 178 + k * 26, ln, 12.5, "middle", INK, "bold" if k == 3 else "normal")
        s.text(x + 100, 296, foot, 11.5, "middle", GREY, italic=True)
    return s.render()


def printf_anatomy():
    s = Svg("printf_anatomy", 620, 310, "The format specifier %-8.2f split into percent, minus flag, width 8, precision .2 and type f, with the output it produces")
    chars = [("%", ACC), ("-", BLUE), ("8", GREEN), (".", PUR), ("2", PUR), ("f", AMB)]
    for i, (c, col) in enumerate(chars):
        s.text(60 + i * 40, 56, c, 40, "middle", col, "bold", True)
    legend = [("%", "start of a conversion specification", ACC), ("-", "flag: left-justify inside the field", BLUE),
              ("8", "minimum field width: pad to 8 characters", GREEN), (".2", "precision: 2 digits after the point", PUR),
              ("f", "conversion type: a floating-point number", AMB)]
    for i, (k, v, c) in enumerate(legend):
        y = 100 + i * 34
        s.rect(14, y, 34, 24, c, c, 4)
        s.text(31, y + 18, k, 14, "middle", PAPER, "bold", True)
        s.text(58, y + 18, v, 12.5, "start")
    s.text(330, 40, 'printf("[%-8.2f]", 3.14159);', 12, "start", INK, "bold", True)
    out1 = "[3.14    ]"
    for i, ch in enumerate(out1):
        s.box(330 + i * 26, 56, 26, 30, ch if ch != " " else "", F_AMB if ch not in "[]" else F_GREY, AMB if ch not in "[]" else GREY, 14, True, rx=0)
    s.text(330, 106, "left-justified: spaces added on the RIGHT", 11.5, "start", GREY, italic=True)
    s.text(330, 150, 'printf("[%8.2f]", 3.14159);', 12, "start", INK, "bold", True)
    out2 = "[    3.14]"
    for i, ch in enumerate(out2):
        s.box(330 + i * 26, 166, 26, 30, ch if ch != " " else "", F_AMB if ch not in "[]" else F_GREY, AMB if ch not in "[]" else GREY, 14, True, rx=0)
    s.text(330, 216, "no '-' flag: right-justified, spaces on the LEFT", 11.5, "start", GREY, italic=True)
    s.text(330, 262, "Without precision, %f prints 6 digits: 3.141590", 11.5, "start", GREY, italic=True)
    return s.render()


def scanf_buffer():
    s = Svg("scanf_buffer", 620, 350, "Input buffer after typing 25, Enter, A, Enter: scanf %d leaves the newline behind, %c then reads that newline, and a leading space in the format fixes it")
    cells = ["2", "5", "\\n", "A", "\\n"]
    CX, W = 230, 46
    def row(y, label, states, note, notec=GREY):
        s.text(10, y + 18, label, 12, "start", INK, "bold", True)
        for i, c in enumerate(cells):
            st = states[i]
            fill, stroke, tc, dash = {"new": (F_BLUE, BLUE, INK, None), "used": (F_GREY, "#c9c3b5", "#a9a392", None),
                                      "next": (F_AMB, AMB, INK, None), "bad": (F_RED, RED, INK, None),
                                      "skip": (PAPER, GREEN, GREEN, "4 3"), "good": (F_GREEN, GREEN, INK, None)}[st]
            s.rect(CX + i * W, y, W, 36, fill, stroke, 0, 2, dash)
            s.text(CX + i * W + W / 2, y + 23, c, 14, "middle", tc, "bold", True)
        s.text(CX, y + 56, note, 12, "start", notec)
    row(10, "keyboard", ["new"] * 5, "you typed:  25 <Enter> A <Enter>")
    row(90, 'scanf("%d",&n)', ["used", "used", "next", "new", "new"], "n = 25;  the newline is still waiting (amber)", AMB)
    row(170, 'scanf("%c",&ch)', ["used", "used", "bad", "new", "new"], "ch = '\\n'  and the real 'A' is never read", RED)
    row(250, 'scanf(" %c",&ch)', ["used", "used", "skip", "good", "next"], "space skips whitespace  ->  ch = 'A'", GREEN)
    s.line(CX + 2 * W + W / 2, 128, CX + 2 * W + W / 2, 108, AMB, 1.6, arrow=True)
    return s.render()


def build():
    return {f.__name__: f() for f in (prog_structure, pipeline, compiler_vs_interp, variable_box, type_sizes,
                                       bitwise, precedence_tree, conversion_ladder, printf_anatomy, scanf_buffer)}
