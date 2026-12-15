from svgkit import *


def if_flow():
    s = Svg("if_flow", 620, 340, "Flowcharts: if-else chooses one of two blocks; an else-if ladder tests conditions in order and runs only the first true branch")
    s.text(150, 20, "if - else", 14, "middle", ACC, "bold")
    s.diamond(150, 72, 150, 56, F_AMB, AMB); s.text(150, 77, "marks >= 40 ?", 12, "middle", INK, mono=True)
    s.path("M75,72 L50,72 L50,146", GREEN, 1.8, arrow=True); s.text(40, 64, "True", 11.5, "middle", GREEN, "bold")
    s.path("M225,72 L250,72 L250,146", RED, 1.8, arrow=True); s.text(260, 64, "False", 11.5, "middle", RED, "bold")
    s.box(0, 148, 100, 36, 'print "PASS"', F_GREEN, GREEN, 12, True)
    s.box(200, 148, 100, 36, 'print "FAIL"', F_RED, RED, 12, True)
    s.path("M50,184 L50,214 L150,214", GREY, 1.6); s.path("M250,184 L250,214 L150,214", GREY, 1.6)
    s.line(150, 214, 150, 244, GREY, 1.6, arrow=True)
    s.oval(150, 262, 150, 28); s.text(150, 267, "next statement", 12)
    s.text(150, 318, "exactly one of the two blocks runs", 11.5, "middle", GREY, italic=True)
    s.line(310, 14, 310, 330, "#cfc8b8", 1, dash="5 4")
    s.text(470, 20, "else-if ladder", 14, "middle", ACC, "bold")
    labs = [("m >= 80 ?", "A"), ("m >= 60 ?", "B"), ("m >= 40 ?", "C")]
    for i, (c, g) in enumerate(labs):
        y = 66 + i * 80
        s.diamond(430, y, 130, 50, F_AMB, AMB); s.text(430, y + 4.5, c, 12, "middle", INK, mono=True)
        s.line(495, y, 540, y, GREEN, 1.8, arrow=True); s.text(517, y - 7, "True", 11, "middle", GREEN, "bold")
        s.box(542, y - 16, 62, 32, f'grade {g}', F_GREEN, GREEN, 12, True)
        s.line(430, y + 25, 430, y + 55, RED, 1.8, arrow=True); s.text(444, y + 44, "False", 11, "middle", RED, "bold")
    s.box(385, 285, 90, 30, 'grade F', F_RED, RED, 12, True)
    s.text(470, 334, "first true test wins; the rest are skipped", 11.5, "middle", GREY, italic=True)
    return s.render()


def switch_fall():
    s = Svg("switch_fall", 620, 350, "switch with x = 2: without break execution falls through case 3 and default; with break it stops after case 2")
    blocks = [("case 1: puts(\"One\");", 1), ("case 2: puts(\"Two\");", 2), ("case 3: puts(\"Three\");", 3), ("default: puts(\"Other\");", 4)]
    def panel(x0, title, tc, brk):
        s.text(x0 + 130, 18, title, 14, "middle", tc, "bold")
        s.box(x0 + 30, 30, 200, 28, "switch (x)   x = 2", F_AMB, AMB, 12.5, True)
        s.path(f"M{x0 + 30},44 L{x0 + 8},44 L{x0 + 8},150 L{x0 + 30},150", AMB, 2, arrow=True)
        ys = [72, 128, 184, 240]
        for i, (t, k) in enumerate(blocks):
            ran = k == 2 or (not brk and k > 2)
            s.box(x0 + 30, ys[i], 200, 40, t, F_ACC if ran else F_GREY, ACC if ran else "#c9c3b5", 12, True, color=INK if ran else GREY)
        for i in (1, 2):
            if (not brk):
                s.line(x0 + 130, ys[i] + 40, x0 + 130, ys[i + 1], ACC, 2.2, arrow=True)
        if not brk:
            s.text(x0 + 142, 177, "falls", 10.5, "start", ACC, italic=True)
        else:
            s.path(f"M{x0 + 230},148 L{x0 + 262},148 L{x0 + 262},302 L{x0 + 232},302", GREEN, 2.2, arrow=True)
            s.text(x0 + 242, 136, "break", 12, "middle", GREEN, "bold", True)
        s.box(x0 + 30, 288, 200, 28, "after the switch", F_GREY, GREY, 12)
        s.text(x0 + 130, 336, "output:  Two Three Other" if not brk else "output:  Two", 12.5, "middle", tc, "bold", True)
    panel(0, "no break: falls through", RED, False)
    panel(310, "break after each case", GREEN, True)
    s.line(310, 12, 310, 340, "#cfc8b8", 1, dash="5 4")
    return s.render()


