from svgkit import *


def ptr_basics():
    s = Svg("ptr_basics", 620, 330, "Pointer p stores the address 1000 of variable x; dereferencing p reads or writes the value 42 stored there")
    s.text(14, 22, "int x = 42;     int *p = &x;", 14, "start", INK, "bold", True)
    s.text(135, 66, "x", 14, "middle", ACC, "bold", True)
    s.rect(60, 76, 150, 56, F_ACC, ACC, 0, 2); s.text(135, 112, "42", 22, "middle", INK, "bold", True)
    s.text(60, 150, "address 1000", 11.5, "start", GREY, mono=True)
    s.text(405, 66, "p", 14, "middle", BLUE, "bold", True)
    s.rect(330, 76, 150, 56, F_BLUE, BLUE, 0, 2); s.text(405, 112, "1000", 22, "middle", INK, "bold", True)
    s.text(330, 150, "address 2000", 11.5, "start", GREY, mono=True)
    s.path("M330,104 L212,104", PUR, 2.6, arrow=True); s.text(271, 96, "points to", 11.5, "middle", PUR, "bold")
    rows = [("&x", "1000", "address of x"), ("p", "1000", "the value stored in p (an address)"),
            ("*p", "42", "the value found AT that address"), ("*p = 7;", "x is 7", "writing through the pointer changes x")]
    for i, (e, v, d) in enumerate(rows):
        y = 178 + i * 34
        s.rect(14, y, 80, 26, F_AMB, AMB, 4); s.text(54, y + 18, e, 13, "middle", INK, "bold", True)
        s.text(106, y + 18, "=" if i < 3 else "->", 13, "start", GREY, "bold")
        s.text(128, y + 18, v, 13, "start", INK, "bold", True); s.text(220, y + 18, d, 12.5, "start", GREY)
    return s.render()


def ptr_arith():
    s = Svg("ptr_arith", 620, 300, "Pointer arithmetic on an int array: p+1 moves 4 bytes, p+2 moves 8 bytes, because the step is scaled by the element size")
    s.text(14, 22, "int a[4];   int *p = a;      p + i  =  address + i x sizeof(int)", 13, "start", INK, "bold", True)
    for i in range(4):
        x = 40 + i * 140
        s.box(x, 70, 140, 44, f"a[{i}]", F_BLUE, BLUE, 14, True, rx=0)
        s.text(x + 4, 62, str(1000 + 4 * i), 11.5, "start", GREY, mono=True)
        s.line(x + 70, 160, x + 70, 120, ACC, 2, arrow=True)
        s.text(x + 70, 178, "p" if i == 0 else f"p + {i}", 14, "middle", ACC, "bold", True)
        s.text(x + 70, 196, f"= {1000 + 4 * i}", 12, "middle", GREY, mono=True)
    s.text(110, 60, "", 1)
    s.rect(14, 222, 592, 64, F_AMB, AMB, 8)
    s.text(24, 244, "the step is scaled by the pointed-to type:", 12.5, "start", INK, "bold")
    s.text(24, 266, "char *  ->  +1 byte       int *  ->  +4 bytes       double *  ->  +8 bytes", 12.5, "start", INK, mono=True)
    return s.render()


def array_ptr():
    s = Svg("array_ptr", 620, 310, "Array a with five ints: a[i], *(a+i) and p[i] all name the same cell; the array name stands for the address of element 0")
    s.text(14, 22, "int a[5] = {10,20,30,40,50};   int *p = a;", 13, "start", INK, "bold", True)
    for i, v in enumerate([10, 20, 30, 40, 50]):
        x = 60 + i * 100
        s.box(x, 110, 100, 40, str(v), F_BLUE, BLUE, 16, True, "bold", rx=0)
        s.text(x + 50, 98, f"a[{i}]", 12.5, "middle", BLUE, "bold", True)
        s.text(x + 50, 178, f"*(a+{i})", 12.5, "middle", GREEN, "bold", True)
        s.text(x + 50, 198, f"p[{i}]", 12.5, "middle", PUR, "bold", True)
        s.text(x + 50, 218, f"&a[{i}] = a+{i}" if i else "&a[0] = a", 10.5, "middle", GREY, mono=True)
    s.line(30, 60, 58, 110, ACC, 2, arrow=True); s.text(34, 52, "a", 14, "start", ACC, "bold", True)
    s.rect(14, 240, 592, 56, F_AMB, AMB, 8)
    s.text(24, 262, "a[i] is defined as *(a + i).  a  decays to &a[0] in most expressions.", 12.5, "start", INK, "bold")
    s.text(24, 282, "But sizeof(a) = 20 (whole array) while sizeof(p) = 8 (just a pointer, on 64-bit).", 12.5, "start", INK)
    return s.render()


