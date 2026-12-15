from svgkit import *


def step(s, x, y, n, color=ACC):
    s.rect(x - 11, y - 11, 22, 22, color, color, 11)
    s.text(x, y + 4.5, str(n), 12, "middle", PAPER, "bold")


def call_flow():
    s = Svg("call_flow", 620, 308, "main calls add(x, y): the values 3 and 4 are copied into parameters a and b, the function returns 7, and main stores it in sum")
    s.rect(14, 34, 250, 230, F_BLUE, BLUE, 8, 2); s.text(139, 56, "main()", 14, "middle", BLUE, "bold", True)
    s.rect(356, 34, 250, 230, F_GREEN, GREEN, 8, 2); s.text(481, 56, "add(int a, int b)", 14, "middle", GREEN, "bold", True)
    for i, (t, v) in enumerate([("x", "3"), ("y", "4"), ("sum", "?  ->  7")]):
        s.box(44, 72 + i * 56, 190, 40, f"{t} = {v}", PAPER, BLUE, 14, True)
    for i, (t, v) in enumerate([("a", "3"), ("b", "4"), ("result", "7")]):
        s.box(386, 72 + i * 56, 190, 40, f"{t} = {v}", PAPER, GREEN, 14, True)
    s.line(266, 110, 354, 110, ACC, 2.4, arrow=True)
    s.text(310, 98, "copy 3, 4", 12, "middle", ACC, "bold")
    step(s, 310, 126, 1)
    s.line(354, 222, 266, 222, PUR, 2.4, arrow=True)
    s.text(310, 210, "return 7", 12, "middle", PUR, "bold")
    step(s, 310, 238, 2, PUR)
    s.text(14, 284, "1: call add(x, y) - the VALUES are copied into a and b.", 11.5, "start", GREY, italic=True)
    s.text(14, 298, "2: add finishes, its variables vanish, 7 is handed back to main.", 11.5, "start", GREY, italic=True)
    return s.render()


def swap_value_ref():
    s = Svg("swap_value_ref", 620, 360, "Call by value swaps only copies so x and y stay unchanged; call by reference passes addresses so x and y really swap")
    def cellrow(x0, y, items, fill, stroke):
        for i, t in enumerate(items):
            s.box(x0 + 20 + i * 140, y, 120, 34, t, fill, stroke, 13, True)
    # left
    x0 = 0
    s.text(150, 18, "by value: swap(x, y)", 14, "middle", RED, "bold")
    s.text(x0 + 20, 44, "main()", 12, "start", BLUE, "bold", True)
    cellrow(x0, 50, ["x = 10", "y = 20"], F_BLUE, BLUE)
    s.line(150, 86, 150, 116, ACC, 2, arrow=True); s.text(160, 106, "copies of the values", 11, "start", ACC, italic=True)
    s.text(x0 + 20, 128, "swap(a, b)", 12, "start", GREEN, "bold", True)
    cellrow(x0, 134, ["a = 10", "b = 20"], F_GREEN, GREEN)
    s.text(150, 188, "swap the copies:", 11, "middle", GREY, italic=True)
    cellrow(x0, 196, ["a = 20", "b = 10"], F_AMB, AMB)
    s.line(150, 232, 150, 262, GREY, 2, arrow=True); s.text(160, 252, "return: copies destroyed", 11, "start", GREY, italic=True)
    s.text(x0 + 20, 274, "main()", 12, "start", BLUE, "bold", True)
    cellrow(x0, 280, ["x = 10", "y = 20"], F_RED, RED)
    s.text(150, 336, "unchanged - the swap failed", 12.5, "middle", RED, "bold")
    s.line(310, 10, 310, 350, "#cfc8b8", 1, dash="5 4")
    # right
    x0 = 320
    s.text(x0 + 150, 18, "by reference: swap(&x, &y)", 14, "middle", GREEN, "bold")
    s.text(x0 + 20, 44, "main()", 12, "start", BLUE, "bold", True)
    cellrow(x0, 50, ["x = 10", "y = 20"], F_BLUE, BLUE)
    s.text(x0 + 80, 100, "@1000", 10.5, "middle", GREY, mono=True); s.text(x0 + 220, 100, "@1004", 10.5, "middle", GREY, mono=True)
    s.text(x0 + 20, 128, "swap(a, b)", 12, "start", GREEN, "bold", True)
    cellrow(x0, 134, ["a = 1000", "b = 1004"], F_GREEN, GREEN)
    s.line(x0 + 110, 134, x0 + 80, 104, PUR, 2, dash="4 3", arrow=True)
    s.line(x0 + 250, 134, x0 + 220, 104, PUR, 2, dash="4 3", arrow=True)
    s.text(x0 + 150, 188, "*a and *b reach the ORIGINALS:", 11, "middle", GREY, italic=True)
    s.box(x0 + 20, 196, 260, 34, "t = *a;  *a = *b;  *b = t;", F_AMB, AMB, 13, True)
    s.line(x0 + 150, 232, x0 + 150, 262, GREY, 2, arrow=True); s.text(x0 + 160, 252, "return", 11, "start", GREY, italic=True)
    s.text(x0 + 20, 274, "main()", 12, "start", BLUE, "bold", True)
    cellrow(x0, 280, ["x = 20", "y = 10"], F_GREEN, GREEN)
    s.text(x0 + 150, 336, "changed - the swap worked", 12.5, "middle", GREEN, "bold")
    return s.render()