def loop_flows():
    s = Svg("loop_flows", 620, 330, "Flowcharts of while (test first), do-while (body first, test last) and for (init, test, body, update)")
    T = lambda x, y, t, c: s.text(x, y, t, 11, "middle", c, "bold")
    # while
    x0 = 0
    s.text(x0 + 100, 18, "while: test first", 14, "middle", ACC, "bold")
    s.diamond(x0 + 100, 80, 120, 50, F_AMB, AMB); s.text(x0 + 100, 84.5, "i < 3 ?", 12, "middle", mono=True)
    s.line(x0 + 100, 105, x0 + 100, 140, GREEN, 1.8, arrow=True); T(x0 + 118, 126, "True", GREEN)
    s.box(x0 + 50, 142, 100, 34, "body", F_BLUE, BLUE, 13, True)
    s.path(f"M{x0 + 100},176 L{x0 + 100},198 L{x0 + 18},198 L{x0 + 18},80 L{x0 + 40},80", GREY, 1.8, arrow=True)
    s.line(x0 + 160, 80, x0 + 196, 80, RED, 1.8, arrow=True); T(x0 + 178, 70, "False", RED)
    s.text(x0 + 100, 300, "body may run 0 times", 11.5, "middle", GREY, italic=True)
    # do-while
    x0 = 210
    s.text(x0 + 100, 18, "do-while: body first", 14, "middle", ACC, "bold")
    s.box(x0 + 50, 44, 100, 34, "body", F_BLUE, BLUE, 13, True)
    s.line(x0 + 100, 78, x0 + 100, 118, GREY, 1.8, arrow=True)
    s.diamond(x0 + 100, 144, 120, 50, F_AMB, AMB); s.text(x0 + 100, 148.5, "i < 3 ?", 12, "middle", mono=True)
    s.path(f"M{x0 + 40},144 L{x0 + 18},144 L{x0 + 18},61 L{x0 + 50},61", GREEN, 1.8, arrow=True); T(x0 + 18, 158, "True", GREEN)
    s.line(x0 + 160, 144, x0 + 196, 144, RED, 1.8, arrow=True); T(x0 + 178, 134, "False", RED)
    s.text(x0 + 100, 300, "body runs at least once", 11.5, "middle", GREY, italic=True)
    # for
    x0 = 420
    s.text(x0 + 100, 18, "for: init; test; update", 14, "middle", ACC, "bold")
    s.box(x0 + 50, 38, 100, 28, "i = 0", F_GREEN, GREEN, 12.5, True)
    s.line(x0 + 100, 66, x0 + 100, 90, GREY, 1.8, arrow=True)
    s.diamond(x0 + 100, 116, 120, 50, F_AMB, AMB); s.text(x0 + 100, 120.5, "i < 3 ?", 12, "middle", mono=True)
    s.line(x0 + 100, 141, x0 + 100, 168, GREEN, 1.8, arrow=True); T(x0 + 118, 158, "True", GREEN)
    s.box(x0 + 50, 170, 100, 32, "body", F_BLUE, BLUE, 13, True)
    s.line(x0 + 100, 202, x0 + 100, 226, GREY, 1.8, arrow=True)
    s.box(x0 + 50, 228, 100, 28, "i++", F_PUR, PUR, 12.5, True)
    s.path(f"M{x0 + 50},242 L{x0 + 18},242 L{x0 + 18},116 L{x0 + 40},116", GREY, 1.8, arrow=True)
    s.line(x0 + 160, 116, x0 + 196, 116, RED, 1.8, arrow=True); T(x0 + 178, 106, "False", RED)
    s.text(x0 + 100, 300, "init once, update after each body", 11.5, "middle", GREY, italic=True)
    for x in (205, 415):
        s.line(x, 8, x, 316, "#cfc8b8", 1, dash="5 4")
    return s.render()


