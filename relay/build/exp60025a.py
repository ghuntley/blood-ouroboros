"""Build module for M4 Queue Expansion Lane 25 (part25.csv)."""
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "bruin60025": [
        "BRUIN",
        "Step-numbered interactive PL/I-JOSS hybrid / CPython WASI",
    ],
    "actone60025": [
        "ACT ONE",
        "Algebraic ADT specification and equational term rewriting / CPython WASI",
    ],
    "lsix60025": [
        "L6",
        "Low-level linked list, block heap and bit-field bug machine / CPython WASI",
    ],
    "constraints60025": [
        "CONSTRAINTS",
        "Bidirectional constraint propagation network / CPython WASI",
    ],
    "symbal60025": [
        "SYMBAL",
        "ALGOL-style symbolic polynomial algebra and differentiation / CPython WASI",
    ],
    "klerermay60025": [
        "Klerer-May System",
        "Two-dimensional spatial mathematical notation / CPython WASI",
    ],
}

refs = {
    "bruin60025": "en.wikipedia.org/wiki/Brown_University_Interactive_Language",
    "actone60025": "pldb.io/concepts/act-one.html",
    "lsix60025": "dl.acm.org/citation.cfm?id=365792",
    "constraints60025": "pldb.io/concepts/constraints.html",
    "symbal60025": "dl.acm.org/doi/10.1145/1086793.1086799",
    "klerermay60025": "en.wikipedia.org/wiki/Klerer-May_System",
}

