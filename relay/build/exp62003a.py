import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, text: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    return res


def _esc_dq(s: str) -> str:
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


def _sq_parts(s: str, chr_fn: str):
    parts = []
    i = 0
    n = len(s)
    while i < n:
        o = ord(s[i])
        if 32 <= o < 127:
            j = i
            while j < n and 32 <= ord(s[j]) < 127:
                j += 1
            parts.append("'" + s[i:j].replace("'", "''") + "'")
            i = j
        else:
            parts.append(f"{chr_fn}({o})")
            i += 1
    return parts


def emit_purity(raw: str) -> Source:
    a, b = raw.split(D, 1)
    segs = []
    if a:
        segs.append('"' + _esc_dq(a) + '"')
    segs.append('"' + D + '"')
    if b:
        segs.append('"' + _esc_dq(b) + '"')
    return _make_source(raw, ":e Print (" + " ++ ".join(segs) + ")\n")


def emit_ladder(raw: str) -> Source:
    a, b = raw.split(D, 1)
    lines = []
    if a:
        lines.append(f'|--[ PRINT "{_esc_dq(a)}" ]--|')
    lines.append(f'|--[ PRINT "{D}" ]--|')
    if b:
        lines.append(f'|--[ PRINT "{_esc_dq(b)}" ]--|')
    return _make_source(raw, "\n".join(lines) + "\n")


def emit_pegasus(raw: str) -> Source:
    a, b = raw.split(D, 1)
    lines = []

    def add_seg(s: str):
        i = 0
        n = len(s)
        while i < n:
            o = ord(s[i])
            if 32 <= o < 127:
                j = i
                while j < n and 32 <= ord(s[j]) < 127:
                    j += 1
                lines.append("TEXT '" + s[i:j].replace("'", "''") + "'")
                i = j
            else:
                lines.append(f"PUNCH {o}")
                i += 1

    add_seg(a)
    lines.append(f"TEXT '{D}'")
    add_seg(b)
    lines.append("STOP")
    return _make_source(raw, "\n".join(lines) + "\n")


def emit_ellpack(raw: str) -> Source:
    a, b = raw.split(D, 1)
    exprs = _sq_parts(a, "CHAR") + [f"'{D}'"] + _sq_parts(b, "CHAR")
    code = "fortran.\n  WRITE(*,'(A)') " + " // ".join(exprs) + "\nend.\n"
    return _make_source(raw, code)


def emit_loopn(raw: str) -> Source:
    a, b = raw.split(D, 1)
    args = _sq_parts(a, "chr") + [f"'{D}'"] + _sq_parts(b, "chr")
    code = (
        "module Emit = begin\n"
        "  place go : integer with 1;\n"
        "  trans emit = begin\n"
        "    input x <- go;\n"
        "    action write(" + ", ".join(args) + ");\n"
        "  end;\n"
        "end;\n"
    )
    return _make_source(raw, code)


def _logic_write(raw: str, prefix: str) -> str:
    a, b = raw.split(D, 1)
    ctrls = sorted({ord(c) for c in a + b if ord(c) < 32 or ord(c) >= 127})
    cmap = {o: f"C{idx}" for idx, o in enumerate(ctrls)}
    goals = [f"char({o}, {cmap[o]})" for o in ctrls]

    def piece_args(s: str):
        res = []
        i = 0
        n = len(s)
        while i < n:
            o = ord(s[i])
            if 32 <= o < 127:
                j = i
                while j < n and 32 <= ord(s[j]) < 127:
                    j += 1
                res.append("'" + s[i:j].replace("'", "''") + "'")
                i = j
            else:
                res.append(cmap[o])
                i += 1
        return res

    wargs = piece_args(a) + [f"'{D}'"] + piece_args(b)
    goals.append("write(" + ", ".join(wargs) + ")")
    return prefix + " " + ", ".join(goals) + ".\n"


def emit_orlog(raw: str) -> Source:
    return _make_source(raw, _logic_write(raw, "?-"))


def emit_polka(raw: str) -> Source:
    return _make_source(raw, _logic_write(raw, ":-"))


def emit_rhet(raw: str) -> Source:
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(f'(princ "{_esc_dq(a)}")')
    parts.append(f'(princ "{D}")')
    if b:
        parts.append(f'(princ "{_esc_dq(b)}")')
    return _make_source(raw, "".join(parts) + "\n")