def break_continue():
    s = Svg("break_continue", 620, 350, "Loop flowcharts showing continue jumping to the update step and break jumping out of the loop")
    def panel(x0, title, tc, kind):
        cx = x0 + 140
        s.text(cx, 16, title, 14, "middle", tc, "bold")
        s.diamond(cx, 56, 120, 40, F_AMB, AMB); s.text(cx, 60.5, "i <= 5 ?", 12, "middle", mono=True)
        s.line(cx, 76, cx, 98, GREY, 1.6, arrow=True)
        s.box(cx - 55, 100, 110, 26, "A: code before", F_BLUE, BLUE, 11.5)
        s.line(cx, 126, cx, 144, GREY, 1.6, arrow=True)
        s.diamond(cx, 168, 120, 44, F_AMB, AMB); s.text(cx, 172.5, "i == 3 ?", 12, "middle", mono=True)
        s.line(cx, 190, cx, 214, GREY, 1.6, arrow=True); s.text(cx + 8, 208, "False", 10.5, "start", GREY)
        s.box(cx - 55, 216, 110, 26, "B: code after", F_BLUE, BLUE, 11.5)
        s.line(cx, 242, cx, 262, GREY, 1.6, arrow=True)
        s.box(cx - 55, 264, 110, 26, "i++ (update)", F_PUR, PUR, 11.5, True)
        s.path(f"M{cx - 55},277 L{cx - 88},277 L{cx - 88},56 L{cx - 60},56", GREY, 1.6, arrow=True)
        s.text(cx + 66, 160, "True", 10.5, "start", tc, "bold")
        if kind == "continue":
            s.path(f"M{cx + 60},168 L{cx + 104},168 L{cx + 104},277 L{cx + 55},277", GREEN, 2.4, arrow=True)
            s.text(cx + 112, 226, "continue:\nskip B,\ngo to\nupdate", 11, "start", GREEN, "bold")
            s.text(cx, 330, "iteration 3 skips B; loop goes on", 11.5, "middle", GREY, italic=True)
        else:
            s.box(cx - 55, 302, 110, 28, "after the loop", F_GREY, GREY, 12)
            s.path(f"M{cx + 60},168 L{cx + 104},168 L{cx + 104},316 L{cx + 55},316", RED, 2.4, arrow=True)
            s.text(cx + 112, 226, "break:\nleave the\nloop NOW", 11, "start", RED, "bold")
            s.path(f"M{cx + 60},56 L{cx + 138},56 L{cx + 138},322 L{cx + 55},322", GREY, 1.4, dash="4 3", arrow=True)
            s.text(cx + 132, 76, "normal\nexit", 10.5, "end", GREY, italic=True)
    panel(0, "continue", GREEN, "continue")
    panel(310, "break", RED, "break")
    s.line(310, 8, 310, 340, "#cfc8b8", 1, dash="5 4")
    return s.render()


