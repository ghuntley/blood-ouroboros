D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_dq(s):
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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _make_source(raw, text):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    return res


def emit_purebasic(raw):
    left, right = raw.split(D)
    parts = ["OpenConsole()\n"]
    for ch in _chunk(left):
        parts.append('Print(~"' + _esc_dq(ch) + '")\n')
    parts.append('Print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('Print(~"' + _esc_dq(ch) + '")\n')
    parts.append("CloseConsole()\n")
    return _make_source(raw, "".join(parts))


def _basic_print_items(s, allow_double_quote=False):
    # Emit compact list of BASIC print expressions (strings and CHR$(n))
    items = []
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127 or (ch == '"' and not allow_double_quote):
            if buf:
                lit = "".join(buf)
                if allow_double_quote:
                    lit = lit.replace('"', '""')
                items.append('"' + lit + '"')
                buf = []
            items.append(f"CHR$({o})")
        else:
            buf.append(ch)
    if buf:
        lit = "".join(buf)
        if allow_double_quote:
            lit = lit.replace('"', '""')
        items.append('"' + lit + '"')
    return items


def emit_applebasic(raw):
    left, right = raw.split(D)
    parts = []
    lno = 10
    for ch in _chunk(left):
        for piece in _basic_print_items(ch, allow_double_quote=False):
            parts.append(f"{lno} PRINT {piece};\n")
            lno += 10
    parts.append(f'{lno} PRINT "{D}";\n')
    lno += 10
    for ch in _chunk(right):
        for piece in _basic_print_items(ch, allow_double_quote=False):
            parts.append(f"{lno} PRINT {piece};\n")
            lno += 10
    parts.append(f"{lno} END\n")
    return _make_source(raw, "".join(parts))


def emit_htbasic(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        for piece in _basic_print_items(ch, allow_double_quote=True):
            parts.append(f"OUTPUT {piece};\n")
    parts.append(f'OUTPUT "{D}";\n')
    for ch in _chunk(right):
        for piece in _basic_print_items(ch, allow_double_quote=True):
            parts.append(f"OUTPUT {piece};\n")
    parts.append("END\n")
    return _make_source(raw, "".join(parts))


def emit_stratego(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('<put-stdout> "' + _esc_dq(ch) + '"')
    stmts.append('<put-stdout> "' + D + '"')
    for ch in _chunk(right):
        stmts.append('<put-stdout> "' + _esc_dq(ch) + '"')
    text = "module out\nstrategies\n  main = " + " ; ".join(stmts) + "\n"
    return _make_source(raw, text)


def emit_swrl(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('OUTPUT("' + _esc_dq(ch) + '")\n')
    parts.append('OUTPUT("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('OUTPUT("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, "".join(parts))


def emit_andorraprolog(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(':- initialization(write("' + _esc_dq(ch) + '")).\n')
    parts.append(':- initialization(write("' + D + '")).\n')
    for ch in _chunk(right):
        parts.append(':- initialization(write("' + _esc_dq(ch) + '")).\n')
    return _make_source(raw, "".join(parts))


def emit_qlambda(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(princ "' + _esc_dq(ch) + '")\n')
    parts.append('(princ "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(princ "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, "".join(parts))


def emit_symlisp(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(emit "' + _esc_dq(ch) + '")\n')
    parts.append('(emit "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(emit "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, "".join(parts))


def _wrap_common(t):
    assert t.count(D) == 1
    assert t.isascii()
    left, right = t.split(D)
    marker = "@@W66005"
    while marker in t:
        marker += "Z"
    ctrl = sorted({ord(ch) for ch in t if ord(ch) < 32 and ch not in ("\n", "\r", "\t")} | ({127} if "\x7f" in t else set()))

    def encode_half(s):
        s = (
            s.replace("\\", marker + "b")
            .replace('"', marker + "d")
            .replace("'", marker + "q")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "String.fromCharCode(34)"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"String.fromCharCode({o})"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    "purebasic66005": (
        "PureBasic",
        "PureBasic structured compiled BASIC (.i/.s types, Procedure/EndProcedure, Structure, Select/Case, OpenConsole) / CPython WASI",
        "https://www.purebasic.com/documentation/",
        emit_purebasic,
        [
            (
                "Structure Pair\n"
                "  k.s\n"
                "  v.i\n"
                "EndStructure\n"
                "Procedure.i SumRange(a.i, b.i)\n"
                "  Protected acc.i = 0\n"
                "  Protected i.i\n"
                "  For i = a To b\n"
                "    acc = acc + i * i\n"
                "  Next\n"
                "  ProcedureReturn acc\n"
                "EndProcedure\n"
                "OpenConsole()\n"
                "Define p.Pair\n"
                'p\\k = "PB"\n'
                "p\\v = SumRange(1, 4)\n"
                'Print(p\\k + ":" + Str(p\\v))\n'
                "CloseConsole()\n",
                "PB:30",
            ),
            (
                "OpenConsole()\n"
                "x.i = 2\n"
                "Select x\n"
                "  Case 1\n"
                '    PrintN("ONE")\n'
                "  Case 2\n"
                '    PrintN("TWO")\n'
                "  Default\n"
                '    PrintN("OTHER")\n'
                "EndSelect\n"
                "CloseConsole()\n",
                "TWO\n",
            ),
            (
                "OpenConsole()\n"
                's.s = UCase("alpha-beta")\n'
                'Print(Left(s, 5) + ":" + Str(Len(s)))\n'
                "CloseConsole()\n",
                "ALPHA:10",
            ),
        ],
        [
            "OpenConsole()\nPrint(1 / 0)\n",
            "OpenConsole()\nPrint(missingVar)\n",
            "Procedure Bad(\n",
        ],
    ),
    "applebasic66005": (
        "Apple BASIC",
        "Steve Wozniak Apple Integer BASIC (16-bit signed ints, MOD, # not-equal, 1-indexed S$(a,b), GOSUB/POP) / CPython WASI",
        "https://en.wikipedia.org/wiki/Integer_BASIC",
        emit_applebasic,
        [
            (
                "10 REM INTEGER BASIC FACTORIAL & MOD\n"
                "20 LET S = 0\n"
                "30 FOR I = 1 TO 6\n"
                "40 IF I MOD 2 = 0 THEN LET S = S + I\n"
                "50 NEXT I\n"
                '60 PRINT "SUM=";S\n'
                "70 END\n",
                "SUM=12\n",
            ),
            (
                "10 DIM A$(20)\n"
                '20 LET A$ = "APPLEII"\n'
                '30 IF A$ # "ZERO" THEN PRINT A$(1,5);":";LEN(A$);\n'
                "40 END\n",
                "APPLE:7",
            ),
            (
                "10 GOSUB 100\n"
                '20 PRINT "DONE";\n'
                "30 END\n"
                "100 GOSUB 200\n"
                '110 PRINT "SKIP";\n'
                "120 RETURN\n"
                "200 PRINT \"OK-\";\n"
                "210 POP\n"
                "220 RETURN\n",
                "OK-DONE",
            ),
        ],
        [
            "10 LET X = 40000\n20 END\n",
            "10 PRINT 5 / 0\n20 END\n",
            "PRINT 123\n",
        ],
    ),
    "htbasic66005": (
        "HTBasic",
        "TransEra HTBasic / HP Rocky Mountain BASIC (! comments, MAT matrix ops, SUB/DEF FN, SELECT/CASE, OUTPUT) / CPython WASI",
        "https://en.wikipedia.org/wiki/HTBasic",
        emit_htbasic,
        [
            (
                "! Rocky Mountain BASIC matrix addition\n"
                "OPTION BASE 1\n"
                "INTEGER A(2,2), B(2,2), C(2,2)\n"
                "A(1,1) = 1\n"
                "A(1,2) = 2\n"
                "A(2,1) = 3\n"
                "A(2,2) = 4\n"
                "MAT B = IDN\n"
                "MAT C = A + B\n"
                'OUTPUT C(1,1);":";C(2,2);\n'
                "END\n",
                "2:5",
            ),
            (
                "DEF FNSq(X)\n"
                "  RETURN X * X\n"
                "FNEND\n"
                "SUB Show(N)\n"
                "  SELECT N\n"
                "    CASE 9\n"
                '      DISP "NINE"\n'
                "    CASE ELSE\n"
                '      DISP "OTHER"\n'
                "  END SELECT\n"
                "SUBEND\n"
                "CALL Show(FNSq(3))\n"
                "END\n",
                "NINE\n",
            ),
            (
                'S$ = TRIM$("  hp-rmb  ")\n'
                'OUTPUT UPC$(S$);"#";LEN(S$);\n'
                "END\n",
                "HP-RMB#6",
            ),
        ],
        [
            "OUTPUT 1 / 0\nEND\n",
            "OUTPUT UnknownVar\nEND\n",
            "SUB Broken\n",
        ],
    ),
    "stratego66005": (
        "Stratego/XT",
        "Stratego/XT program transformation & term-rewriting language (constructors, rules, <+, ;, innermost/topdown) / CPython WASI",
        "https://strategoxt.org/",
        emit_stratego,
        [
            (
                "module arith\n"
                "signature constructors\n"
                "  Add : Term * Term -> Term\n"
                "  Mul : Term * Term -> Term\n"
                "  Int : Int -> Term\n"
                "rules\n"
                "  Eval : Add(Int(a), Int(b)) -> Int(<add> (a, b))\n"
                "  Eval : Mul(Int(a), Int(b)) -> Int(<mul> (a, b))\n"
                "strategies\n"
                "  main =\n"
                "    !Add(Mul(Int(3), Int(4)), Int(5)) ;\n"
                "    innermost(Eval) ;\n"
                "    write-to-string ;\n"
                "    put-stdout\n",
                "Int(17)",
            ),
            (
                "module listx\n"
                "rules\n"
                "  Inc : x -> <add> (x, 1)\n"
                "  Show : [] -> \"EMPTY\"\n"
                "  Show : [h | _] -> <conc-strings> (\"H=\", <int-to-string> h)\n"
                "strategies\n"
                "  main = ![4, 9] ; map(Inc) ; Show ; printnl\n",
                "H=5\n",
            ),
            (
                "module choice\n"
                "rules\n"
                "  Pos : x -> \"POS\" where <gt> (x, 0)\n"
                "  Neg : x -> \"NONPOS\"\n"
                "strategies\n"
                "  classify = Pos <+ Neg\n"
                "  main = !(-2) ; classify ; put-stdout\n",
                "NONPOS",
            ),
        ],
        [
            "module bad1\nstrategies\n  main = !<div > (1, 0)\n",
            "module bad2\nstrategies\n  main = !1 ; fail\n",
            "module bad3\n",
        ],
    ),
    "swrl66005": (
        "Semantic Web Rule Language",
        "W3C SWRL ontology rule language (ABox facts, ^ -> Horn rules, swrlb:* built-ins, QUERY/OUTPUT) / CPython WASI",
        "https://www.w3.org/Submission/SWRL/",
        emit_swrl,
        [
            (
                "Person(Alice)\n"
                "Person(Bob)\n"
                "hasParent(Alice, Bob)\n"
                "hasAge(Alice, 20)\n"
                "Person(?x) ^ hasAge(?x, ?a) ^ swrlb:greaterThanOrEqual(?a, 18) -> Adult(?x)\n"
                "Adult(?p) ^ hasParent(?p, ?par) -> AdultChild(?p, ?par)\n"
                "QUERY AdultChild(?c, ?p)\n",
                "c=Alice, p=Bob\n",
            ),
            (
                'Order(O1)\n'
                'price(O1, 15)\n'
                'qty(O1, 4)\n'
                'Order(?o) ^ price(?o, ?p) ^ qty(?o, ?q) ^ swrlb:multiply(?tot, ?p, ?q) -> total(?o, ?tot)\n'
                'QUERY total(O1, ?t)\n',
                "t=60\n",
            ),
            (
                'Tag(T1)\n'
                'label(T1, "swrl")\n'
                'Tag(?t) ^ label(?t, ?l) ^ swrlb:upperCase(?u, ?l) ^ swrlb:stringConcat(?out, ?u, "-OK") -> formatted(?t, ?out)\n'
                'QUERY formatted(T1, ?v)\n',
                "v=SWRL-OK\n",
            ),
        ],
        [
            "QUERY Bad(1, ?x\n",
            "A(1)\nA(?x) ^ swrlb:divide(?z, ?x, 0) -> B(?z)\n",
            "has(?x)\n",
        ],
    ),
    "andorraprolog66005": (
        "Andorra-Prolog",
        "Andorra-Prolog parallel logic language (Basic Andorra Model eager determinacy, | commit guards, is/2) / CPython WASI",
        "https://www.cs.bris.ac.uk/Research/Projects/andorra/",
        emit_andorraprolog,
        [
            (
                ":- parallel append/3.\n"
                "append([], Ys, Ys).\n"
                "append([X|Xs], Ys, [X|Zs]) :- append(Xs, Ys, Zs).\n"
                "classify(N, big) :- N > 10 | true.\n"
                "classify(N, small) :- N =< 10 | true.\n"
                ":- initialization((append([1, 2], [3], R), classify(15, C), write(C), write(':'), write(R))).\n",
                "big:[1,2,3]",
            ),
            (
                "choice(1).\n"
                "choice(2).\n"
                ":- initialization((choice(X), Y is X * 10, Y =:= 20, write(Y), nl)).\n",
                "20\n",
            ),
            (
                "fact_step(0, 1).\n"
                "fact_step(N, F) :- N > 0 | N1 is N - 1, fact_step(N1, F1), F is N * F1.\n"
                ":- initialization((fact_step(5, F), write(F))).\n",
                "120",
            ),
        ],
        [
            ":- initialization((X is 1 // 0)).\n",
            ":- initialization(fail).\n",
            "broken(X :- Y.\n",
        ],
    ),
    "qlambda66005": (
        "Qlambda",
        "Gabriel & McCarthy Qlambda queue-based multiprocessing Lisp (qlet, qlambda queues, wait, defun, format) / CPython WASI",
        "https://dl.acm.org/doi/10.1145/800055.802033",
        emit_qlambda,
        [
            (
                "(defun sq (x) (* x x))\n"
                "(qlet t ((a (sq 3)) (b (sq 4)))\n"
                '  (format t "~A+~A=~A" a b (+ a b)))\n',
                "9+16=25",
            ),
            (
                "(let ((worker (qlambda t (x) (* x 10))))\n"
                "  (let ((f1 (funcall worker 2))\n"
                "        (f2 (funcall worker 5)))\n"
                '    (format t "~D:~D~%" (wait f1) (wait f2))))\n',
                "20:50\n",
            ),
            (
                "(qlet :eager ((xs (mapcar (lambda (n) (+ n 1)) '(10 20 30))))\n"
                "  (princ (reduce #'+ xs)))\n" if False else
                "(qlet :eager ((xs (mapcar (lambda (n) (+ n 1)) (list 10 20 30))))\n"
                "  (princ (reduce + xs)))\n",
                "63",
            ),
        ],
        [
            "(princ (/ 1 0))\n",
            "(princ missing-sym)\n",
            "(defun bad (\n",
        ],
    ),
    "symlisp66005": (
        "Symmetric LISP",
        "Gelernter Symmetric LISP (mutual-visibility concurrent maps, alpha, dot/in lookup, fn, emit) / CPython WASI",
        "https://dl.acm.org/doi/10.1145/29650.29672",
        emit_symlisp,
        [
            (
                "; Mutual forward reference inside symmetric map\n"
                '((fn (m) (emit (concat m.label ":" (str m.total))))\n'
                ' [total: (+ a b), a: (* b 2), b: 7, label: "SYM"])\n',
                "SYM:21",
            ),
            (
                '((fn (rec) (in rec (print (+ x y))))\n'
                " (alpha (x (+ y 5)) (y 10)))\n",
                "25\n",
            ),
            (
                "((fn (m) (emit (str ((m.inc) 41))))\n"
                " [step: 1, inc: (fn () (fn (n) (+ n step)))])\n",
                "42",
            ),
        ],
        [
            "(emit (/ 1 0))\n",
            "[a: b, b: a]\n",
            "(emit missing)\n",
        ],
    ),
}


labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
wrap = {k: v[3] for k, v in SPECS.items()}
bad = {k: v[5] for k, v in SPECS.items()}


def register(reg):
    for k, v in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp66005a.py", k], v[4], v[2])
