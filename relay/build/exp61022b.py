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
    "lcf61022": (
        "Edinburgh LCF",
        "Milner LCF ML with let/letrec/letref, where, :=/! and closures / CPython WASI",
        "en.wikipedia.org/wiki/Logic_for_Computable_Functions",
        _make_emit('print_string "', '";;\n'),
        [
            (
                "letrec fact n = if n <= 1 then 1 else n * fact (n - 1);;\n"
                "print_int (fact 5);;\n",
                "120",
            ),
            (
                "letref acc = 10 in (\n"
                "  acc := !acc + 32;\n"
                "  print_int !acc\n"
                ");;\n",
                "42",
            ),
            (
                "let xs = 1 :: 2 :: [3; 4] in\n"
                'print_string ((itos (hd xs + length (tl xs))) ^ ":" ^ itos (f 5 where f = \\x. x * 2));;\n',
                "4:10",
            ),
            (
                _make_emit('print_string "', '";;\n')("LCF\n__INSERT_TABLE__\nOK\n").replace(D, "f00dX42"),
                "LCF\nf00dX42\nOK\n",
            ),
        ],
        [
            "print_int unknown_var;;",
            "print_int (1 / 0);;",
            "let x = 5 in;;",
            "hd [];;",
        ],
    ),
    "flpl61022": (
        "FLPL",
        "Fortran List Processing Language with XCONSF/XCARF/XCDRF and DO loops / CPython WASI",
        "dl.acm.org/doi/10.1145/321021.321022",
        _make_emit('PRINT "', '"\nEND\n'),
        [
            (
                "XS = LIST(10, 20, 30)\n"
                "YS = XCONSF(5, XCDRF(XS))\n"
                "PRINT YS, \":\", XCARF(XS)\n"
                "END\n",
                "(5 20 30):10",
            ),
            (
                "SUM = 0\n"
                "DO 10 I = 1, 5\n"
                "10 SUM = SUM + I\n"
                "IF (XEQF(SUM, 15)) PRINT SUM\n"
                "END\n",
                "15",
            ),
            (
                "A = XCONSF(1, NIL)\n"
                "PRINT XATOMF(A), XATOMF(42)\n"
                "END\n",
                "01",
            ),
            (
                _make_emit('PRINT "', '"\nEND\n')("FLPL\n__INSERT_TABLE__\nOK\n").replace(D, "1234abcdX"),
                "FLPL\n1234abcdX\nOK\n",
            ),
        ],
        [
            "PRINT 1",
            "X = XCARF(42)\nEND",
            "GOTO 99\nEND",
            "PRINT 1 / 0\nEND",
        ],
    ),
    "frenet61022": (
        "Frenetic",
        "SDN policy combinators (Filter/Forward/Modify/>>/+ ) and Select queries / CPython WASI",
        "frenetic-lang.org/",
        _make_emit('Print("', '")\n'),
        [
            (
                'p = (Filter(inPort == 1) >> Modify(outPort, 2)) + (Filter(inPort == 2) >> Forward(3))\n'
                'res = Apply(p, {inPort: 1, bytes: 64})\n'
                'Print(res[0]["outPort"])\n',
                "2",
            ),
            (
                'pkts = [{srcIP: "10.0.0.1", bytes: 100}, {srcIP: "10.0.0.2", bytes: 250}, {srcIP: "10.0.0.1", bytes: 50}]\n'
                'Print(Select(bytes).Where(srcIP == "10.0.0.1").Run(pkts))\n',
                "150",
            ),
            (
                'pkts = [{dstPort: 80}, {dstPort: 443}, {dstPort: 80}]\n'
                'Print(Select(counts).GroupBy(dstPort).Run(pkts))\n',
                "80:2,443:1",
            ),
            (
                _make_emit('Print("', '")\n')("FRN\n__INSERT_TABLE__\nOK\n").replace(D, "beef09X"),
                "FRN\nbeef09X\nOK\n",
            ),
        ],
        [
            "Print(missing_var)",
            "Filter(1 == 2",
            "Drop()",
            'Print("unterminated)',
        ],
    ),
    "if161022": (
        "IF1",
        "SISAL Intermediate Form 1 acyclic dataflow graph (T/G/N/E/L) / CPython WASI",
        "en.wikipedia.org/wiki/SISAL",
        _make_emit('T 1 Basic String\nG 0 "main"\nN 1 Print\nL 1 1 "', '"\n'),
        [
            (
                "T 1 Basic Integer\n"
                'G 0 "main"\n'
                "N 1 Plus\n"
                "N 2 Times\n"
                "N 3 Print\n"
                "L 1 1 3\n"
                "L 1 2 4\n"
                "E 1 1 2 1\n"
                "L 2 2 6\n"
                "E 2 1 3 1\n",
                "42",
            ),
            (
                "T 1 Basic Integer\n"
                'G 1 "triple"\n'
                "N 1 Times\n"
                "E 0 1 1 1\n"
                "L 1 2 3\n"
                "O 1 1\n"
                'G 0 "main"\n'
                "N 1 Call\n"
                "N 2 Print\n"
                "L 1 1 1\n"
                "L 1 2 21\n"
                "E 1 1 2 1\n",
                "63",
            ),
            (
                "T 1 Basic Integer\n"
                'G 0 "main"\n'
                "N 1 Greater\n"
                "N 2 If\n"
                "N 3 Print\n"
                "L 1 1 9\n"
                "L 1 2 4\n"
                "E 1 1 2 1\n"
                'L 2 2 "YES"\n'
                'L 2 3 "NO"\n'
                "E 2 1 3 1\n",
                "YES",
            ),
            (
                _make_emit('T 1 Basic String\nG 0 "main"\nN 1 Print\nL 1 1 "', '"\n')(
                    "IF1\n__INSERT_TABLE__\nOK\n"
                ).replace(D, "01abX"),
                "IF1\n01abX\nOK\n",
            ),
        ],
        [
            'G 1 "no_main"',
            'G 0 "cycle"\nN 1 Plus\nE 1 1 1 2',
            'G 0 "div0"\nN 1 Div\nL 1 1 1\nL 1 2 0',
            'G 0 "badop"\nN 1 BogusOp',
        ],
    ),
    "jfugue61022": (
        "JFugue",
        "Staccato MusicString notation with tempo, voices, instruments, chords and lyrics / CPython WASI",
        "en.wikipedia.org/wiki/JFugue",
        _make_emit('"', '"\n'),
        [
            (
                "T120 V0 I[Piano] C5q CmajH :SUMMARY\n",
                "V0@0[Piano]:60:500ms\nV0@500[Piano]:60+64+67:1000ms\n",
            ),
            (
                "T240 V1 I[Flute] Rq D5i. :SUMMARY\n",
                "V1@250[Flute]:62:188ms\n",
            ),
            (
                'T120 V0 C5q "Do" D5q "-Re"',
                "Do-Re",
            ),
            (
                _make_emit('"', '"\n')("JF\n__INSERT_TABLE__\nOK\n").replace(D, "99ffX"),
                "JF\n99ffX\nOK\n",
            ),
        ],
        [
            "T0 C5q",
            "V20 C5q",
            "NOT_A_NOTE_XYZ",
            '"unterminated lyric',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, *_) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: bad_list for k, (*_, bad_list) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp61022b.py", k], tests, ref)