def array_memory():
    s = Svg("array_memory", 620, 250, "int a[5] drawn as five adjacent 4-byte cells with addresses 1000 to 1016, and a dashed out-of-bounds cell a[5]")
    s.text(14, 22, "int a[5] = {10, 20, 30, 40, 50};", 14, "start", INK, "bold", True)
    vals = [10, 20, 30, 40, 50]
    for i, v in enumerate(vals):
        x = 70 + i * 84
        s.box(x, 76, 84, 42, str(v), F_BLUE, BLUE, 16, True, "bold", rx=0)
        s.text(x + 4, 68, str(1000 + 4 * i), 11, "start", GREY, mono=True)
        s.text(x + 42, 138, f"a[{i}]", 12.5, "middle", BLUE, "bold", True)
    s.rect(490, 76, 84, 42, F_RED, RED, 0, 2, "5 3")
    s.text(532, 102, "?", 16, "middle", RED, "bold", True)
    s.text(494, 68, "1020", 11, "start", GREY, mono=True)
    s.text(532, 138, "a[5]", 12.5, "middle", RED, "bold", True)
    s.text(532, 156, "NOT yours:\nno error from C", 10.5, "middle", RED, italic=True)
    s.text(36, 102, "a", 15, "middle", ACC, "bold", True)
    s.line(46, 98, 68, 98, ACC, 2, arrow=True)
    s.path("M70,150 L70,158 L490,158 L490,150", GREY, 1.6)
    s.text(280, 176, "5 elements x 4 bytes = 20 bytes, contiguous (1000 to 1019)", 12.5, "middle", INK)
    s.rect(120, 196, 380, 36, F_AMB, AMB, 6)
    s.text(310, 219, "address of a[i]  =  1000 + i x 4      e.g. a[3] -> 1012", 13, "middle", INK, "bold", True)
    return s.render()


def array2d():
    s = Svg("array2d", 620, 330, "A 3 by 4 int matrix drawn as a grid, and the same 12 numbers stored row by row in one line of memory")
    s.text(14, 20, "int a[3][4]  - how you picture it", 13, "start", INK, "bold")
    colf = [F_BLUE, F_GREEN, F_AMB]; colc = [BLUE, GREEN, AMB]
    for j in range(4):
        s.text(66 + j * 52, 52, f"col {j}", 11, "middle", GREY, "bold")
    for i in range(3):
        s.text(34, 84 + i * 40 + 6, f"row {i}", 11, "end", GREY, "bold")
        for j in range(4):
            v = i * 4 + j + 1
            hot = (i, j) == (1, 2)
            s.box(40 + j * 52, 62 + i * 40, 52, 40, str(v), F_ACC if hot else colf[i], ACC if hot else colc[i], 15, True, "bold" if hot else "normal", rx=0)
    s.text(14, 202, "a[1][2] is the value 7", 12.5, "start", ACC, "bold")
    s.text(300, 20, "how it is stored (row-major)", 13, "start", INK, "bold")
    for k in range(12):
        i = k // 4
        hot = k == 6
        s.box(300 + k * 26, 62, 26, 40, str(k + 1), F_ACC if hot else colf[i], ACC if hot else colc[i], 12, True, "bold" if hot else "normal", rx=0)
        s.text(313 + k * 26, 116, str(k), 9.5, "middle", GREY, mono=True)
    for i in range(3):
        s.path(f"M{302 + i * 104},56 L{302 + i * 104},50 L{402 + i * 104},50 L{402 + i * 104},56", colc[i], 1.6)
        s.text(352 + i * 104, 42, f"row {i}", 11, "middle", colc[i], "bold")
    s.text(300, 138, "memory index", 10.5, "start", GREY, italic=True)
    s.rect(14, 232, 592, 78, F_AMB, AMB, 8)
    s.text(310, 256, "index of a[i][j]  =  i x COLS + j", 14, "middle", INK, "bold", True)
    s.text(310, 278, "a[1][2]  ->  1 x 4 + 2 = 6   (the 7th number, counting from index 0)", 12.5, "middle", ACC, "bold")
    s.text(310, 298, "address = base + (i x COLS + j) x sizeof(int)", 12, "middle", GREY, mono=True)
    return s.render()