def func_ptr():
    s = Svg("func_ptr", 620, 320, "A function pointer holds the address of a function's code; calling through it runs that function; a table of pointers lets you pick by index")
    s.rect(14, 30, 250, 150, F_GREY, GREY, 8, 2); s.text(139, 50, "code (Text segment)", 12.5, "middle", GREY, "bold")
    s.box(30, 62, 218, 40, "int add(int a, int b)\n@ 0x4010", F_GREEN, GREEN, 11.5, True)
    s.box(30, 114, 218, 40, "int sub(int a, int b)\n@ 0x4040", F_PUR, PUR, 11.5, True)
    s.text(300, 50, "int (*op)(int, int);", 13, "start", INK, "bold", True)
    s.rect(300, 62, 170, 40, F_BLUE, BLUE, 0, 2); s.text(385, 88, "0x4010", 16, "middle", INK, "bold", True)
    s.text(478, 88, "op", 13, "start", BLUE, "bold", True)
    s.path("M300,82 L250,82", ACC, 2.6, arrow=True)
    s.text(300, 128, "op = add;      op(7, 3)  ->  10", 12.5, "start", INK, mono=True)
    s.text(300, 148, "op = sub;      op(7, 3)  ->  4", 12.5, "start", INK, mono=True)
    s.text(300, 168, "(*op)(7, 3) is the same call", 11.5, "start", GREY, italic=True)
    s.text(14, 208, "int (*ops[2])(int, int) = { add, sub };    ops[1](7, 3)  ->  4", 12.5, "start", INK, "bold", True)
    s.box(60, 224, 120, 34, "ops[0] = add", F_GREEN, GREEN, 12, True, rx=0)
    s.box(180, 224, 120, 34, "ops[1] = sub", F_PUR, PUR, 12, True, rx=0)
    s.text(60, 282, "the table is an ordinary array whose elements are function addresses", 11.5, "start", GREY, italic=True)
    s.text(14, 308, "Read the declaration inside out: op is a pointer (*op) to a function taking (int, int) and returning int.", 11.5, "start", GREY, italic=True)
    return s.render()


def heap_lifecycle():
    s = Svg("heap_lifecycle", 620, 340, "Three stages of heap memory: malloc gives a block reachable through p; free then NULL makes it safe; overwriting p leaks the block")
    def panel(x0, title, tc):
        s.text(x0 + 100, 18, title, 13, "middle", tc, "bold", True)
        s.rect(x0 + 6, 34, 188, 70, F_BLUE, BLUE, 6, 1.5); s.text(x0 + 14, 50, "stack", 10.5, "start", BLUE, "bold")
        s.rect(x0 + 6, 150, 188, 130, F_PUR, PUR, 6, 1.5); s.text(x0 + 14, 166, "heap", 10.5, "start", PUR, "bold")
    panel(0, "1  p = malloc(12)", GREEN); panel(210, "2  free(p); p = NULL;", BLUE); panel(420, "3  leak", RED)
    # panel 1
    s.box(30, 60, 70, 34, "p", F_BLUE, BLUE, 13, True)
    s.box(40, 190, 120, 40, "3 ints", F_GREEN, GREEN, 13, True)
    s.path("M65,94 L65,190", GREEN, 2.4, arrow=True)
    s.text(100, 258, "reachable and usable", 11, "middle", GREEN, italic=True)
    # panel 2
    s.box(240, 60, 70, 34, "NULL", F_GREY, GREY, 12, True)
    s.rect(250, 190, 120, 40, "#f4f1ea", GREY, 0, 1.5, "5 3"); s.text(310, 215, "returned to heap", 11.5, "middle", GREY, italic=True)
    s.text(310, 258, "p cannot reach freed memory", 11, "middle", BLUE, italic=True)
    # panel 3
    s.box(450, 60, 70, 34, "p", F_BLUE, BLUE, 13, True)
    s.box(450, 190, 70, 40, "new", F_GREEN, GREEN, 12, True)
    s.path("M485,94 L485,190", GREEN, 2.4, arrow=True)
    s.rect(535, 190, 52, 40, F_RED, RED, 0, 2); s.text(561, 215, "lost", 12, "middle", RED, "bold")
    s.text(520, 258, "old block: no pointer left,\nnever freed", 11, "middle", RED, italic=True)
    s.text(310, 306, "A leak: p = malloc(...) a second time without free(p) first.   A dangling pointer: using p after free(p).", 11.5, "middle", GREY, italic=True)
    s.text(310, 324, "Setting p = NULL after free turns a silent bug into a detectable one.", 11.5, "middle", GREY, italic=True)
    return s.render()


