D = "__INSERT_TABLE__"


class Source(str):
    pass


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _esc_quoted(s, quote='"'):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == quote:
            out.append("\\" + quote)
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


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _emit_stmt_dq(raw, prefix, suffix, k):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    parts.append(prefix + D + suffix)
    for ch in _chunk(right):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    return _make_source(raw, "".join(parts), k)


def emit_scrimshaw(raw):
    return _emit_stmt_dq(raw, 'WRITE "', '";\n', "scrimshaw63006")


def emit_shift(raw):
    return _emit_stmt_dq(raw, 'write("', '");\n', "shift63006")


def emit_sisal90(raw):
    return _emit_stmt_dq(raw, 'write("', '");\n', "sisal9063006")


def emit_sodas(raw):
    return _emit_stmt_dq(raw, 'WRITE "', '";\n', "sodas63006")


def emit_tksolver(raw):
    return _emit_stmt_dq(raw, 'WRITE "', '";\n', "tksolver63006")


def emit_tsl1(raw):
    return _emit_stmt_dq(raw, 'WRITE "', '";\n', "tsl163006")


def emit_uniform(raw):
    return _emit_stmt_dq(raw, 'WRITE "', '";\n', "uniform63006")


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted(
        {ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9}
    )

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + "a")
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    "scrimshaw63006": emit_scrimshaw,
    "shift63006": emit_shift,
    "sisal9063006": emit_sisal90,
    "sodas63006": emit_sodas,
    "tksolver63006": emit_tksolver,
    "tsl163006": emit_tsl1,
    "uniform63006": emit_uniform,
}