def recursion_stack():
    s = Svg("recursion_stack", 620, 370, "Call stack for factorial(4): four nested calls wind down to the base case fact(1), then return values 1, 2, 6, 24 unwind back up")
    s.text(160, 18, "winding: each call waits for the next", 12.5, "middle", BLUE, "bold")
    s.text(478, 18, "unwinding: results flow back up", 12.5, "middle", GREEN, "bold")
    labs = [("fact(4)", "4 * fact(3)"), ("fact(3)", "3 * fact(2)"), ("fact(2)", "2 * fact(1)"), ("fact(1)", "base case: return 1")]
    res = ["4 * 6 = 24", "3 * 2 = 6", "2 * 1 = 2", "returns 1"]
    for i, (a, b) in enumerate(labs):
        y = 34 + i * 78
        base = i == 3
        s.rect(50, y, 220, 52, F_GREEN if base else F_BLUE, GREEN if base else BLUE, 8, 2)
        s.text(160, y + 22, a, 15, "middle", INK, "bold", True)
        s.text(160, y + 40, b, 12, "middle", GREEN if base else GREY, "bold" if base else "normal", True)
        if i < 3:
            s.line(160, y + 52, 160, y + 76, BLUE, 2.2, arrow=True)
            s.text(172, y + 69, "calls", 10.5, "start", BLUE, italic=True)
        s.line(272, y + 26, 364, y + 26, "#cfc8b8", 1.2, dash="4 3")
        s.rect(366, y + 4, 224, 44, F_AMB, AMB, 8, 2)
        s.text(478, y + 32, res[i], 14, "middle", INK, "bold", True)
        if i > 0:
            s.line(478, y + 4, 478, y - 26, GREEN, 2.4, arrow=True)
    s.text(310, 358, "Stack depth grows to 4 frames, then shrinks; the last call made is the first to finish (LIFO).", 12, "middle", GREY, italic=True)
    return s.render()


def memory_map():
    s = Svg("memory_map", 620, 384, "Program memory layout from high to low addresses: stack, unused gap, heap, BSS, data and text segments, with what each holds")
    segs = [("Stack", 20, 70, F_BLUE, BLUE, "auto variables, function parameters,\nreturn addresses  (grows downward)"),
            ("unused gap", 90, 44, PAPER, "#c9c3b5", ""),
            ("Heap", 134, 56, F_PUR, PUR, "malloc / calloc memory\n(Module 2; grows upward)"),
            ("BSS", 190, 48, F_AMB, AMB, "global & static variables with\nno initialiser (start as 0)"),
            ("Data", 238, 48, F_GREEN, GREEN, "global & static variables with\nan initial value"),
            ("Text (code)", 286, 48, F_GREY, GREY, "machine instructions of your\nfunctions; read-only")]
    for name, y, h, f, c, note in segs:
        dash = "5 3" if name == "unused gap" else None
        s.rect(40, y, 200, h, f, c, 0, 2, dash)
        s.text(140, y + h / 2 + 5, name, 14, "middle", c if name != "unused gap" else GREY, "bold")
        if note:
            s.text(262, y + h / 2 - 4, note, 11.5, "start", INK)
    s.line(18, 24, 18, 330, GREY, 1.6, arrow=True)
    s.text(8, 14, "high", 10.5, "start", GREY, italic=True); s.text(8, 350, "low addresses", 10.5, "start", GREY, italic=True)
    s.line(60, 34, 60, 78, BLUE, 2, arrow=True)
    s.line(60, 188, 60, 146, PUR, 2, arrow=True)
    s.text(310, 378, "Where a variable lives decides its default value and how long it survives (see storage classes, 9.2).", 11.5, "middle", GREY, italic=True)
    return s.render()