def _wrap_replace(t, is_js: bool) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    if is_js:
        return (
            "const d = "
            + json.dumps(D)
            + ";\n"
            + "std.out.puts("
            + json.dumps(a + mark + b)
            + ".split("
            + json.dumps(mark)
            + ").join(d));\n"
        )
    return (
        "d = "
        + json.dumps(D)
        + "\n"
        + "print("
        + json.dumps(a + mark + b)
        + ".replace("
        + json.dumps(mark)
        + ", d), end='')\n"
    )


def py_wrap(t) -> str:
    return _wrap_replace(t, False)


def js_wrap(t) -> str:
    return _wrap_replace(t, True)


labels = {
    "purity62003": [
        "Purity",
        "Phil Freeman total functional point-free language (FoldNat, Unfold, <f,g>, (f,g), composition, :e) / CPython WASI",
    ],
    "ladder62003": [
        "Ladder",
        "IEC 61131-3 ASCII Ladder Logic relay rungs ([ ], [\\], ( ), (L)/(U), parallel OR, CTU/ADD/EQU, PRINT) / CPython WASI",
    ],
    "pegasus62003": [
        "Pegasus AUTOCODE",
        "Clarke & Felton 1959 Ferranti Pegasus Autocode (v/n vars, labels, ^ jumps, EXP/SQRT, PRINT fmt, TEXT/PUNCH) / CPython WASI",
    ],
    "ellpack62003": [
        "Parallel ELLPACK",
        "Purdue //ELLPACK PDE problem-solving language (equation., boundary., grid., 5-point star solver, output., fortran.) / CPython WASI",
    ],
    "loopn62003": [
        "LOOPN",
        "Charles Lakos Object-Oriented Petri Nets (module, class inherit, place with tokens, trans input/when/output/action) / CPython WASI",
    ],
    "orlog62003": [
        "Orlog",
        "Jamil & Lakshmanan 1992 Deductive Object-Oriented Database (isa taxonomy, frame [attr->val], rules :-, overriding, ?-) / CPython WASI",
    ],
    "polka62003": [
        "Polka",
        "Andrew Davison 1991 Parlog OO concurrent logic language (Class::Method, spawn, <- messages, become, guards) / CPython WASI",
    ],
    "rhet62003": [
        "RHET",
        "Allen & Miller 1990 Univ. of Rochester KR system (define-type, define-context, assert, ground =, prove, Lisp escapes) / CPython WASI",
    ],
}

wrap = {
    "purity62003": emit_purity,
    "ladder62003": emit_ladder,
    "pegasus62003": emit_pegasus,
    "ellpack62003": emit_ellpack,
    "loopn62003": emit_loopn,
    "orlog62003": emit_orlog,
    "polka62003": emit_polka,
    "rhet62003": emit_rhet,
}