tests = {
    "bruin60025": [
        (
            "1.1 SET F = 1\n"
            "1.2 FOR I = 1 BY 1 TO 5: DO STEP 2.1\n"
            "1.3 TYPE F\n"
            "1.4 STOP\n"
            "2.1 SET F = F * I\n",
            "120\n",
        ),
        (
            "1.1 SET X = 14\n"
            "1.2 IF X > 10, THEN TO STEP 1.4; ELSE TO STEP 1.6\n"
            '1.4 TYPE "BIG"\n'
            "1.5 STOP\n"
            '1.6 TYPE "SMALL"\n',
            "BIG\n",
        ),
        (
            "1.1 SET A(1) = 65\n"
            "1.2 SET A(2) = A(1) + 1\n"
            "1.3 TYPE CHAR(A(1)), CHAR(A(2));\n",
            "AB",
        ),
    ],
    "actone60025": [
        (
            "type Nat is\n"
            "  sorts nat\n"
            "  opns\n"
            "    zero : -> nat\n"
            "    succ : nat -> nat\n"
            "    plus : nat, nat -> nat\n"
            "  eqns\n"
            "    forall x, y : nat\n"
            "    ofsort nat\n"
            "      plus(zero, y) = y;\n"
            "      plus(succ(x), y) = succ(plus(x, y));\n"
            "endtype\n"
            "eval plus(succ(succ(zero)), succ(succ(succ(zero))))\n",
            "succ(succ(succ(succ(succ(zero)))))",
        ),
        (
            "type Stack is\n"
            "  sorts elem, stack\n"
            "  opns\n"
            "    a, b : -> elem\n"
            "    empty : -> stack\n"
            "    push : elem, stack -> stack\n"
            "    pop : stack -> stack\n"
            "    top : stack -> elem\n"
            "  eqns\n"
            "    forall x : elem, s : stack\n"
            "    ofsort stack\n"
            "      pop(push(x, s)) = s;\n"
            "    ofsort elem\n"
            "      top(push(x, s)) = x;\n"
            "endtype\n"
            "eval top(pop(push(a, push(b, empty))))\n",
            "b",
        ),
        (
            "type Choice is Bool\n"
            "  sorts val\n"
            "  opns\n"
            "    ok, fail : -> val\n"
            "    ite : bool, val, val -> val\n"
            "  eqns\n"
            "    forall x, y : val\n"
            "    ofsort val\n"
            "      ite(true, x, y) = x;\n"
            "      ite(false, x, y) = y;\n"
            "endtype\n"
            "eval ite(not(false), ok, fail)\n",
            "ok",
        ),
    ],
    "lsix60025": [
        (
            "FIELD VAL (0, 0, 17)\n"
            "FIELD NEXT (1, 0, 35)\n"
            "GET (A, 2)\n"
            "GET (B, 2)\n"
            "GET (C, 2)\n"
            "THEN (P, (A, VAL), 10), (P, (A, NEXT), B)\n"
            "THEN (P, (B, VAL), 20), (P, (B, NEXT), C)\n"
            "THEN (P, (C, VAL), 30), (P, (C, NEXT), 0)\n"
            "THEN (P, S, 0), (P, W, A)\n"
            "LOOP: IF (W, E, 0) THEN GO TO OUT\n"
            "THEN (A, S, (W, VAL)), (P, W, (W, NEXT))\n"
            "GO TO LOOP\n"
            "OUT: PRINT (D, S)\n"
            "DONE\n",
            "60",
        ),
        (
            "FIELD LO (0, 0, 17)\n"
            "FIELD HI (0, 18, 35)\n"
            "GET (A, 1)\n"
            "THEN (P, (A, LO), 65), (P, (A, HI), 7)\n"
            "PRINT (O, (A, LO))\n"
            "DONE\n",
            "101",
        ),
        (
            "FIELD CH (0, 0, 7)\n"
            "GET (A, 1)\n"
            "THEN (P, (A, CH), 79)\n"
            "PRINT (H, (A, CH))\n"
            "FREE (A)\n"
            "GET (B, 1)\n"
            "THEN (P, (B, CH), 75)\n"
            "PRINT (H, (B, CH))\n"
            "DONE\n",
            "OK",
        ),
    ],
    "constraints60025": [
        (
            "(constraint (c-f c f)\n"
            "  (cell u v w x y)\n"
            "  (multiplier c w u)\n"
            "  (multiplier v x u)\n"
            "  (adder v y f)\n"
            "  (constant 9 w)\n"
            "  (constant 5 x)\n"
            "  (constant 32 y))\n"
            "(cell c f)\n"
            "(c-f c f)\n"
            "(set-value c 25 user)\n"
            '(print f ",")\n'
            "(forget-value c user)\n"
            "(set-value f 212 user)\n"
            "(print c)\n",
            "77,100",
        ),
        (
            "(constraint (averager a b avg)\n"
            "  (cell s two)\n"
            "  (adder a b s)\n"
            "  (multiplier avg two s)\n"
            "  (constant 2 two))\n"
            "(cell x y m)\n"
            "(averager x y m)\n"
            "(set-value x 10 u1)\n"
            "(set-value m 25 u2)\n"
            "(print y)\n",
            "40",
        ),
        (
            "(cell v i r)\n"
            "(probe \"V\" v)\n"
            "(multiplier i r v)\n"
            "(set-value i 3 u1)\n"
            "(set-value r 14 u2)\n",
            "Probe: V = 42\n",
        ),
    ],
    "symbal60025": [
        (
            "BEGIN\n"
            "  F := (X + 1)**3;\n"
            "  G := DF(F, X);\n"
            "  WRITE(G);\n"
            "END;\n",
            "3*X**2 + 6*X + 3",
        ),
        (
            "BEGIN\n"
            "  P := X**2 / 2 + X / 3;\n"
            "  Q := SUBST(P, X = Y + 1);\n"
            "  WRITE(Q);\n"
            "END;\n",
            "1/2*Y**2 + 4/3*Y + 5/6",
        ),
        (
            "BEGIN\n"
            "  S := 0;\n"
            "  FOR K := 1 STEP 1 UNTIL 4 DO S := S + K * X**K;\n"
            "  WRITE(S);\n"
            "END;\n",
            "4*X**4 + 3*X**3 + 2*X**2 + X",
        ),
    ],
    "klerermay60025": [
        (
            "      3 + 5 * 9\n"
            "X =   ---------\n"
            "        2 + 4\n"
            "PRINT X;\n",
            "8",
        ),
        (
            "      4\n"
            "S =  SUM  I * I\n"
            "     I=1\n"
            "PRINT S;\n",
            "30",
        ),
        (
            "       3\n"
            "A =  2   + 1\n"
            "IF A > 8 TO 20\n"
            "PRINT 0\n"
            "STOP\n"
            "20: PRINT A;\n",
            "9",
        ),
    ],
}

bad = {
    "bruin60025": ["1.1 IF 1 > 0 THEN TO STEP 99.9\n", "1.1 SET =\n"],
    "actone60025": ["type Bad is sorts s opns f : -> unknown endtype\n", "eval missing(x)\n"],
    "lsix60025": ["GET (A, 1)\nFREE (A)\nPRINT (D, (A, X))\nDONE\n", "GO TO NOWHERE\n"],
    "constraints60025": [
        "(cell a b c) (adder a b c) (set-value a 2 u1) (set-value b 3 u2) (set-value c 6 u3)",
        "(cell x) (print x)",
    ],
    "symbal60025": ["BEGIN X := 1 / 0; END;", "BEGIN X := 1;"],
    "klerermay60025": ["X = -----\n    2\nPRINT X\n", "TO 999\n"],
}


def _split_runs_dq_char(s):
    """Split ASCII string into list of ("..." with "" for ") and CHAR(n) items."""
    items = []
    for part in re.split(r"([\x00-\x1f\x7f]+)", s):
        if not part:
            continue
        if ord(part[0]) < 32 or ord(part[0]) == 127:
            for c in part:
                items.append(f"CHAR({ord(c)})")
        else:
            items.append('"' + part.replace('"', '""') + '"')
    return items