def realloc_diagram():
    s = Svg("realloc_diagram", 620, 300, "realloc to a larger size either extends the block in place or moves the data to a new block and frees the old one")
    s.text(14, 20, "p = malloc(3 * sizeof(int));     then     p = realloc(p, 6 * sizeof(int));", 12.5, "start", INK, "bold", True)
    def blk(x, y, vals, fill, stroke):
        for i, v in enumerate(vals):
            f = F_GREY if v == "?" else fill
            s.box(x + i * 50, y, 50, 36, v, f, stroke if v != "?" else GREY, 14, True, rx=0)
    s.text(14, 62, "before", 12, "start", GREY, "bold"); blk(90, 44, ["10", "20", "30"], F_GREEN, GREEN)
    s.text(14, 126, "A: grows\nin place", 12, "start", GREEN, "bold"); blk(90, 108, ["10", "20", "30", "?", "?", "?"], F_GREEN, GREEN)
    s.text(400, 132, "same address; new cells\nare uninitialised (?)", 11, "start", GREY, italic=True)
    s.text(14, 204, "B: moved", 12, "start", PUR, "bold")
    s.rect(90, 186, 150, 36, "#f4f1ea", GREY, 0, 1.5, "5 3"); s.text(165, 209, "old block freed", 11.5, "middle", GREY, italic=True)
    blk(280, 186, ["10", "20", "30", "?", "?", "?"], F_PUR, PUR)
    s.line(242, 204, 278, 204, PUR, 2, arrow=True)
    s.text(14, 262, "Always assign to a TEMPORARY first:   tmp = realloc(p, n);   if (tmp) p = tmp;", 12.5, "start", RED, "bold", True)
    s.text(14, 282, "If realloc fails it returns NULL and the old block is still valid; writing p = realloc(p, n) would lose it.", 11.5, "start", GREY, italic=True)
    return s.render()