def string_memory():
    s = Svg("string_memory", 620, 240, "The string HELLO stored in a char array of six cells; the sixth cell holds the null terminator that marks the end")
    s.text(14, 22, 'char s[] = "HELLO";', 14, "start", INK, "bold", True)
    chars = ["'H'", "'E'", "'L'", "'L'", "'O'", "'\\0'"]
    codes = [72, 69, 76, 76, 79, 0]
    for i, (c, k) in enumerate(zip(chars, codes)):
        x = 60 + i * 70
        last = i == 5
        s.box(x, 62, 70, 46, c, F_RED if last else F_BLUE, RED if last else BLUE, 16, True, "bold", rx=0)
        s.text(x + 35, 54, f"s[{i}]", 11.5, "middle", GREY, mono=True)
        s.text(x + 35, 126, str(k), 12, "middle", RED if last else GREY, "bold" if last else "normal", True)
    s.text(36, 128, "ASCII", 10.5, "end", GREY, italic=True)
    s.path("M60,146 L60,154 L410,154 L410,146", BLUE, 1.6)
    s.text(235, 172, "strlen(s) = 5  (counts characters before the terminator)", 12, "middle", BLUE)
    s.path("M60,186 L60,194 L480,194 L480,186", RED, 1.6)
    s.text(270, 212, "sizeof(s) = 6  (the array needs room for the '\\0' too)", 12, "middle", RED)
    s.line(520, 46, 478, 62, RED, 1.6, arrow=True)
    s.text(612, 18, "terminator: printf and strlen\nstop when they meet it", 11, "end", RED, italic=True)
    return s.render()


def string_ops():
    s = Svg("string_ops", 620, 310, "strcat joins data and base into database; strcmp of apple and apricot stops at index 2 where p and r differ")
    W = 36
    def row(x, y, chars, fill, stroke, hot=None):
        for i, ch in enumerate(chars):
            h = hot is not None and i == hot
            s.box(x + i * W, y, W, 30, ch, F_RED if h else fill, RED if h else stroke, 14, True, "bold" if h else "normal", rx=0)
    s.text(10, 18, "strcat(dest, src): src overwrites dest's '\\0' and brings its own", 12.5, "start", INK, "bold")
    s.text(10, 56, "dest", 12, "start", GREY, "bold", True); row(70, 34, ["d", "a", "t", "a", "\\0"], F_BLUE, BLUE)
    s.text(10, 98, "src", 12, "start", GREY, "bold", True); row(70 + 4 * W, 76, ["b", "a", "s", "e", "\\0"], F_GREEN, GREEN)
    s.line(70 + 4 * W + 18, 108, 70 + 4 * W + 18, 124, GREEN, 1.8, arrow=True)
    s.text(10, 142, "dest", 12, "start", GREY, "bold", True); row(70, 120, ["d", "a", "t", "a", "b", "a", "s", "e", "\\0"], F_AMB, AMB)
    s.text(70 + 9 * W + 10, 140, "= \"database\"", 13, "start", INK, "bold", True)
    s.text(10, 186, "strcmp(\"apple\", \"apricot\"): compare position by position until a difference or the end", 12.5, "start", INK, "bold")
    s.text(10, 224, "a", 12, "start", GREY, "bold", True); row(70, 202, ["a", "p", "p", "l", "e", "\\0"], F_BLUE, BLUE, 2)
    s.text(10, 264, "b", 12, "start", GREY, "bold", True); row(70, 242, ["a", "p", "r", "i", "c", "o", "t"], F_GREEN, GREEN, 2)
    s.text(350, 222, "index 0, 1: equal, keep going", 11.5, "start", GREY, italic=True)
    s.text(350, 240, "index 2: 'p' (112) vs 'r' (114)", 11.5, "start", RED, "bold")
    s.text(350, 258, "112 - 114 < 0  ->  negative:\n\"apple\" comes before \"apricot\"", 11.5, "start", RED)
    return s.render()


def build():
    return {f.__name__: f() for f in (if_flow, switch_fall, loop_flows, break_continue, array_memory, array2d, string_memory, string_ops)}