tests = {
    "purity62003": [
        (
            "data Iter = f => FoldNat <const $f One, $f>\n"
            "data Ackermann = FoldNat <const Succ, Iter>\n"
            ":e Ackermann (Succ (Succ Zero)) (Succ (Succ Zero))\n",
            "Succ (Succ (Succ (Succ (Succ (Succ (Succ Zero))))))\n",
        ),
        (
            "data Fib1 = FoldNat <const (Cons One (Cons One Empty)), (uncurry Cons) . ((uncurry Add) . (Head, Head . Tail), id)>\n"
            ":e Fib1 (Succ (Succ Zero))\n",
            "Cons (Succ (Succ (Succ Zero)), Cons (Succ (Succ Zero), Cons (Succ Zero, Cons (Succ Zero, Empty))))\n",
        ),
        (
            "data Iterate = f => FoldNat <const id, g => $g . $f>\n"
            "data FixN = f => FoldNat <const id, $f>\n"
            "data Sub = m => n => (Iterate Pred $n) $m\n"
            "data IsZero = <const True, const False> . UnNat\n"
            "data Eq = FoldNat <const IsZero, eq => n => IfThenElse (IsZero $n) False ($eq (Pred $n))>\n"
            "data step = gcd => n => m => IfThenElse (Eq $m $n) (Pair $m $n) (IfThenElse (Compare Leq $n $m) ($gcd (Sub $m $n) $n) ($gcd $m (Sub $n $m)))\n"
            "data gcd = FixN (gcd => uncurry (step (curry $gcd)))\n"
            ":e gcd (Succ (Succ (Succ Zero))) (Pair 12 18)\n",
            "(Succ (Succ (Succ (Succ (Succ (Succ Zero))))), Succ (Succ (Succ (Succ (Succ (Succ Zero))))))\n",
        ),
        (
            emit_purity('hi\\"\n' + D).replace(D, "purity"),
            'hi\\"\npurity',
        ),
    ],
    "ladder62003": [
        (
            "INPUT Start = 1\n"
            "INPUT Stop = 0\n"
            "SCAN 2\n"
            " --+----[ ]--+----[\\]----( )\n"
            "   |   Start |   Stop    Run\n"
            "   |         |\n"
            "   +----[ ]--+\n"
            "        Run\n\n"
            " -------[ Run ]----------( PRINT Run )\n",
            "11",
        ),
        (
            "INPUT Pulse = 1\n"
            "SCAN 4\n"
            "----[ Pulse ]----( CTU C1 3 )\n\n"
            "----[ C1 ]-------( Done )\n\n"
            "----[ Done ]-----( PRINT Done )\n"
            "----[\\ Done ]----( PRINT Done )\n",
            "0011",
        ),
        (
            "INPUT A = 5\n"
            "INPUT B = 7\n"
            "----[ EQU A 5 ]----( ADD A B Sum )\n\n"
            "----[ GRT Sum 10 ]----( PRINT Sum )\n",
            "12",
        ),
        (
            emit_ladder('a"b\\c\n' + D).replace(D, "PLC"),
            'a"b\\c\nPLC',
        ),
    ],
    "pegasus62003": [
        (
            "||||||||||||||| D N CALCULATION OF E ||||||||||\n"
            "J1.0\n"
            "v1 = 1.0\n"
            "v2 = 1.0\n"
            "v3 = 0.00001\n"
            "v4 = 1.0\n"
            "1) ^2, v3 > v2\n"
            "v2 = v2 / v4\n"
            "v1 = v1 + v2\n"
            "v4 = v4 + 1.0\n"
            "^1\n"
            "2) PRINT v1, 3026\n"
            "STOP (^0)\n",
            "2.71828\n",
        ),
        (
            "J1.0\n"
            "n1 = 1\n"
            "n2 = 5\n"
            "v1 = 1.0\n"
            "1) ^2, n1 > n2\n"
            "v(n1) = n1 * n1\n"
            "v1 = v1 + v(n1)\n"
            "n1 = n1 + 1\n"
            "^1\n"
            "2) PRINT v1, 1000\n"
            "PRINT SQRT(16), 1021\n"
            "STOP\n",
            "56\n4.00\n",
        ),
        (
            "n1 = 4\n"
            "v1 = EXP(0)\n"
            "TEXT 'VAL='\n"
            "PRINT v1, 1022\n"
            "STOP\n",
            "VAL=1.00\n",
        ),
        (
            emit_pegasus("a'b\n" + D).replace(D, "PEG"),
            "a'b\nPEG",
        ),
    ],
    "ellpack62003": [
        (
            "equation.\n"
            "  uxx + uyy = 0.0\n"
            "boundary.\n"
            "  u = x**2 - y**2 on x = 0.0\n"
            "  u = x**2 - y**2 on x = 1.0\n"
            "  u = x**2 - y**2 on y = 0.0\n"
            "  u = x**2 - y**2 on y = 1.0\n"
            "grid.\n"
            "  5 x points $ 5 y points\n"
            "discretization.\n"
            "  5 point star\n"
            "solution.\n"
            "  linpack band\n"
            "output.\n"
            "  u(0.5, 0.5)\n"
            "  max(u)\n"
            "end.\n",
            "u(0.5000,0.5000)=0.000000\nmax(u)=1.000000\n",
        ),
        (
            "equation.\n"
            "  uxx + uyy = 4.0\n"
            "boundary.\n"
            "  u = x**2 + y**2 on x = 0.0\n"
            "  u = x**2 + y**2 on x = 1.0\n"
            "  u = x**2 + y**2 on y = 0.0\n"
            "  u = x**2 + y**2 on y = 1.0\n"
            "grid.\n"
            "  5 x points $ 5 y points\n"
            "output.\n"
            "  u(0.5, 0.5) $ max(u)\n"
            "end.\n",
            "u(0.5000,0.5000)=0.500000\nmax(u)=2.000000\n",
        ),
        (
            "equation.\n"
            "  uxx + uyy = 0.0\n"
            "boundary.\n"
            "  u = 10.0 on x = 0.0\n"
            "  u = 10.0 on x = 1.0\n"
            "  uy = 0.0 on y = 0.0\n"
            "  u = 10.0 on y = 1.0\n"
            "grid.\n"
            "  4 x points $ 4 y points\n"
            "output.\n"
            "  min(u)\n"
            "end.\n",
            "min(u)=10.000000\n",
        ),
        (
            emit_ellpack("p'q\n" + D).replace(D, "PDE"),
            "p'q\nPDE",
        ),
    ],
    "loopn62003": [
        (
            "module ProducerConsumer = begin\n"
            "  type Item = class\n"
            "    tag : string;\n"
            "    val : integer;\n"
            "  end;\n"
            "  place ready : Item with Item('A', 10), Item('B', 20);\n"
            "  place done : integer;\n"
            "  trans process = begin\n"
            "    input it <- ready;\n"
            "    when it.val >= 10;\n"
            "    output done -> it.val * 2;\n"
            "    action write(it.tag, ':', it.val, ';');\n"
            "  end;\n"
            "  trans collect = begin\n"
            "    input v <- done;\n"
            "    action write('[', v, ']');\n"
            "  end;\n"
            "end;\n",
            "A:10;B:20;[20][40]",
        ),
        (
            "module Counter = begin\n"
            "  const LIMIT = 3;\n"
            "  place tick : integer with 1;\n"
            "  trans step = begin\n"
            "    input n <- tick;\n"
            "    when n <= LIMIT;\n"
            "    output tick -> n + 1;\n"
            "    action write(n);\n"
            "  end;\n"
            "end;\n",
            "123",
        ),
        (
            "module Inherit = begin\n"
            "  type Base = class id : integer; end;\n"
            "  type Ext = class inherit Base; label : string; end;\n"
            "  place p : Ext with Ext(7, 'ok');\n"
            "  trans t = begin\n"
            "    input e <- p;\n"
            "    action write(e.label, e.id);\n"
            "  end;\n"
            "end;\n",
            "ok7",
        ),
        (
            emit_loopn("x'y\n" + D).replace(D, "PN"),
            "x'y\nPN",
        ),
    ],
    "orlog62003": [
        (
            "manager isa employee.\n"
            "employee(e1)[salary -> 500].\n"
            "manager(m1)[salary -> 800, bonus -> 200].\n"
            "employee(X)[comp -> C] :- employee(X)[salary -> C].\n"
            "manager(X)[comp -> C] :- manager(X)[salary -> S, bonus -> B], C is S + B.\n"
            "?- employee(e1)[comp -> C1], employee(m1)[comp -> C2], write(C1, '/', C2).\n",
            "500/1000",
        ),
        (
            "edge(a, b).\n"
            "edge(b, c).\n"
            "path(X, Y) :- edge(X, Y).\n"
            "path(X, Z) :- edge(X, Y), path(Y, Z).\n"
            "?- path(a, c), not path(c, a), write('reach').\n",
            "reach",
        ),
        (
            "animal isa thing.\n"
            "bird isa animal.\n"
            "penguin isa bird.\n"
            "animal(X)[moves -> 'walk'] :- animal(X).\n"
            "bird(X)[moves -> 'fly'] :- bird(X).\n"
            "penguin(p1)[moves -> 'swim'].\n"
            "bird(b1)[tag -> 1].\n"
            "?- animal(b1)[moves -> M1], animal(p1)[moves -> M2], write(M1, '-', M2).\n",
            "fly-swim",
        ),
        (
            emit_orlog("o'k\n" + D).replace(D, "DB"),
            "o'k\nDB",
        ),
    ],
    "polka62003": [
        (
            "counter(V) :: inc(D) :- V1 is V + D : become counter(V1).\n"
            "counter(V) :: show :- write(V).\n"
            ":- spawn(counter(10), C), C <- inc(5), C <- inc(7), C <- show.\n",
            "22",
        ),
        (
            "ping(N) :: go(Other) :- N > 0 : write('A'), N1 is N - 1, Other <- go(self), become ping(N1).\n"
            "ping(0) :: go(_) :- write('!').\n"
            "pong(N) :: go(Other) :- N > 0 : write('B'), N1 is N - 1, Other <- go(self), become pong(N1).\n"
            "pong(0) :: go(_) :- write('.').\n"
            ":- spawn(ping(2), A), spawn(pong(2), B), A <- go(B).\n",
            "ABAB!",
        ),
        (
            "acc(S) :: push(X) :- S1 is S * 2 + X : become acc(S1).\n"
            "acc(S) :: emit :- write(S).\n"
            ":- spawn(acc(1), A), A <- push(3), A <- push(1), A <- emit.\n",
            "11",
        ),
        (
            emit_polka("p'k\n" + D).replace(D, "OO"),
            "p'k\nOO",
        ),
    ],
    "rhet62003": [
        (
            "(define-type entity)\n"
            "(define-type vehicle entity)\n"
            "(define-type train vehicle)\n"
            "(declare-instance e1 train)\n"
            "(declare-instance b1 entity)\n"
            "(assert (fast e1))\n"
            "(assert (fast b1))\n"
            "(assert (<- (express (?x vehicle)) (fast (?x vehicle))))\n"
            "(princ (prove (express e1)))\n"
            "(princ \":\")\n"
            "(princ (prove (express b1)))\n",
            "T:NIL",
        ),
        (
            "(define-context world1 BASE)\n"
            "(assert (at engine depot))\n"
            "(in-context world1)\n"
            "(assert (= depot station_a))\n"
            "(princ (prove (at engine station_a)))\n"
            "(in-context BASE)\n"
            "(princ \":\")\n"
            "(princ (prove (at engine station_a)))\n",
            "T:NIL",
        ),
        (
            "(assert (parent alice bob))\n"
            "(assert (parent bob carol))\n"
            "(assert (<- (anc ?x ?y) (parent ?x ?y)))\n"
            "(assert (<- (anc ?x ?z) (parent ?x ?y) (anc ?y ?z)))\n"
            "(princ (query ?w (anc alice ?w)))\n"
            "(princ (let ((k 6)) (* k (+ 3 4))))\n",
            "bob42",
        ),
        (
            emit_rhet('r"\\s\n' + D).replace(D, "KR"),
            'r"\\s\nKR',
        ),
    ],
}