def struct_layout():
    s = Svg("struct_layout", 620, 330, "Memory layout of two structures with the same members in different order: padding makes one 12 bytes and the other 8 bytes")
    def strip(y, label, cells, total):
        s.text(14, y - 8, label, 12.5, "start", INK, "bold", True)
        for i, (t, c) in enumerate(cells):
            f, st = {"c": (F_BLUE, BLUE), "i": (F_GREEN, GREEN), "p": ("#ece8dd", "#b8b2a2")}[c]
            s.box(14 + i * 40, y, 40, 40, t, f, st, 10.5, True, rx=0, color=GREY if c == "p" else INK)
        s.text(14 + total * 40 + 10, y + 25, f"{total} bytes", 13, "start", RED, "bold")
    A = [("a", "c"), ("pad", "p"), ("pad", "p"), ("pad", "p"), ("b", "i"), ("b", "i"), ("b", "i"), ("b", "i"), ("c", "c"), ("pad", "p"), ("pad", "p"), ("pad", "p")]
    B = [("b", "i"), ("b", "i"), ("b", "i"), ("b", "i"), ("a", "c"), ("c", "c"), ("pad", "p"), ("pad", "p")]
    strip(50, "struct { char a; int b; char c; }", A, 12)
    s.text(14, 112, "offsets:  a at 0,  b at 4 (ints want a multiple of 4),  c at 8,  then padding so the size is a multiple of 4", 11, "start", GREY, italic=True)
    strip(160, "struct { int b; char a; char c; }", B, 8)
    s.text(14, 222, "offsets:  b at 0,  a at 4,  c at 5,  2 bytes of tail padding", 11, "start", GREY, italic=True)
    s.rect(14, 244, 592, 72, F_AMB, AMB, 8)
    s.text(24, 266, "Padding (grey) is inserted so each member starts at an address its type prefers (alignment).", 12.5, "start", INK, "bold")
    s.text(24, 286, "Therefore sizeof(struct) can be MORE than the sum of its members. Ordering members from largest", 12, "start", INK)
    s.text(24, 304, "to smallest usually wastes less space. Always use sizeof; never hard-code the size.", 12, "start", INK)
    return s.render()


def struct_array():
    s = Svg("struct_array", 620, 320, "An array of three Student records stored one after another; s[1].marks selects the marks field of the second record")
    s.text(14, 20, "struct Student s[3];", 13.5, "start", INK, "bold", True)
    for r in range(3):
        x = 14 + r * 200
        s.text(x + 90, 50, f"s[{r}]", 13, "middle", ACC, "bold", True)
        for k, (nm, val) in enumerate([("id", [101, 102, 103][r]), ("name", ["Asha", "Ravi", "Meena"][r]), ("marks", [88.5, 72.0, 91.0][r])]):
            hot = r == 1 and nm == "marks"
            y = 60 + k * 44
            s.rect(x, y, 186, 40, F_ACC if hot else F_BLUE, ACC if hot else BLUE, 0, 2 if hot else 1.5)
            s.text(x + 8, y + 25, nm, 12, "start", GREY, "bold", True)
            s.text(x + 178, y + 25, str(val), 13, "end", INK, "bold", True)
    s.text(14 + 200 + 93, 208, "s[1].marks  =  72.0", 12.5, "middle", ACC, "bold", True)
    s.path("M14,222 L14,230 L598,230 L598,222", GREY, 1.6)
    s.text(306, 250, "contiguous: s[i] starts at  base + i x sizeof(struct Student)", 12.5, "middle", INK)
    s.text(306, 274, "loop like an int array:  for (i = 0; i < n; i++) s[i]...", 12, "middle", GREY, mono=True)
    s.text(306, 300, "(records shown field by field; real layout may include padding)", 11, "middle", GREY, italic=True)
    return s.render()


def nested_struct():
    s = Svg("nested_struct", 620, 330, "Structure Student containing a Date structure as the member dob; member access chains the dot operator")
    s.text(14, 16, "struct Date { int day, month, year; };", 11.5, "start", INK, "bold", True)
    s.text(14, 32, "struct Student { int id; char name[8]; struct Date dob; } s;", 11.5, "start", INK, "bold", True)
    s.rect(14, 44, 330, 266, F_BLUE, BLUE, 8, 2); s.text(26, 62, "s  (struct Student)", 13, "start", BLUE, "bold", True)
    s.box(30, 72, 298, 40, "id = 101", PAPER, BLUE, 13, True)
    s.box(30, 118, 298, 40, 'name = "Asha"', PAPER, BLUE, 13, True)
    s.rect(30, 166, 298, 132, F_GREEN, GREEN, 6, 2); s.text(40, 184, "dob  (struct Date)", 12.5, "start", GREEN, "bold", True)
    for k, (n, v) in enumerate([("day", 14), ("month", 3), ("year", 2006)]):
        hot = n == "year"
        s.box(44 + k * 94, 200, 88, 40, f"{n}\n{v}", F_ACC if hot else PAPER, ACC if hot else GREEN, 12, True)
    s.text(179, 264, "contiguous inside the outer structure", 11, "middle", GREY, italic=True)
    ex = [("s.id", "101"), ("s.name", '"Asha"'), ("s.dob.day", "14"), ("s.dob.year", "2006")]
    s.text(372, 66, "access paths", 13, "start", INK, "bold")
    for i, (e, v) in enumerate(ex):
        y = 82 + i * 40
        hot = e == "s.dob.year"
        s.rect(372, y, 130, 28, F_ACC if hot else F_AMB, ACC if hot else AMB, 4); s.text(437, y + 19, e, 13, "middle", INK, "bold", True)
        s.text(512, y + 19, "= " + v, 12.5, "start", INK, mono=True)
    s.text(372, 262, "Read left to right: take s, then its\nmember dob, then dob's member year.", 11.5, "start", GREY, italic=True)
    return s.render()