SPECS = {
    "scrimshaw63006": (
        "Scrimshaw",
        "Arnon 1993 tree pattern matching and structured document rewrite language (?var, ?*seq, RULE, MATCH) / CPython WASI",
        "https://pldb.io/concepts/scrimshaw.html",
        [
            (
                "LET doc = [MEMO [FROM \"Ada\"] [TO \"Bob\"] [BODY \"Check\" \"Specs\"]];\n"
                "MATCH [TO ?who] IN doc => ?who;\n",
                "Bob\n",
            ),
            (
                "RULE desugar: [ADD ?x [NEG ?y]] => [SUB ?x ?y];\n"
                "LET ast = [MUL [ADD a [NEG b]] [ADD c [NEG d]]];\n"
                "PRINT APPLY desugar TO ast;\n",
                "[MUL [SUB a b] [SUB c d]]\n",
            ),
            (
                "LET list_tree = [SEQ 1 2 3 4];\n"
                "MATCH [SEQ ?head ?*rest] IN list_tree => [REST ?*rest];\n",
                "[REST 2 3 4]\n",
            ),
            (
                emit_scrimshaw('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "LET d = [DOC [A 1]];\nMATCH [MISSING ?x] IN d => ?x;\n",
            "PRINT APPLY no_such_rule TO [A 1];\n",
        ],
    ),
    "shift63006": (
        "SHIFT",
        "UC Berkeley PATH SHIFT hybrid automata language with continuous ODE flows, RK4 integration and discrete transitions / CPython WASI",
        "https://pldb.io/concepts/shift.html",
        [
            (
                "type Tank {\n"
                "  state number level := 0;\n"
                "  discrete filling { level' = 2; }\n"
                "           holding { level' = 0; }\n"
                "  transition filling -> holding when level >= 4 do { level := 4; };\n"
                "}\n"
                "t := create(Tank);\n"
                "simulate 3 step 0.5;\n"
                "print(t.mode, \":\", t.level);\n",
                "holding:4\n",
            ),
            (
                "type Decay {\n"
                "  state number y := 1;\n"
                "  discrete run { y' = -y; }\n"
                "}\n"
                "d := create(Decay);\n"
                "simulate 1 step 0.1;\n"
                "print(d.y);\n",
                "0.3679\n",
            ),
            (
                "type Counter {\n"
                "  state number x := 0;\n"
                "  discrete up { x' = 1; }\n"
                "           down { x' = -1; }\n"
                "  transition up -> down when x >= 3;\n"
                "}\n"
                "c := create(Counter);\n"
                "simulate 4 step 1;\n"
                "print(c.mode, \":\", c.x);\n",
                "down:2\n",
            ),
            (
                emit_shift('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "x := create(MissingType);\n",
            "simulate 1 step 0;\n",
        ],
    ),
    "sisal9063006": (
        "SISAL 90",
        "SISAL 90/2.0 single-assignment functional dataflow language (for/cross, for initial, returns array/sum, let) / CPython WASI",
        "https://www.osti.gov/biblio/10119309",
        [
            (
                "type IntArr = array[integer];\n"
                "function sq_sum(n: integer returns integer)\n"
                "  for i in 1, n\n"
                "    v := i * i;\n"
                "  returns value of sum v\n"
                "  end for\n"
                "end function\n"
                "writeln(sq_sum(5));\n",
                "55\n",
            ),
            (
                "function fib(n: integer returns integer)\n"
                "  if n <= 1 then n\n"
                "  else\n"
                "    for initial\n"
                "      i := 1; a := 0; b := 1;\n"
                "    while i < n\n"
                "    repeat\n"
                "      i := old i + 1;\n"
                "      a := old b;\n"
                "      b := old a + old b;\n"
                "    returns value of b\n"
                "    end for\n"
                "  end if\n"
                "end function\n"
                "writeln(fib(7));\n",
                "13\n",
            ),
            (
                "function grid_sum(n: integer returns integer)\n"
                "  let arr := for i in 1, n cross j in 1, n\n"
                "               p := i * j;\n"
                "             returns array of p\n"
                "             end for\n"
                "  in arr[4] + array_size(arr)\n"
                "  end let\n"
                "end function\n"
                "writeln(grid_sum(3));\n",
                "11\n",
            ),
            (
                emit_sisal90('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "writeln(missing_fn(1));\n",
            "function f(x: integer returns integer) x end function\nwriteln(f(1, 2));\n",
        ],
    ),
    "sodas63006": (
        "SODAS",
        "Parnas & Darringer 1967 Structure Oriented Description And Simulation (SYSTEM, COMPONENT, REGISTER, CONNECT, CLOCK) / CPython WASI",
        "https://dblp.org/rec/conf/afips/ParnasD67",
        [
            (
                "SYSTEM Pipeline;\n"
                "  COMPONENT StageA {\n"
                "    REGISTER val := 1;\n"
                "    OUT sig = val * 2;\n"
                "    ON CLOCK { val := val + 1; }\n"
                "  }\n"
                "  COMPONENT StageB {\n"
                "    IN inp;\n"
                "    REGISTER acc := 0;\n"
                "    ON CLOCK { acc := acc + inp; }\n"
                "  }\n"
                "  CONNECT StageA.sig TO StageB.inp;\n"
                "ENDSYSTEM;\n"
                "SIMULATE 3 CYCLES;\n"
                "PRINT StageA.val, \":\", StageB.acc;\n",
                "4:12\n",
            ),
            (
                "SYSTEM Latch;\n"
                "  COMPONENT Toggle {\n"
                "    REGISTER q := 0;\n"
                "    ON CLOCK { IF q = 0 THEN { q := 1; } ELSE { q := 0; } }\n"
                "  }\n"
                "ENDSYSTEM;\n"
                "SIMULATE 5 CYCLES;\n"
                "PRINT Toggle.q;\n",
                "1\n",
            ),
            (
                "SYSTEM BitLogic;\n"
                "  COMPONENT ALU {\n"
                "    REGISTER a := 6;\n"
                "    REGISTER b := 3;\n"
                "    OUT res = (a & b) + (a ^ b);\n"
                "  }\n"
                "ENDSYSTEM;\n"
                "PRINT ALU.res;\n",
                "7\n",
            ),
            (
                emit_sodas('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "SYSTEM Bad; COMPONENT A { REGISTER x := 0; } CONNECT A.missing TO A.x; ENDSYSTEM;\n",
            "SIMULATE -1 CYCLES;\n",
        ],
    ),
    "tksolver63006": (
        "TK!Solver",
        "Software Arts TK!Solver declarative equation solver with algebraic backsolving, Newton-Raphson Guess and List solving / CPython WASI",
        "https://en.wikipedia.org/wiki/TK_Solver",
        [
            (
                "RULE: F = m * a;\n"
                "RULE: W = F * d;\n"
                "VAR W I = 100;\n"
                "VAR d I = 5;\n"
                "VAR m I = 4;\n"
                "VAR F O;\n"
                "VAR a O;\n"
                "SOLVE;\n"
                "PRINT F, \",\", a;\n",
                "20,5\n",
            ),
            (
                "RULE: x^2 + 3 * x = 10;\n"
                "VAR x G = 1;\n"
                "SOLVE;\n"
                "PRINT x;\n",
                "2\n",
            ),
            (
                "RULE: y = 2 * x + 1;\n"
                "VAR x L;\n"
                "VAR y O;\n"
                "LIST x = [1, 2, 3];\n"
                "SOLVE;\n"
                "PRINT y;\n",
                "[3, 5, 7]\n",
            ),
            (
                emit_tksolver('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "RULE: x + y = 10;\nSOLVE;\n",
            "RULE: x = 1;\nRULE: x = 2;\nSOLVE;\n",
        ],
    ),
    "tsl163006": (
        "TSL-1",
        "Stanford TSL-1 Task Sequencing Language (--| annotations, task/event 'Call/'Accept, precedes/followed_by trace verification) / CPython WASI",
        "https://foldoc.org/TSL-1",
        [
            (
                "--| task Producer, Consumer;\n"
                "--| event Put is Producer.Write'Call;\n"
                "--| event Get is Consumer.Read'Accept;\n"
                "--| constraint StrictOrder: always (Put precedes Get);\n"
                "TRACE:\n"
                "  Producer.Write'Call;\n"
                "  Consumer.Read'Accept;\n"
                "  Producer.Write'Call;\n"
                "  Consumer.Read'Accept;\n"
                "END TRACE;\n"
                "VERIFY;\n",
                "VERIFY PASS (1 constraints, 4 events)\n",
            ),
            (
                "task Client, Server;\n"
                "constraint Handshake: always (Client.Req'Call followed_by Server.Ack'Accept);\n"
                "constraint NoEarlyAck: never (Server.Ack'Accept precedes Client.Req'Call);\n"
                "TRACE:\n"
                "  Client.Req'Call;\n"
                "  Server.Ack'Accept;\n"
                "END TRACE;\n"
                "VERIFY;\n",
                "VERIFY PASS (2 constraints, 2 events)\n",
            ),
            (
                "task Worker;\n"
                "constraint Life: always (Worker'Start precedes Worker'Terminate);\n"
                "TRACE:\n"
                "  Worker'Start;\n"
                "  Worker'Terminate;\n"
                "END TRACE;\n"
                "VERIFY;\n",
                "VERIFY PASS (1 constraints, 2 events)\n",
            ),
            (
                emit_tsl1('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "task P, C;\nconstraint Bad: always (P.W'Call precedes C.R'Accept);\nTRACE: C.R'Accept; P.W'Call; END TRACE;\nVERIFY;\n",
            "task P;\nconstraint Missing: always (P.W'Call precedes UndefinedEv);\nVERIFY;\n",
        ],
    ),
    "uniform63006": (
        "UNIFORM",
        "Kenneth Kahn 1981 UNIFORM augmented-unification AI language unifying Lisp S-exprs, Prolog and Act 1 / CPython WASI",
        "https://ijcai.org/Proceedings/81-2/Papers/044.pdf",
        [
            (
                "FACT (append nil ?ys ?ys);\n"
                "RULE (append (cons ?x ?xs) ?ys (cons ?x ?zs)) IF (append ?xs ?ys ?zs);\n"
                "QUERY (append (cons a (cons b nil)) (cons c nil) ?out);\n",
                "?out=(cons a (cons b (cons c nil)))\n",
            ),
            (
                "FACT (append nil ?ys ?ys);\n"
                "RULE (append (cons ?x ?xs) ?ys (cons ?x ?zs)) IF (append ?xs ?ys ?zs);\n"
                "QUERY (append ?prefix (cons c nil) (cons a (cons c nil)));\n",
                "?prefix=(cons a nil)\n",
            ),
            (
                "QUERY (add 17 ?y 42);\n",
                "?y=25\n",
            ),
            (
                emit_uniform('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "UNIFY ?x (cons ?x nil);\n",
            "QUERY (no_such_relation 1 2);\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp63006a.py", k], tests, ref)
