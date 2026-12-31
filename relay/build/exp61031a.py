import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif ord(c) < 32 or ord(c) == 127:
            out.append(f"\\x{ord(c):02x}")
        else:
            out.append(c)
    return "".join(out)


def _esc_sq(s):
    out = []
    for c in s:
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif ord(c) < 32 or ord(c) == 127:
            out.append(f"\\x{ord(c):02x}")
        else:
            out.append(c)
    return "".join(out)


def emit_lo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f"?- write('{_esc_sq(left)}'), write('{D}'), write('{_esc_sq(right)}').\n"
    res = Source(code)
    res.raw = raw
    return res


def emit_descript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "emit($a, $b, $c): print($a + $b + $c);\n"
        f'emit("{_esc_c(left)}", "{D}", "{_esc_c(right)}");\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_dlg(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "<<\n"
        f'  printf("%s", "{_esc_c(left)}");\n'
        f'  printf("%s", "{D}");\n'
        f'  printf("%s", "{_esc_c(right)}");\n'
        ">>\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_cst(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_st = left.replace("'", "''")
    r_st = right.replace("'", "''")
    code = f"Transcript show: '{l_st}'; show: '{D}'; show: '{r_st}'.\n"
    res = Source(code)
    res.raw = raw
    return res


def emit_dualfcp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f"?- write('{_esc_sq(left)}'), write('{D}'), write('{_esc_sq(right)}').\n"
    res = Source(code)
    res.raw = raw
    return res


def _forc_write_lines(s):
    lines = []
    parts = s.split("\n")
    for p in parts[:-1]:
        lines.append(f"      WRITE(*,'(A)') '{p.replace(chr(39), chr(39)*2)}'")
    if parts[-1]:
        lines.append(f"      WRITE(*,'(A)',ADVANCE='NO') '{parts[-1].replace(chr(39), chr(39)*2)}'")
    return lines


def emit_forc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ["      PROGRAM WRAP"]
    lines.extend(_forc_write_lines(left))
    lines.append(f"      WRITE(*,'(A)',ADVANCE='NO') '{D}'")
    lines.extend(_forc_write_lines(right))
    lines.append("      END")
    res = Source("\n".join(lines) + "\n")
    res.raw = raw
    return res


def emit_cspozdc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "class WrapSpec\n"
        "chan out : String\n"
        f'main = out!"{_esc_c(left)}" -> out!"{D}" -> out!"{_esc_c(right)}" -> SKIP\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_jts(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "class WrapMain {\n"
        "  public static void main() {\n"
        f'    System.out.print("{_esc_c(left)}");\n'
        f'    System.out.print("{D}");\n'
        f'    System.out.print("{_esc_c(right)}");\n'
        "  }\n"
        "}\n"
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "lo61031": emit_lo,
    "descript61031": emit_descript,
    "dlg61031": emit_dlg,
    "cst61031": emit_cst,
    "dualfcp61031": emit_dualfcp,
    "forc61031": emit_forc,
    "cspozdc61031": emit_cspozdc,
    "jts61031": emit_jts,
}


def dyn(d, k):
    return d


def _split_marker(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    tok = "__EXP61031_SLOT__"
    while tok in a or tok in b:
        tok = "_" + tok + "_"
    return a, b, tok


def py_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'd = "{D}"\n'
        f"print({json.dumps(a + tok + b)}.replace({json.dumps(tok)}, d), end='')\n"
    )


def js_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'var d = "{D}";\n'
        f"std.out.puts({json.dumps(a + tok + b)}.split({json.dumps(tok)}).join(d));\n"
    )


labels = {
    "lo61031": [
        "L&O",
        "Logic and Objects: parametric labeled theories, inheritance and method dispatch / CPython WASI",
    ],
    "descript61031": [
        "Descript",
        "Syntax-transformation term rewriting with metavariables and fixed-point reduction / CPython WASI",
    ],
    "dlg61031": [
        "DLG",
        "PCCTS DFA-based lexical analyzer generator with #lexclass, #token NFA-to-DFA and actions / CPython WASI",
    ],
    "cst61031": [
        "ConcurrentSmalltalk",
        "Yokote-Tokoro Smalltalk-80 with async <- CBox futures and atomic objects / CPython WASI",
    ],
    "dualfcp61031": [
        "Dual FCP",
        "Committed-choice Flat Concurrent Prolog with flat guards and X? read-only suspension / CPython WASI",
    ],
    "forc61031": [
        "FORC",
        "The Force SPMD parallel Fortran with FORCE, SHARED, PRESCHED DO, CRITICAL and BARRIER / CPython WASI",
    ],
    "cspozdc61031": [
        "CSP-OZ-DC",
        "CSP process algebra, Object-Z Init/com schemas and Duration Calculus trace checks / CPython WASI",
    ],
    "jts61031": [
        "JTS",
        "Jakarta Tool Suite Jak AST tree constructors Expr{...}/Stmt{...} and $ escapes / CPython WASI",
    ],
}