def linked_list():
    s = Svg("linked_list", 620, 340, "A singly linked list of three nodes ending in NULL, and inserting a new node at the front by pointing its next at the old head")
    def node(x, y, v, nxt_to=None, null=False, fill=F_BLUE, stroke=BLUE):
        s.rect(x, y, 90, 40, fill, stroke, 0, 2); s.line(x + 52, y, x + 52, y + 40, stroke, 1.5)
        s.text(x + 26, y + 26, str(v), 15, "middle", INK, "bold", True)
        s.text(x + 71, y + 15, "NULL" if null else "next", 9.5, "middle", RED if null else GREY, "bold" if null else "normal", True)
        s.circle = None
    s.text(14, 20, "struct Node { int data; struct Node *next; };", 12.5, "start", INK, "bold", True)
    s.box(14, 50, 60, 34, "head", F_ACC, ACC, 12, True)
    xs = [110, 250, 390]
    for i, (x, v) in enumerate(zip(xs, [10, 20, 30])):
        node(x, 46, v, null=(i == 2))
    s.line(74, 67, 108, 67, ACC, 2.2, arrow=True)
    for x in xs[:2]:
        s.line(x + 71, 72, x + 138, 72, BLUE, 2.2, arrow=True)
    s.text(530, 72, "end of list", 11.5, "start", RED, italic=True)
    s.text(14, 126, "insert 5 at the front:", 12.5, "start", INK, "bold")
    s.box(14, 190, 60, 34, "head", F_GREY, GREY, 12, True); s.text(14, 240, "(old head)", 10.5, "start", GREY, italic=True)
    node(110, 150, 5, fill=F_GREEN, stroke=GREEN); s.text(155, 144, "new", 11, "middle", GREEN, "bold")
    for x, v, nl in zip((250, 390, 530), (10, 20, 30), (False, False, True)):
        pass
    node(250, 150, 10); node(390, 150, 20)
    s.line(181, 176, 248, 176, GREEN, 2.4, arrow=True)
    s.line(321, 176, 388, 176, BLUE, 2.2, arrow=True)
    s.text(430, 210, "...", 14, "start", GREY)
    s.text(110, 232, "1  new->next = head", 11.5, "start", GREEN, "bold", True); s.text(300, 232, "new node points at the old first node", 11.5, "start", GREY, italic=True)
    s.text(110, 250, "2  head = new", 11.5, "start", ACC, "bold", True); s.text(300, 250, "head now points at the new node", 11.5, "start", GREY, italic=True)
    s.text(14, 284, "Each node is allocated separately with malloc and found only by following next pointers from head.", 12, "start", GREY, italic=True)
    s.text(14, 304, "Insertion at the front is O(1); reaching the k-th node takes k steps (no indexing like an array).", 12, "start", GREY, italic=True)
    return s.render()


