import json
import re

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


def _edison_args(s):
    if not s:
        return "''"
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if c == "'":
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append("char(39)")
        elif o < 32 or o == 127:
            if buf:
                parts.append("'" + "".join(buf) + "'")
                buf = []
            parts.append(f"char({o})")
        else:
            buf.append(c)
    if buf:
        parts.append("'" + "".join(buf) + "'")
    return ", ".join(parts)


def emit_edison(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "module Main\n"
        "begin\n"
        f"  write({_edison_args(left)});\n"
        f"  write('{D}');\n"
        f"  write({_edison_args(right)})\n"
        "end.\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def _oct_words(s):
    b = s.encode("ascii")
    words = []
    for i in range(0, len(b), 4):
        chunk = b[i : i + 4]
        w = 0
        for j in range(4):
            val = chunk[j] if j < len(chunk) else 0
            w = (w << 9) | val
        words.append(f"{w:012o}")
    lines = []
    for i in range(0, len(words), 4):
        lines.append("         OCT    " + ",".join(words[i : i + 4]))
    return len(b), "\n".join(lines)


def emit_map(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    llen, loct = _oct_words(left)
    rlen, roct = _oct_words(right)
    lines = ["$IBMAP", "START    SYN    *"]
    if llen:
        lines += [
            "         TSX    $WRITE,4",
            "         PZE    0,4,0",
            "         DEC    LBUF",
            f"         DEC    {llen}",
        ]
    lines.append("         TSX    $COPYDATA,4")
    if rlen:
        lines += [
            "         TSX    $WRITE,4",
            "         PZE    0,4,0",
            "         DEC    RBUF",
            f"         DEC    {rlen}",
        ]
    lines.append("         HPR")
    if llen:
        lines.append("LBUF     SYN    *")
        lines.append(loct)
    if rlen:
        lines.append("RBUF     SYN    *")
        lines.append(roct)
    lines += ["         END    START", "$DATA", D]
    res = Source("\n".join(lines))
    res.raw = raw
    return res


def emit_kl0(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f"?- write('{_esc_sq(left)}'), write('{D}'), write('{_esc_sq(right)}').\n"
    res = Source(code)
    res.raw = raw
    return res


def emit_janus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'?- write("{_esc_c(left)}"), write("{D}"), write("{_esc_c(right)}").\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_bnf(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'<doc> ::= "{_esc_c(left)}" "{D}" "{_esc_c(right)}"\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_concertc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "#include <concert.h>\n"
        "int main() {\n"
        f'  printf("%s", "{_esc_c(left)}");\n'
        f'  printf("%s", "{D}");\n'
        f'  printf("%s", "{_esc_c(right)}");\n'
        "  return 0;\n"
        "}\n"
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "edison60022": emit_edison,
    "map60022": emit_map,
    "kl060022": emit_kl0,
    "janus60022": emit_janus,
    "bnf60022": emit_bnf,
    "concertc60022": emit_concertc,
}


def dyn(d, k):
    return d


def _split_marker(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    tok = "__EXP60022_SLOT__"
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
    "edison60022": [
        "Edison",
        "Modular concurrent imperative language with guarded if/while and val returns / CPython WASI",
    ],
    "map60022": [
        "MAP",
        "IBM 7090/7094 36-bit Macro Assembly Program and IBSYS IOCS / CPython WASI",
    ],
    "kl060022": [
        "KL0",
        "ICOT FGCS PSI sequential logic language with bind_hook and vectors / CPython WASI",
    ],
    "janus60022": [
        "Janus",
        "Concurrent constraint logic programming with ask-suspension and monotonic tells / CPython WASI",
    ],
    "bnf60022": [
        "BNF",
        "Backus-Naur Form context-free grammar derivation evaluator / CPython WASI",
    ],
    "concertc60022": [
        "Concert/C",
        "IBM distributed C with typed ports, process creation, send and receive / CPython WASI",
    ],
}

refs = {
    "edison60022": "pldb.io/concepts/edison.html",
    "map60022": "bitsavers.org/pdf/ibm/7090/C28-6311-2_7090_MAP.pdf",
    "kl060022": "en.wikipedia.org/wiki/KL0",
    "janus60022": "en.wikipedia.org/wiki/Janus_(concurrent_constraint_programming_language)",
    "bnf60022": "en.wikipedia.org/wiki/Backus%E2%80%93Naur_form",
    "concertc60022": "researchgate.net/publication/2427206_ConcertC_A_Language_for_Distributed_Programming",
}

tests = {
    "edison60022": [
        (
            "module GcdMod\n"
            "proc gcd(x, y: int): int\n"
            "begin\n"
            "  while x > y do x := x - y\n"
            "  else x < y do y := y - x\n"
            "  end;\n"
            "  val gcd := x\n"
            "end\n"
            "begin\n"
            "  write(gcd(48, 18))\n"
            "end.\n",
            "6",
        ),
        (
            "module StackMod\n"
            "const max = 4\n"
            "array stack[1 : max] (int)\n"
            "var lifo : stack; size : int\n"
            "*proc push(x : int)\n"
            "begin size := size + 1; lifo[size] := x end\n"
            "*proc pop(var x : int)\n"
            "begin x := lifo[size]; size := size - 1 end\n"
            "var a, b : int\n"
            "begin\n"
            "  size := 0; push(20); push(30); pop(a); pop(b);\n"
            "  write(a, ' ', b)\n"
            "end.\n",
            "30 20",
        ),
        (
            "module SyncMod\n"
            "var ready : bool; code : int\n"
            "begin\n"
            "  ready := false; code := 65;\n"
            "  cobegin\n"
            "    when ready do write(char(code + 1), int('A')) end\n"
            "  also\n"
            "    ready := true\n"
            "  end\n"
            "end.\n",
            "B65",
        ),
    ],
    "map60022": [
        (
            "$IBMAP\n"
            "* Sum 1..6 using TIX loop\n"
            "START    SYN    *\n"
            "         AXT    6,1\n"
            "         CLA    ZERO\n"
            "LOOP     SXA    TMP,1\n"
            "         ADD    TMP\n"
            "         TIX    LOOP,1,1\n"
            "         TSX    $WRTNUM,4\n"
            "         HPR\n"
            "ZERO     DEC    0\n"
            "TMP      BSS    1\n"
            "         END    START\n",
            "21",
        ),
        (
            "$IBMAP\n"
            "MUL2     MACRO  A,B\n"
            "         LDQ    A\n"
            "         MPY    B\n"
            "         XCA\n"
            "         END\n"
            "START    SYN    *\n"
            "         MUL2   SIX,SEVEN\n"
            "         TSX    $WRTNUM,4\n"
            "         HPR\n"
            "SIX      DEC    6\n"
            "SEVEN    DEC    7\n"
            "         END    START\n",
            "42",
        ),
        (
            "$IBMAP\n"
            "START    SYN    *\n"
            "         TSX    $WRITE,4\n"
            "         PZE    MSG,1,1\n"
            "         HPR\n"
            "MSG      BCI    1,HELLO \n"
            "         END    START\n",
            "HELLO ",
        ),
    ],
    "kl060022": [
        (
            "fact(0, 1) :- !.\n"
            "fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n"
            "?- fact(6, F), write(F).\n",
            "720",
        ),
        (
            "demo(X) :- bind_hook(X, write(fired)), X = 42, write(X).\n"
            "?- demo(A).\n",
            "fired42",
        ),
        (
            "?- new_vector(3, V0), set_vector_element(V0, 1, 99, V1), vector_element(V1, 1, E), write(E).\n",
            "99",
        ),
    ],
    "janus60022": [
        (
            "consumer(X) :- X = ok :: write(X).\n"
            "producer(Y) :- :: Y <- ok.\n"
            "?- consumer(C), producer(C).\n",
            "ok",
        ),
        (
            "map_double(In, Out) :- In = [] :: Out <- [].\n"
            "map_double(In, Out) :- In = [H|T] :: H2 is H * 2, Out <- [H2|T2], map_double(T, T2).\n"
            "print_list(L) :- L = [] :: true.\n"
            "print_list(L) :- L = [X] :: write(X).\n"
            "print_list(L) :- L = [X|R], R = [_|_] :: write(X), write(\",\"), print_list(R).\n"
            "?- map_double([2, 3, 4], Res), print_list(Res).\n",
            "4,6,8",
        ),
        (
            "classify(X, R) :- X < 0 :: R <- neg.\n"
            "classify(X, R) :- X >= 0 :: R <- pos.\n"
            "?- classify(-5, R1), classify(7, R2), write(R1), write(R2).\n",
            "negpos",
        ),
    ],
    "bnf60022": [
        (
            '<greet> ::= "hi " <who>\n'
            '<who> ::= "world" | "bnf"\n',
            "hi world\nhi bnf",
        ),
        (
            '<expr> ::= <num> "+" <num>\n'
            '<num> ::= "1" | "2"\n',
            "1+1\n1+2\n2+1\n2+2",
        ),
        (
            '<doc> ::= <a> <b>\n'
            '<a> ::= "A"\n'
            '<b> ::= "B"\n',
            "AB",
        ),
    ],
    "concertc60022": [
        (
            "#include <concert.h>\n"
            "typedef struct { int opcode; int val; } WorkMsg;\n"
            "process worker(port(WorkMsg) init_p) {\n"
            "  WorkMsg m;\n"
            "  receive(init_p, &m);\n"
            '  if (m.opcode == 1) { printf("%d", m.val * 2); }\n'
            "}\n"
            "int main() {\n"
            "  port(WorkMsg) p;\n"
            "  process w;\n"
            "  WorkMsg out;\n"
            "  w = create worker(&p);\n"
            "  out.opcode = 1;\n"
            "  out.val = 21;\n"
            "  send(p, &out);\n"
            "  return 0;\n"
            "}\n",
            "42",
        ),
        (
            "#include <concert.h>\n"
            "typedef struct { int v; } Msg;\n"
            "process echo(port(Msg) p) {\n"
            "  Msg m;\n"
            "  int i;\n"
            "  for (i = 0; i < 3; i++) {\n"
            "    receive(p, &m);\n"
            '    if (i > 0) { printf(" "); }\n'
            '    printf("%d", m.v * 10);\n'
            "  }\n"
            "}\n"
            "int main() {\n"
            "  port(Msg) ch;\n"
            "  process p;\n"
            "  Msg m;\n"
            "  p = create echo(&ch);\n"
            "  m.v = 1; send(ch, &m);\n"
            "  m.v = 2; send(ch, &m);\n"
            "  m.v = 3; send(ch, &m);\n"
            "  return 0;\n"
            "}\n",
            "10 20 30",
        ),
        (
            "#include <concert.h>\n"
            "int main() {\n"
            "  int s = 0;\n"
            "  int i = 1;\n"
            "  while (i <= 5) { s += i; i++; }\n"
            '  printf("sum=%d", s);\n'
            "  return 0;\n"
            "}\n",
            "sum=15",
        ),
    ],
}

bad = {
    "edison60022": "module Bad proc f: int begin x := 1 end begin f() end.",
    "map60022": "$IBMAP\nSTART CLA MISSING\n HPR\n END START\n",
    "kl060022": "?- 1 = 2.\n",
    "janus60022": "wait_val(X) :- X = 1 :: write(X).\n?- wait_val(Y).\n",
    "bnf60022": "<start> ::= <undefined>\n",
    "concertc60022": "#include <concert.h>\ntypedef struct { int v; } M;\nint main() { port(M) p; M m; receive(p, &m); return 0; }\n",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp60022a.py", k], tests[k], refs[k])