bad = {
    "purity62003": [
        "data Bad = UnboundSymbol\n:e Bad\n",
        ":e (id\n",
        "data X = Zero\n",
    ],
    "ladder62003": [
        "----[ Unclosed ]---\n----[ MissingClose\n",
        "INPUT X = 1\n",
        "----[ ]----( )\n",
    ],
    "pegasus62003": [
        "v1 = 1\n^99\nSTOP\n",
        "v1 = 1 / 0\nSTOP\n",
        "UNKNOWN_OP 1\n",
    ],
    "ellpack62003": [
        "equation.\n  u = 0.0\nend.\n",
        "output.\n  max(u)\nend.\n",
        "bogus_segment.\n",
    ],
    "loopn62003": [
        "module Bad = begin trans t = begin input x <- missing_place; end; end;\n",
        "module Bad = begin place p : integer with 1 / 0; end;\n",
        "unclosed 'str\n",
    ],
    "orlog62003": [
        "a(1).\n",
        "?- a(X, broken\n",
        "?- X is 1 / 0.\n",
    ],
    "polka62003": [
        ":- spawn(c(1), C), C <- unknown_msg.\n",
        "c(1) :: m :- bad_syntax\n",
        "c(1) :: m.\n",
    ],
    "rhet62003": [
        "(prove (unclosed)\n",
        "(in-context missing_ctx)\n",
        "(unknown-form 1 2)\n",
    ],
}


def register(reg):
    urls = {
        "purity62003": "https://rosettacode.org/wiki/Category:Purity",
        "ladder62003": "https://en.wikipedia.org/wiki/Ladder_logic",
        "pegasus62003": "https://pldb.io/concepts/pegasus-autocode.html",
        "ellpack62003": "https://pldb.io/concepts/parallel-ellpack.html",
        "loopn62003": "https://www2.informatik.uni-hamburg.de/TGI/PetriNets/tools/db/loopn.html",
        "orlog62003": "https://pldb.io/concepts/orlog.html",
        "polka62003": "https://link.springer.com/chapter/10.1007/3-540-54444-5_93",
        "rhet62003": "https://pldb.io/concepts/rhet.html",
    }
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp62003a.py", k], tests[k], urls[k])