def bitfield_layout():
    s = Svg("bitfield_layout", 620, 280, "One byte divided into bit fields: ready uses 1 bit, mode 3 bits, level 4 bits, holding the values 1, 5 and 9")
    s.text(14, 20, "struct Status { unsigned ready:1; unsigned mode:3; unsigned level:4; };", 12.5, "start", INK, "bold", True)
    bits = ["1", "0", "0", "1", "1", "0", "1", "1"]  # bit7..bit0
    cols = [(7, 4, F_GREEN, GREEN, "level : 4 bits", 9), (3, 1, F_AMB, AMB, "mode : 3 bits", 5), (0, 0, F_ACC, ACC, "ready : 1 bit", 1)]
    for i, b in enumerate(bits):
        pos = 7 - i
        for hi, lo, f, c, _, _ in cols:
            if lo <= pos <= hi:
                s.box(60 + i * 58, 70, 58, 44, b, f, c, 18, True, "bold", rx=0)
        s.text(89 + i * 58, 62, f"bit {pos}", 10.5, "middle", GREY)
    for hi, lo, f, c, lab, val in cols:
        x0 = 60 + (7 - hi) * 58; x1 = 60 + (7 - lo) * 58 + 58
        s.path(f"M{x0 + 2},124 L{x0 + 2},132 L{x1 - 2},132 L{x1 - 2},124", c, 1.8)
        s.text((x0 + x1) / 2, 152, lab, 12, "middle", c, "bold")
        s.text((x0 + x1) / 2, 170, f"value {val}", 12, "middle", INK, mono=True)
    s.rect(14, 196, 592, 68, F_GREY, GREY, 8)
    s.text(24, 218, "Typical GCC layout (first field in the lowest bits). The order inside the storage unit is", 11.5, "start", INK)
    s.text(24, 236, "implementation-defined, so never write bit fields to a file or network and expect other compilers to agree.", 11.5, "start", INK)
    s.text(24, 254, "Maximum values: 1 bit -> 0..1,  3 bits -> 0..7,  4 bits -> 0..15.", 11.5, "start", INK, "bold")
    return s.render()


def union_memory():
    s = Svg("union_memory", 620, 320, "A structure with an int, a float and four chars occupies 12 bytes; the same members in a union overlay one 4-byte block")
    s.text(14, 20, "struct S { int i; float f; char c[4]; };       union U { int i; float f; char c[4]; };", 11.5, "start", INK, "bold", True)
    s.text(14, 52, "struct: members side by side", 12.5, "start", BLUE, "bold")
    for k, (n, f, c) in enumerate([("i", F_BLUE, BLUE), ("f", F_GREEN, GREEN), ("c[4]", F_AMB, AMB)]):
        s.box(14 + k * 160, 62, 160, 40, n + "  (4 bytes)", f, c, 12.5, True, rx=0)
    s.text(14, 124, "sizeof = 4 + 4 + 4 = 12", 12.5, "start", RED, "bold", True)
    s.text(14, 164, "union: members overlap the same bytes", 12.5, "start", PUR, "bold")
    for k, (n, f, c) in enumerate([("i  (int)", F_BLUE, BLUE), ("f  (float)", F_GREEN, GREEN), ("c  (char[4])", F_AMB, AMB)]):
        s.box(14, 174 + k * 36, 160, 32, n, f, c, 12.5, True, rx=0)
    for k in range(4):
        s.line(14 + k * 40, 170, 14 + k * 40, 284, "#cfc8b8", 1, dash="3 3")
        s.text(34 + k * 40, 300, f"byte {k}", 10, "middle", GREY)
    s.line(174, 170, 174, 284, "#cfc8b8", 1, dash="3 3")
    s.text(200, 200, "sizeof = size of the LARGEST member = 4", 12.5, "start", RED, "bold", True)
    s.text(200, 226, "writing u.f overwrites the bytes u.i was using", 12, "start", INK)
    s.text(200, 246, "only the member written last holds a valid value", 12, "start", INK)
    return s.render()


