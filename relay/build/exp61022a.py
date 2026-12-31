import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s: str) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _make_emit(prefix: str, suffix: str):
    def emit_fn(raw: str) -> Source:
        if not raw.isascii():
            raise ValueError("raw must be ASCII")
        if raw.count(D) != 1:
            raise ValueError("raw must contain __INSERT_TABLE__ exactly once")
        left, right = raw.split(D)
        prog = prefix + _esc_c(left) + D + _esc_c(right) + suffix
        src = Source(prog)
        src.raw = raw
        return src

    return emit_fn


def _find_mark(s: str) -> str:
    for i in range(1000):
        m = f"@@M{i}@@"
        if m not in s:
            return m
    raise RuntimeError("no marker found")


def py_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"print(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".replace({json.dumps(mark)}, {json.dumps(D)}), end='')\n"
    )


def js_wrap(t: str) -> str:
    a, b = t.split(D)
    mark = _find_mark(a + b)
    return (
        f"std.out.puts(({json.dumps(a)} + {json.dumps(mark)} + {json.dumps(b)})"
        f".split({json.dumps(mark)}).join({json.dumps(D)}));\n"
    )


SPECS = {
    "cdl61022": (
        "Computer Design Language",
        "ALGOL-like RTL with registers, bit-slices, phases and <- transfers / QuickJS",
        "dl.acm.org/doi/10.1145/365691.365702",
        _make_emit('display "', '";\n'),
        [
            (
                "register AC(1:8), PC(1:8);\n"
                "clock P1;\n"
                "AC <- 10;\n"
                "PC <- 32;\n"
                "P1: AC <- AC + PC;\n"
                'display "AC=", AC, " HI=", AC(5:8);\n',
                "AC=42 HI=2",
            ),
            (
                "register R(1:4);\n"
                "terminal T(1:4) = R + 1;\n"
                "R <- 14;\n"
                "repeat(3) { R <- R + 1; }\n"
                "if (T == 2) then (display R, \":\", T;);\n",
                "1:2",
            ),
            (
                "register A(1:8);\n"
                "A <- 0x5A;\n"
                "A(1:4) <- 0x3;\n"
                'display "val=", A;\n',
                "val=83",
            ),
            (
                _make_emit('display "', '";\n')("CDL\n__INSERT_TABLE__\nEND\n").replace(D, "deadbeefX01"),
                "CDL\ndeadbeefX01\nEND\n",
            ),
        ],
        [
            "AC <- 5;",
            'display 1 / 0;',
            "register A(1:40);",
            "if (1) then (display unknown_reg;);",
        ],
    ),
    "gpss61022": (
        "GPSS/360",
        "Discrete-event simulation with GENERATE, SEIZE/RELEASE, QUEUE, SAVEVALUE / QuickJS",
        "en.wikipedia.org/wiki/GPSS",
        _make_emit('SIMULATE\n  GENERATE 1,,1\n  WRITE "', '"\n  TERMINATE 1\n  START 1\nEND\n'),
        [
            (
                "SIMULATE\n"
                "  GENERATE 5,,3\n"
                "  QUEUE Line\n"
                "  SEIZE Cpu\n"
                "  DEPART Line\n"
                "  ADVANCE 2\n"
                "  RELEASE Cpu\n"
                "  SAVEVALUE Done+,1\n"
                "  TERMINATE 1\n"
                "  GENERATE 100,,1\n"
                "  PRINT X\n"
                "  PRINT ALL\n"
                "  TERMINATE 1\n"
                "  START 4\n"
                "END\n",
                "Done=3\nC1=100\n",
            ),
            (
                "SIMULATE\n"
                "  GENERATE 1,,5\n"
                "  SAVEVALUE Sum+,C1\n"
                "  TEST E,C1,5,SKIP\n"
                "  WRITE X$Sum\n"
                "SKIP TERMINATE 1\n"
                "  START 5\n"
                "END\n",
                "15",
            ),
            (
                "SIMULATE\n"
                "  GENERATE 2,,1\n"
                "  ASSIGN Amt,21\n"
                "  SAVEVALUE Res,P$Amt*2\n"
                "  WRITE X$Res\n"
                "  TERMINATE 1\n"
                "  START 1\n"
                "END\n",
                "42",
            ),
            (
                _make_emit('SIMULATE\n  GENERATE 1,,1\n  WRITE "', '"\n  TERMINATE 1\n  START 1\nEND\n')(
                    "GPSS\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "0123abcX"),
                "GPSS\n0123abcX\nOK\n",
            ),
        ],
        [
            "GENERATE 1\nTERMINATE 1\nSTART 1\nEND\n",
            "SIMULATE\nGENERATE 1,,1\nTRANSFER ,MISSING\nSTART 1\nEND\n",
            "SIMULATE\nGENERATE 1,,1\nRELEASE Ghost\nSTART 1\nEND\n",
            "SIMULATE\nGENERATE 1,,1\nTERMINATE 1\n",
        ],
    ),
    "handelc61022": (
        "Handel-C",
        "Hardware compilation C with par blocks, synchronous chan !/? and delay / QuickJS",
        "en.wikipedia.org/wiki/Handel-C",
        _make_emit('void main(void) {\n  printf("%s", "', '");\n}\n'),
        [
            (
                "chan int32 c;\n"
                "void main(void) {\n"
                "  int32 x = 0;\n"
                "  par {\n"
                "    { delay; c ! 21; }\n"
                "    { int32 v = 0; c ? v; x = v * 2; }\n"
                "  }\n"
                '  printf("%d", x);\n'
                "}\n",
                "42",
            ),
            (
                "chan uint8 q;\n"
                "void main(void) {\n"
                "  uint8 acc = 0;\n"
                "  par {\n"
                "    { uint8 i = 1; while (i <= 4) { q ! i; i++; delay; } }\n"
                "    { uint8 j = 0; uint8 t = 0; while (j < 4) { q ? t; acc += t; j++; } }\n"
                "  }\n"
                '  printf("%u", acc);\n'
                "}\n",
                "10",
            ),
            (
                "int32 sq(int32 n) { return n * n; }\n"
                "void main(void) {\n"
                "  int8 a = 250;\n"
                '  printf("%d:%d", a, sq(7));\n'
                "}\n",
                "-6:49",
            ),
            (
                _make_emit('void main(void) {\n  printf("%s", "', '");\n}\n')(
                    "HC\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "cafeX99"),
                "HC\ncafeX99\nOK\n",
            ),
        ],
        [
            "void main(void) { int32 x = 1 / 0; }",
            "chan int32 c; void main(void) { par { { c ! 1; } { delay; } } }",
            "void helper(void) { }",
            "void main(void) { unknown_var = 5; }",
        ],
    ),
    "hpl61022": (
        "HPL",
        "HP 9825 High-Level Programming Language with -> assign, implied mult and gsb / QuickJS",
        "hp9825.com/html/hpl.html",
        _make_emit('0: prt "', '"\n1: end\n'),
        [
            (
                "0: 3->X; 4->Y\n"
                "1: 2X+5Y->Z\n"
                '2: prt Z\n'
                "3: end\n",
                "26",
            ),
            (
                "0: 0->S\n"
                "1: for I=1 to 5\n"
                "2: S+I->S\n"
                "3: next I\n"
                "4: prt S\n"
                "5: end\n",
                "15",
            ),
            (
                "0: 7->A; gsb 10\n"
                "1: if B=14; gto 3\n"
                '2: prt "NO"; stop\n'
                '3: prt "OK", B\n'
                "4: end\n"
                "10: 2A->B; ret\n",
                "OK14",
            ),
            (
                _make_emit('0: prt "', '"\n1: end\n')("HPL\n__INSERT_TABLE__\nOK\n").replace(D, "89abX"),
                "HPL\n89abX\nOK\n",
            ),
        ],
        [
            "prt 1",
            "0: gto 99",
            "0: ret",
            "0: 1/0->A",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, *_) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: bad_list for k, (*_, bad_list) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp61022a_{k}.js"], tests, ref)