def scope_nesting():
    s = Svg("scope_nesting", 620, 360, "Nested scopes: a global x = 1, main's x = 2 and an inner block's x = 3; each inner x hides the outer one only inside its own braces")
    s.rect(8, 8, 604, 344, F_GREY, GREY, 10, 2)
    s.text(22, 30, "file scope:   int x = 1;   (global, visible from here to end of file)", 13, "start", INK, "bold", True)
    s.rect(24, 52, 220, 110, F_ACC, ACC, 8, 2)
    s.text(36, 74, "void f(void) {", 12.5, "start", mono=True)
    s.text(36, 96, '   printf("%d", x);', 12.5, "start", mono=True)
    s.text(36, 118, "}", 12.5, "start", mono=True)
    s.text(134, 148, "prints 1  (sees the global)", 12, "middle", ACC, "bold")
    s.rect(262, 52, 334, 290, F_BLUE, BLUE, 8, 2)
    s.text(274, 74, "int main(void) {   int x = 2;", 12.5, "start", mono=True)
    s.rect(282, 92, 294, 118, F_AMB, AMB, 8, 2)
    s.text(294, 114, "{   int x = 3;", 12.5, "start", mono=True)
    s.text(294, 136, '    printf("%d", x);', 12.5, "start", mono=True)
    s.text(294, 158, "}", 12.5, "start", mono=True)
    s.text(429, 192, "prints 3  (inner x hides the outer one)", 12, "middle", AMB, "bold")
    s.text(274, 236, 'printf("%d", x);', 12.5, "start", mono=True)
    s.text(274, 256, "prints 2  (inner block has ended)", 12, "start", BLUE, "bold")
    s.text(274, 284, "f();", 12.5, "start", mono=True)
    s.text(274, 304, "prints 1  (f cannot see main's x)", 12, "start", ACC, "bold")
    s.text(274, 330, "}", 12.5, "start", mono=True)
    s.text(24, 200, "Rule: a name refers to the\nNEAREST enclosing declaration.", 12, "start", GREY, italic=True)
    s.text(24, 250, "Visibility = which names the\ncompiler lets you use here.", 12, "start", GREY, italic=True)
    return s.render()


def lifetime_timeline():
    s = Svg("lifetime_timeline", 620, 330, "Timeline of four variables over a program run: a global is alive and visible throughout, a local of main is hidden inside f, f's auto local exists only during calls, and f's static local lives throughout but is visible only inside f")
    X0, X1 = 150, 600
    calls = [(250, 320), (430, 500)]
    s.text(X0, 18, "program starts", 11, "start", GREY, italic=True); s.text(X1, 18, "program ends", 11, "end", GREY, italic=True)
    for a, b in calls:
        s.rect(a, 28, b - a, 214, F_GREY, "#cfc8b8", 0, 1, "4 3")
        s.text((a + b) / 2, 42, "f() running", 11, "middle", GREY, italic=True)
    rows = [("global  g", "alive + visible everywhere", [(X0, X1, True)], BLUE),
            ("main's  m", "alive in main, NOT visible inside f", [(X0, 250, True), (250, 320, False), (320, 430, True), (430, 500, False), (500, X1, True)], GREEN),
            ("f's auto  a", "created at each call, destroyed at return", [(250, 320, True), (430, 500, True)], ACC),
            ("f's static  s", "alive the whole run, visible only in f", [(X0, 250, False), (250, 320, True), (320, 430, False), (430, 500, True), (500, X1, False)], PUR)]
    for i, (name, note, segs, col) in enumerate(rows):
        y = 56 + i * 46
        s.text(10, y + 17, name, 12.5, "start", INK, "bold", True)
        for a, b, vis in segs:
            s.rect(a, y, b - a, 24, col if vis else PAPER, col, 4, 1.8, None if vis else "5 3")
        s.text(X0, y + 38, note, 10.5, "start", GREY, italic=True)
    s.rect(150, 268, 20, 16, BLUE, BLUE, 3); s.text(178, 281, "alive and visible", 11.5, "start")
    s.rect(330, 268, 20, 16, PAPER, BLUE, 3, 1.8, "5 3"); s.text(358, 281, "alive but not visible here", 11.5, "start")
    s.text(310, 312, "Lifetime is about WHEN storage exists; scope/visibility is about WHERE the name can be used.", 11.5, "middle", GREY, italic=True)
    return s.render()


def build():
    return {f.__name__: f() for f in (call_flow, swap_value_ref, recursion_stack, memory_map, scope_nesting, lifetime_timeline)}