def struct_ptr():
    s = Svg("struct_ptr", 620, 280, "A pointer p holds the address of a Student record; p->id and (*p).id are two ways to reach the same member")
    s.text(14, 20, "struct Student s = {7, 88.5};     struct Student *p = &s;", 13, "start", INK, "bold", True)
    s.box(14, 80, 120, 44, "p", F_BLUE, BLUE, 14, True)
    s.text(74, 72, "pointer (holds 1000)", 11, "middle", GREY, italic=True)
    s.rect(260, 56, 200, 100, F_ACC, ACC, 6, 2); s.text(270, 74, "s  @ 1000", 11.5, "start", ACC, "bold", True)
    s.box(272, 82, 176, 32, "id = 7", PAPER, ACC, 13, True); s.box(272, 116, 176, 32, "marks = 88.5", PAPER, ACC, 13, True)
    s.path("M134,102 L258,102", PUR, 2.6, arrow=True)
    rows = [("s.id", "dot: on a structure variable"), ("p->id", "arrow: on a pointer to a structure"), ("(*p).id", "same as p->id (dereference, then dot)")]
    for i, (e, d) in enumerate(rows):
        y = 176 + i * 30
        s.rect(14, y, 90, 24, F_AMB, AMB, 4); s.text(59, y + 17, e, 13, "middle", INK, "bold", True)
        s.text(116, y + 17, "= 7     " + d, 12, "start", GREY)
    s.text(14, 272, "Brackets matter: *p.id means *(p.id), which is an error because p is not a structure.", 11.5, "start", RED, italic=True)
    return s.render()


def text_vs_binary():
    s = Svg("text_vs_binary", 620, 300, "The integer 12345 stored as five text characters 31 32 33 34 35 versus four binary bytes 39 30 00 00")
    s.text(14, 20, "int n = 12345;", 13.5, "start", INK, "bold", True)
    s.text(14, 52, "fprintf(fp, \"%d\", n)  -> text file: 5 bytes (one per digit)", 12.5, "start", BLUE, "bold", True)
    for i, (ch, hx) in enumerate(zip("12345", ["31", "32", "33", "34", "35"])):
        s.box(14 + i * 64, 62, 64, 40, f"'{ch}'", F_BLUE, BLUE, 14, True, rx=0)
        s.text(46 + i * 64, 120, "0x" + hx, 11.5, "middle", GREY, mono=True)
    s.text(14, 164, "fwrite(&n, sizeof n, 1, fp)  -> binary file: 4 bytes (the int itself)", 12.5, "start", GREEN, "bold", True)
    for i, hx in enumerate(["39", "30", "00", "00"]):
        s.box(14 + i * 80, 174, 80, 40, "0x" + hx, F_GREEN, GREEN, 14, True, rx=0)
    s.text(14, 232, "12345 = 0x3039; little-endian machines store the low byte (39) first.", 11.5, "start", GREY, italic=True)
    s.text(14, 256, "Text: human-readable, bigger, converted on every read/write.   Binary: compact, exact, fixed-size", 11.5, "start", INK)
    s.text(14, 274, "records, fast random access, but not readable in an editor and not portable between machines.", 11.5, "start", INK)
    return s.render()


def file_flow():
    s = Svg("file_flow", 620, 300, "A program talks to a file through a FILE pointer and an in-memory buffer: fopen, check for NULL, read or write, then fclose")
    s.box(14, 40, 150, 70, "your program\nvariables", F_ACC, ACC, 13)
    s.box(240, 40, 150, 70, "FILE buffer\n(fp points here)", F_AMB, AMB, 13)
    s.box(470, 40, 136, 70, "data.txt\non disk", F_GREY, GREY, 13)
    s.line(164, 66, 238, 66, ACC, 2.2, arrow=True); s.text(201, 58, "fprintf", 11, "middle", ACC, "bold", True)
    s.line(238, 90, 164, 90, GREEN, 2.2, arrow=True); s.text(201, 106, "fscanf", 11, "middle", GREEN, "bold", True)
    s.line(390, 66, 468, 66, ACC, 2.2, arrow=True); s.text(429, 58, "flush", 11, "middle", GREY, italic=True)
    s.line(468, 90, 390, 90, GREEN, 2.2, arrow=True); s.text(429, 106, "fill", 11, "middle", GREY, italic=True)
    steps = [("1  fopen", 'FILE *fp = fopen("data.txt", "r");'), ("2  check", "if (fp == NULL) { perror(...); return 1; }"),
             ("3  use", "fscanf / fgets / fread   or   fprintf / fputs / fwrite"), ("4  fclose", "fclose(fp);   flushes the buffer and releases the file")]
    for i, (a, b) in enumerate(steps):
        y = 138 + i * 38
        s.rect(14, y, 90, 30, F_BLUE, BLUE, 4); s.text(59, y + 20, a, 12.5, "middle", INK, "bold", True)
        s.text(116, y + 20, b, 12, "start", INK, mono=True)
    return s.render()