def _split_runs_sq_char(s):
    """Split ASCII string into list of ('...' with '' for ') and CHAR(n) items."""
    items = []
    for part in re.split(r"([\x00-\x1f\x7f]+)", s):
        if not part:
            continue
        if ord(part[0]) < 32 or ord(part[0]) == 127:
            for c in part:
                items.append(f"CHAR({ord(c)})")
        else:
            items.append("'" + part.replace("'", "''") + "'")
    return items


def _c_escape(s):
    out = []
    for c in s:
        o = ord(c)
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError("raw must be ASCII containing __INSERT_TABLE__ exactly once")
    return raw.split(D)


def _wrap_source(raw, rendered):
    assert rendered.count(D) == 1 and rendered.isascii()
    t = Source(rendered)
    t.raw = raw
    return t


def _emit_bruin(raw):
    left, right = _check_raw(raw)
    items = _split_runs_dq_char(left) + [f'"{D}"'] + _split_runs_dq_char(right)
    lines = []
    step = 1
    for i in range(0, len(items), 120):
        lines.append(f"1.{step} TYPE " + ",".join(items[i : i + 120]) + ";")
        step += 1
    lines.append(f"1.{step} STOP")
    return _wrap_source(raw, "\n".join(lines) + "\n")


def _emit_actone(raw):
    left, right = _check_raw(raw)
    prog = (
        "type Relay is String\n"
        "  sorts relay\n"
        "  opns\n"
        "    join : string, string -> string\n"
        "  eqns\n"
        "    forall x, y : string\n"
        "    ofsort string\n"
        "      join(x, y) = concat(x, y);\n"
        "endtype\n"
        f'emit join("{_c_escape(left)}", join("{D}", "{_c_escape(right)}"))\n'
    )
    return _wrap_source(raw, prog)


def _emit_l6(raw):
    left, right = _check_raw(raw)

    def l6_items(s):
        out = []
        for part in re.split(r"([\x00-\x1f\x7f]+)", s):
            if not part:
                continue
            if ord(part[0]) < 32 or ord(part[0]) == 127:
                for c in part:
                    out.append(f"(H, {ord(c)})")
            else:
                out.append('(T, "' + part.replace('"', '""') + '")')
        return out

    items = l6_items(left) + [f'(T, "{D}")'] + l6_items(right)
    lines = ["PRINT " + ", ".join(items[i : i + 120]) for i in range(0, len(items), 120)]
    lines.append("DONE")
    return _wrap_source(raw, "\n".join(lines) + "\n")


def _emit_constraints(raw):
    left, right = _check_raw(raw)
    prog = (
        "(cell p t m q r)\n"
        f'(constant "{_c_escape(left)}" p)\n'
        f'(constant "{D}" t)\n'
        f'(constant "{_c_escape(right)}" q)\n'
        "(concat p t m)\n"
        "(concat m q r)\n"
        "(print r)\n"
    )
    return _wrap_source(raw, prog)


def _emit_symbal(raw):
    left, right = _check_raw(raw)
    items = _split_runs_sq_char(left) + [f"'{D}'"] + _split_runs_sq_char(right)
    stmts = ["BEGIN"]
    for i in range(0, len(items), 120):
        stmts.append("  WRITE(" + ",".join(items[i : i + 120]) + ");")
    stmts.append("END;")
    return _wrap_source(raw, "\n".join(stmts) + "\n")


def _emit_klerermay(raw):
    left, right = _check_raw(raw)
    items = _split_runs_dq_char(left) + [f'"{D}"'] + _split_runs_dq_char(right)
    lines = ["PRINT " + ",".join(items[i : i + 120]) + ";" for i in range(0, len(items), 120)]
    lines.append("STOP")
    return _wrap_source(raw, "\n".join(lines) + "\n")


wrap = {
    "bruin60025": _emit_bruin,
    "actone60025": _emit_actone,
    "lsix60025": _emit_l6,
    "constraints60025": _emit_constraints,
    "symbal60025": _emit_symbal,
    "klerermay60025": _emit_klerermay,
}


def dyn(d, k=None):
    return d


def _unique_tag(t):
    for cand in ("@TBL@", "~TBL~", "!TBL!", "^TBL^"):
        if cand not in t:
            return cand
    i = 0
    while True:
        cand = f"@T{i}@"
        if cand not in t:
            return cand
        i += 1


def py_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("py_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"d='{D}'\nprint({body!r}.replace({tag!r},d),end='')\n"


def _js_sq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def js_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("js_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"const d='{D}';std.out.puts('{_js_sq(body)}'.split('{tag}').join(d));\n"


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp60025a.py", k], tests[k], refs[k])