refs = {
    "lo61031": "openlibrary.org/works/OL2664611W/Logic_and_objects",
    "descript61031": "github.com/jakobeha/descript-lang",
    "dlg61031": "antlr2.org/pccts133.html",
    "cst61031": "worldscientific.com/worldscibooks/10.1142/0998",
    "dualfcp61031": "en.wikipedia.org/wiki/Flat_Concurrent_Prolog",
    "forc61031": "researchgate.net/publication/24385781_Force_user's_manual_revised",
    "cspozdc61031": "pldb.io/concepts/csp-oz-dc.html",
    "jts61031": "cs.utexas.edu/~schwartz/ATS/Handouts/jts.pdf",
}

tests = {
    "lo61031": [
        (
            "train(S, Cl, Co) : {\n"
            "  colour(Cl).\n"
            "  speed(S).\n"
            "  journey_time(Dist, T) :- T is Dist / S.\n"
            "}\n"
            "?- train(50, blue, jp).journey_time(150, T), write(T).\n",
            "3",
        ),
        (
            "animal(Name) : {\n"
            "  speak :- write(Name), write(':hi').\n"
            "}\n"
            "dog(Name) : animal(Name) + {\n"
            "  kind :- write('dog').\n"
            "}\n"
            "?- dog(rex).kind, write(' '), dog(rex).speak.\n",
            "dog rex:hi",
        ),
        (
            "counter(Base) : {\n"
            "  add(X, R) :- R is Base + X.\n"
            "}\n"
            "?- counter(35).add(7, R), write(R).\n",
            "42",
        ),
    ],
    "descript61031": [
        (
            "add($a, $b): $a + $b;\n"
            "sq($x): $x * $x;\n"
            "add(sq(3), sq(4));\n",
            "25",
        ),
        (
            'wrap($s): "[" + $s + "]";\n'
            'pair($a, $b): wrap($a + ":" + $b);\n'
            'print(pair("ok", "42"));\n',
            "[ok:42]",
        ),
        (
            "fact(0): 1;\n"
            "fact($n): $n * fact($n - 1);\n"
            "fact(5);\n",
            "120",
        ),
    ],
    "dlg61031": [
        (
            "#lexclass START\n"
            '#token START "[0-9]+" << printf("N(%s)", yytext); >>\n'
            '#token START "[a-z]+" << printf("W(%s)", yytext); >>\n'
            '#token START "[ \\t\\n]+" << skip(); >>\n'
            "%%\n"
            "abc 123 xy\n",
            "W(abc)N(123)W(xy)",
        ),
        (
            "#lexclass START\n"
            '#token START "/\\*" << mode(COMMENT); >>\n'
            '#token START "[a-z]+" << echo(); >>\n'
            '#token START "[ \\n]+" << skip(); >>\n'
            "#lexclass COMMENT\n"
            '#token COMMENT "\\*/" << mode(START); >>\n'
            '#token COMMENT "." << skip(); >>\n'
            "%%\n"
            "hi /* ignore */ all\n",
            "hiall",
        ),
        (
            "#lexclass START\n"
            '#token START "a+|b" << printf("%s:", yytext); >>\n'
            '#token START " " << skip(); >>\n'
            "%%\n"
            "aaa b a",
            "aaa:b:a:",
        ),
    ],
    "cst61031": [
        (
            "Object subclass: #Worker instanceVariableNames: '' atomic.\n"
            "Worker >> double: n [\n"
            "  ^ n * 2\n"
            "].\n"
            "| w box1 box2 |\n"
            "w := Worker new.\n"
            "box1 := w <- double: 10.\n"
            "box2 := w <- double: 11.\n"
            "Transcript show: (box1 value + box2 value) printString.\n",
            "42",
        ),
        (
            "| sum |\n"
            "sum := 0.\n"
            "4 timesRepeat: [ sum := sum + 3 ].\n"
            "Transcript show: sum printString.\n",
            "12",
        ),
        (
            "Transcript show: 'hi'; show: ' '; show: (6 * 7) printString.\n",
            "hi 42",
        ),
    ],
    "dualfcp61031": [
        (
            "consume([]) :- true | true.\n"
            "consume([X|R]) :- integer(X) | write(X), write(':'), consume(R?).\n"
            "produce(N, S) :- N =:= 0 | S = [].\n"
            "produce(N, S) :- N > 0 | N1 is N - 1, S = [N|T], produce(N1, T).\n"
            "?- consume(Stream?), produce(3, Stream).\n",
            "3:2:1:",
        ),
        (
            "max2(X, Y, M) :- X >= Y | M = X.\n"
            "max2(X, Y, M) :- X < Y | M = Y.\n"
            "?- max2(14, 29, M), write(M).\n",
            "29",
        ),
        (
            "check(X) :- atom(X) | write(X).\n"
            "?- check(Y?), Y = ready.\n",
            "ready",
        ),
    ],
    "forc61031": [
        (
            "      PROGRAM SUMPAR\n"
            "C$    FORCE 4\n"
            "      INTEGER I, TOTAL\n"
            "C$    SHARED TOTAL\n"
            "      TOTAL = 0\n"
            "C$    BARRIER\n"
            "C$    PRESCHED DO\n"
            "      DO 10 I = 1, 8\n"
            "C$      CRITICAL\n"
            "        TOTAL = TOTAL + I\n"
            "C$      END CRITICAL\n"
            "   10 CONTINUE\n"
            "C$    END PRESCHED\n"
            "C$    BARRIER\n"
            "      IF (ME .EQ. 0) THEN\n"
            "        WRITE(*,'(A)',ADVANCE='NO') TOTAL\n"
            "      ENDIF\n"
            "      END\n",
            "36",
        ),
        (
            "      PROGRAM BRANCH\n"
            "      INTEGER A, B\n"
            "      A = 6\n"
            "      B = 7\n"
            "      IF (A * B .EQ. 42) THEN\n"
            "        WRITE(*,'(A)',ADVANCE='NO') 'ok42'\n"
            "      ELSE\n"
            "        WRITE(*,'(A)',ADVANCE='NO') 'no'\n"
            "      ENDIF\n"
            "      END\n",
            "ok42",
        ),
        (
            "      PROGRAM FACT\n"
            "      INTEGER I, F\n"
            "      F = 1\n"
            "      DO 20 I = 1, 5\n"
            "        F = F * I\n"
            "   20 CONTINUE\n"
            "      WRITE(*,'(A)',ADVANCE='NO') F\n"
            "      END\n",
            "120",
        ),
    ],
    "cspozdc61031": [
        (
            "class Counter\n"
            "chan inc : Int\n"
            "chan out : Int\n"
            "x : Int\n"
            "Init\n"
            "  x = 0\n"
            "com inc\n"
            "  x < 3\n"
            "  x' = x + 1\n"
            "main = inc -> inc -> out!x -> SKIP\n"
            "---\n"
            "ct(inc) <= 2\n",
            "2",
        ),
        (
            "class Trace\n"
            "chan a : Int\n"
            "chan b : Int\n"
            "main = a -> b -> a -> SKIP\n"
            "---\n"
            "ct(a) == 2\n",
            "a b a",
        ),
        (
            "class Choice\n"
            "chan tick : Int\n"
            "chan out : String\n"
            "n : Int\n"
            "Init\n"
            "  n = 1\n"
            "com tick\n"
            "  n > 5\n"
            'main = tick -> out!"no" -> SKIP | out!"yes" -> SKIP\n',
            "yes",
        ),
    ],
    "jts61031": [
        (
            "class Gen {\n"
            "  public static void main() {\n"
            "    int val = 21;\n"
            "    Expr e = Expr { $val * 2 };\n"
            '    System.out.print(ast_str(e) + "=" + eval(e));\n'
            "  }\n"
            "}\n",
            "(21 * 2)=42",
        ),
        (
            "class StmtGen {\n"
            "  public static void main() {\n"
            '    String msg = "hi";\n'
            "    Stmt s = Stmt { System.out.print($msg); };\n"
            "    eval(s);\n"
            "    eval(s);\n"
            "  }\n"
            "}\n",
            "hihi",
        ),
        (
            "class Loop {\n"
            "  public static void main() {\n"
            "    int sum = 0;\n"
            "    int i = 1;\n"
            "    while (i <= 4) { sum += i * i; i++; }\n"
            "    System.out.print(sum);\n"
            "  }\n"
            "}\n",
            "30",
        ),
    ],
}

bad = {
    "lo61031": "?- unknown_obj(1).foo(X).\n",
    "descript61031": "f($x): $missing; f(1);\n",
    "dlg61031": '#lexclass START\n#token START "[0-9]+" << echo(); >>\n%%\nabc\n',
    "cst61031": "Transcript show: unknownVar.\n",
    "dualfcp61031": "wait_ro(X) :- integer(X) | write(X).\n?- wait_ro(Y?).\n",
    "forc61031": "      PROGRAM BAD\n      WRITE(*,'(A)') UNDEFVAR\n      END\n",
    "cspozdc61031": "class Bad\nchan c : Int\nmain = c -> c -> SKIP\n---\nct(c) <= 1\n",
    "jts61031": "class Bad { public static void main() { System.out.print(missing); } }\n",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp61031a.py", k], tests[k], refs[k])