def fseek_diagram():
    s = Svg("fseek_diagram", 620, 346, "A binary file of six equal records with the position indicator; fseek with SEEK_SET, SEEK_CUR and SEEK_END moves it relative to the start, current spot or end")
    s.text(14, 20, "file of 6 records, each sizeof(rec) = 12 bytes (72 bytes total)", 12.5, "start", INK, "bold")
    for i in range(6):
        s.box(30 + i * 90, 50, 90, 44, f"rec {i}", F_BLUE if i != 2 else F_ACC, BLUE if i != 2 else ACC, 13, True, rx=0)
        s.text(30 + i * 90, 112, str(i * 12), 11, "middle", GREY, mono=True)
    s.text(570, 112, "72 (end)", 11, "middle", GREY, mono=True)
    s.line(30 + 2 * 90, 136, 30 + 2 * 90, 98, ACC, 2.6, arrow=True)
    s.text(30 + 2 * 90, 154, "position = 24", 12, "middle", ACC, "bold", True)
    rows = [("fseek(fp, 2 * sizeof(rec), SEEK_SET);", "24 bytes from the START  ->  rec 2", ACC),
            ("fseek(fp, sizeof(rec), SEEK_CUR);", "12 bytes forward from where you are (skip one record)", BLUE),
            ("fseek(fp, -sizeof(rec), SEEK_END);", "12 bytes back from the END  ->  the last record", GREEN),
            ("rewind(fp);   ftell(fp);", "back to byte 0;   ftell reports the current byte offset", PUR)]
    for i, (a, b, c) in enumerate(rows):
        y = 180 + i * 34
        s.rect(14, y, 6, 24, c, c, 2); s.text(28, y + 17, a, 11.5, "start", INK, "bold", True); s.text(318, y + 17, b, 11.5, "start", GREY)
    s.text(14, 338, "Because every record has the same size, record n lives at byte n x sizeof(rec): direct access, no scanning.", 11.5, "start", GREY, italic=True)
    return s.render()


def argv_diagram():
    s = Svg("argv_diagram", 620, 300, "Command line greet Asha 3 gives argc equal to 3 and an argv array of pointers to the strings greet, Asha and 3, ended by NULL")
    s.text(14, 24, "$ ./greet Asha 3", 15, "start", INK, "bold", True)
    s.text(14, 50, "int main(int argc, char *argv[])      argc = 3", 13, "start", INK, "bold", True)
    strs = ["./greet", "Asha", "3"]
    for i in range(4):
        y = 84 + i * 46
        null = i == 3
        s.box(30, y, 110, 36, "NULL" if null else f"argv[{i}]", F_GREY if null else F_BLUE, GREY if null else BLUE, 13, True, rx=0)
        if not null:
            s.line(140, y + 18, 230, y + 18, PUR, 2.2, arrow=True)
            ch = list(strs[i]) + ["\\0"]
            for k, c in enumerate(ch):
                s.box(232 + k * 38, y, 38, 36, c, F_AMB if c != "\\0" else F_RED, AMB if c != "\\0" else RED, 13, True, rx=0)
    s.text(232, 232, "argv[0] is the program name;  argv[argc] is always NULL", 11.5, "start", GREY, italic=True)
    s.text(14, 262, "every argument is a STRING:  \"3\" is the text '3', not the number 3", 11.5, "start", RED, italic=True)
    s.text(14, 284, "Convert with atoi(argv[2]) or strtol; always check argc before touching argv[i].", 11.5, "start", GREY, italic=True)
    return s.render()


def build():
    fns = (ptr_basics, ptr_arith, array_ptr, func_ptr, heap_lifecycle, realloc_diagram, struct_layout, struct_array,
           nested_struct, linked_list, bitfield_layout, union_memory, struct_ptr, text_vs_binary, file_flow, fseek_diagram, argv_diagram)
    return {f.__name__: f() for f in fns}
