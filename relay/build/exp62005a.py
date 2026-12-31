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


def _lichenwang_items(s):
    items = []
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127 or ch == '"':
            if buf:
                items.append('"' + "".join(buf) + '"')
                buf.clear()
            items.append(f"CHR$({o})")
        else:
            buf.append(ch)
    if buf:
        items.append('"' + "".join(buf) + '"')
    return items


def emit_lichenwang(raw):
    left, right = raw.split(D)
    parts = []
    ln = 10
    for ch in _chunk(left):
        items = _lichenwang_items(ch)
        if items:
            parts.append(f"{ln} ? " + ";".join(items) + ";\n")
            ln += 10
    parts.append(f'{ln} ? "{D}";\n')
    ln += 10
    for ch in _chunk(right):
        items = _lichenwang_items(ch)
        if items:
            parts.append(f"{ln} ? " + ";".join(items) + ";\n")
            ln += 10
    parts.append(f"{ln} END\n")
    return _make_source(raw, "".join(parts))


def emit_maisie(raw):
    left, right = raw.split(D)
    parts = ["entity-type driver() {\n"]
    for ch in _chunk(left):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('  printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append("}\n")
    return _make_source(raw, "".join(parts))


def emit_microcode(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('OUT_STR="' + _esc_dq(ch) + '"\n')
    parts.append('OUT_STR="' + D + '"\n')
    for ch in _chunk(right):
        parts.append('OUT_STR="' + _esc_dq(ch) + '"\n')
    parts.append("HALT\n")
    return _make_source(raw, "".join(parts))


def emit_molog(raw):
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append('write("' + _esc_dq(ch) + '")')
    goals.append('write("' + D + '")')
    for ch in _chunk(right):
        goals.append('write("' + _esc_dq(ch) + '")')
    return _make_source(raw, "?- " + ", ".join(goals) + ".\n")


def emit_paraloge(raw):
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append('write("' + _esc_dq(ch) + '")')
    goals.append('write("' + D + '")')
    for ch in _chunk(right):
        goals.append('write("' + _esc_dq(ch) + '")')
    return _make_source(raw, "?- " + ", ".join(goals) + ".\n")


def emit_polylith(raw):
    left, right = raw.split(D)
    parts = ["system Emit is\nbegin\n"]
    for ch in _chunk(left):
        parts.append('  emit("' + _esc_dq(ch) + '");\n')
    parts.append('  emit("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  emit("' + _esc_dq(ch) + '");\n')
    parts.append("end;\n")
    return _make_source(raw, "".join(parts))


def emit_plunk(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    parts.append('emit "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('emit "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, "".join(parts))


def _rb_expr(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            if buf:
                parts.append('"' + "".join(buf).replace('"', '""') + '"')
                buf.clear()
            parts.append(f"Chr({o})")
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + "".join(buf).replace('"', '""') + '"')
    return " + ".join(parts) if parts else '""'


def emit_rbscript(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append("Print(" + _rb_expr(ch) + ")\n")
    parts.append('Print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append("Print(" + _rb_expr(ch) + ")\n")
    return _make_source(raw, "".join(parts))


def emit_rigel(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    parts.append('WRITE("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('WRITE("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, "".join(parts))


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    while marker in left or marker in right:
        marker += "#"
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    "lichenwang62005": (
        "Li-Chen Wang",
        "Palo Alto Tiny BASIC (A-Z, @(i) array, ?/#w PRINT, IF without THEN, FOR/NEXT, GOSUB/RETURN) / CPython WASI",
        "https://en.wikipedia.org/wiki/Tiny_BASIC",
        emit_lichenwang,
        [
            (
                "10 REM Sum squares via FOR/NEXT and @() array\n"
                "20 S = 0\n"
                "30 FOR I = 1 TO 4\n"
                "40 @(I) = I * I\n"
                "50 S = S + @(I)\n"
                "60 NEXT I\n"
                '70 ? "SUM=", S;\n'
                "80 END\n",
                "SUM= 30",
            ),
            (
                "10 A = 5\n"
                "20 GOSUB 100\n"
                "30 ? A;\n"
                "40 STOP\n"
                "100 IF A = 5 A = A * 3\n"
                "110 RETURN\n",
                "15",
            ),
            (
                '10 FOR K = 1 TO 3\n'
                '20 IF K # 2 ? K;\n'
                "30 NEXT K\n"
                "40 END\n",
                "13",
            ),
        ],
        [
            "10 PRINT 1 / 0\n",
            "10 GOTO 999\n",
            "10 RETURN\n",
        ],
    ),
    "maisie62005": (
        "Maisie",
        "UCLA C-based discrete-event simulation language (mtype, entity-type, invoke, wait, sclock) / CPython WASI",
        "https://doi.org/10.1109/32.277572",
        emit_maisie,
        [
            (
                "mtype req { int id; e_name reply_to; };\n"
                "mtype done { int ans; };\n"
                "entity-type server() {\n"
                "  int busy = 0;\n"
                "  while (busy < 2) {\n"
                "    wait {\n"
                "      mtype req(m) st (1) {\n"
                "        wait(10);\n"
                "        invoke m.reply_to.done(m.id * 10);\n"
                "        busy++;\n"
                "      }\n"
                "    }\n"
                "  }\n"
                "}\n"
                "entity-type driver() {\n"
                "  e_name s = new server();\n"
                "  int i;\n"
                "  for (i = 1; i <= 2; i++) {\n"
                "    invoke s.req(i, self);\n"
                "    wait {\n"
                "      mtype done(d) {\n"
                '        printf("t=%d:%d;", sclock(), d.ans);\n'
                "      }\n"
                "    }\n"
                "  }\n"
                "}\n",
                "t=10:10;t=20:20;",
            ),
            (
                "mtype ping { int v; };\n"
                "entity-type worker() {\n"
                "  wait {\n"
                "    mtype ping(p) st (p.v > 5) {\n"
                '      printf("HI=%d", p.v);\n'
                "    }\n"
                "  }\n"
                "}\n"
                "entity-type driver() {\n"
                "  e_name w = new worker();\n"
                "  invoke w.ping(2);\n"
                "  invoke w.ping(9);\n"
                "}\n",
                "HI=9",
            ),
            (
                "entity-type driver() {\n"
                "  int acc = 1;\n"
                "  int k = 1;\n"
                "  while (k <= 4) { acc = acc * k; k++; }\n"
                '  printf("F=%d", acc);\n'
                "}\n",
                "F=24",
            ),
        ],
        [
            "entity-type driver() { printf(\"%d\", 1 / 0); }\n",
            "entity-type driver() { wait(-5); }\n",
            "mtype x { int a; };\n",
        ],
    ),
    "microcode62005": (
        "Microcode",
        "Horizontal microassembler control-store simulator (ALU, REG_WRITE, MAR/MDR, COND branching) / CPython WASI",
        "https://en.wikipedia.org/wiki/Microassembler",
        emit_microcode,
        [
            (
                "; Sum 1..5 in R1 using R2 counter and Z_FLAG_SET branch\n"
                "DATA 0 5\n"
                "START: SRC1=ZERO, ALU=PASS_A, REG_WRITE=MAR\n"
                "MEM_READ=1\n"
                "SRC1=MDR, ALU=PASS_A, REG_WRITE=R2\n"
                "SRC1=ZERO, ALU=PASS_A, REG_WRITE=R1\n"
                "LOOP: SRC1=R1, SRC2=R2, ALU=ADD, REG_WRITE=R1\n"
                "SRC1=R2, ALU=DEC, REG_WRITE=R2, COND=Z_FLAG_SET, TARGET=DONE\n"
                "COND=NONE, NEXT=LOOP\n"
                "DONE: OUT_INT=R1, HALT\n",
                "15",
            ),
            (
                "EQU BASE 65\n"
                "SRC1=CONST, CONST=BASE, ALU=PASS_A, REG_WRITE=R0, OUT_CHAR=ALU\n"
                "SRC1=R0, CONST=1, SRC2=CONST, ALU=ADD, REG_WRITE=R0, OUT_CHAR=ALU\n"
                "HALT\n",
                "AB",
            ),
            (
                "SRC1=CONST, CONST=12, SRC2=CONST, ALU=PASS_A, REG_WRITE=MDR\n"
                "SRC1=CONST, CONST=7, ALU=PASS_A, REG_WRITE=MAR, MEM_WRITE=1\n"
                "SRC1=ZERO, ALU=PASS_A, REG_WRITE=MDR\n"
                "MEM_READ=1\n"
                "SRC1=MDR, CONST=3, SRC2=CONST, ALU=SHL, REG_WRITE=ACC, OUT_INT=ACC, HALT\n",
                "96",
            ),
        ],
        [
            "SRC1=BADREG, ALU=ADD, HALT\n",
            "COND=NONE, TARGET=MISSING\n",
            "ALU=UNKNOWN_OP, HALT\n",
        ],
    ),
    "molog62005": (
        "Molog",
        "Farinas del Cerro modal Prolog over Kripke worlds (K/T/S4/S5, []/box, <>/dia, [agent]) / CPython WASI",
        "https://pldb.io/concepts/molog.html",
        emit_molog,
        [
            (
                "modal(s4).\n"
                "world(w0).\nworld(w1).\nworld(w2).\n"
                "access(w0, w1).\naccess(w1, w2).\n"
                "at(w0, ok).\nat(w1, ok).\nat(w2, ok).\nat(w2, goal(42)).\n"
                "?- []ok, <>goal(X), write(X).\n",
                "42",
            ),
            (
                "modal(k).\n"
                "world(w0).\nworld(w1).\n"
                "access(alice, w0, w1).\n"
                "at(w1, secret(7)).\n"
                "?- [alice]secret(V), write(V).\n",
                "7",
            ),
            (
                "fact(3).\nfact(4).\n"
                "sum_sq(X, Y, Z) :- fact(X), fact(Y), X < Y, Z is X * X + Y * Y.\n"
                "?- sum_sq(A, B, R), write(R).\n",
                "25",
            ),
        ],
        [
            "modal(invalid_logic).\n?- true.\n",
            "world(w0).\n?- missing_pred.\n",
            "unclosed :- .\n",
        ],
    ),
    "paraloge62005": (
        "ParaLog_e",
        "Paraconsistent annotated evidential logic programming (tau lattice [mu, nu], Gc/Gct, Inconsistent) / CPython WASI",
        "https://pldb.io/concepts/paralog-e.html",
        emit_paraloge,
        [
            (
                "diagnosis(p1, flu) : [0.90, 0.10].\n"
                "diagnosis(p1, flu) : [0.20, 0.80].\n"
                "?- state(diagnosis(p1, flu)).\n",
                "Inconsistent(mu=0.90,nu=0.80,Gc=0.10,Gct=0.70)",
            ),
            (
                "symptom(p2, fever) : [0.90, 0.10].\n"
                "symptom(p2, cough) : [0.75, 0.20].\n"
                "alert(X) :-- symptom(X, fever):[0.80, 0.30], symptom(X, cough):[0.70, 0.30].\n"
                "?- eval(alert(p2)).\n",
                "True",
            ),
            (
                "sensor(s1) : [0.10, 0.85].\n"
                "?- eval(sensor(s1)), write('/'), eval(unknown_atom).\n",
                "False/Indeterminate",
            ),
        ],
        [
            "bad(x) : [1.5, 0.0].\n?- eval(bad(x)).\n",
            "p(1) : [0.8, 0.1].\n?- p(2).\n",
            "broken_fact.\n",
        ],
    ),
    "polylith62005": (
        "Polylith",
        "Purtilo Module Interconnection Language (module, export/import ports, bind, software bus) / CPython WASI",
        "https://pldb.io/concepts/polylith.html",
        emit_polylith,
        [
            (
                "module Double is\n"
                "  import inp : stream of int;\n"
                "  export outp : stream of int;\n"
                "  behavior\n"
                "    on inp(x) do\n"
                "      send outp(x * 2);\n"
                "    end;\n"
                "  end behavior;\n"
                "end Double;\n"
                "module Sink is\n"
                "  import inp : stream of int;\n"
                "  behavior\n"
                "    on inp(v) do\n"
                '      emit("V=" + v);\n'
                "    end;\n"
                "  end behavior;\n"
                "end Sink;\n"
                "system Pipe is\n"
                "  d : Double;\n"
                "  s : Sink;\n"
                "  bind d.outp to s.inp;\n"
                "  begin\n"
                "    send d.inp(21);\n"
                "  end\n"
                "end Pipe;\n",
                "V=42",
            ),
            (
                "module Gate is\n"
                "  import req : stream of int;\n"
                "  behavior\n"
                "    on req(n) do\n"
                "      if n > 5 then\n"
                '        emit("HIGH");\n'
                "      else\n"
                '        emit("LOW");\n'
                "      end if;\n"
                "    end;\n"
                "  end behavior;\n"
                "end Gate;\n"
                "system Check is\n"
                "  g : Gate;\n"
                "  begin\n"
                "    send g.req(3);\n"
                "    send g.req(8);\n"
                "  end\n"
                "end Check;\n",
                "LOWHIGH",
            ),
            (
                "system Direct is\n"
                "  begin\n"
                '    emit("BUS_OK");\n'
                "  end\n"
                "end Direct;\n",
                "BUS_OK",
            ),
        ],
        [
            "module A is export p : int; end A;\nmodule B is import q : string; end B;\nsystem S is a : A; b : B; bind a.p to b.q; begin end end S;\n",
            "system S is x : MissingMod; begin end end S;\n",
            "module Bad is\n",
        ],
    ),
    "plunk62005": (
        "Pλ⍵NK",
        "Functional Probabilistic NetKAT (lambda abstraction, packet filters/mods, ;, &, +[r]) / CPython WASI",
        "https://pldb.io/concepts/plunk.html",
        emit_plunk,
        [
            (
                "let route = \\p -> \\r -> (port <- p) +[r] (port <- 9)\n"
                "emit (run (if sw = 1 then route 2 0.75 else drop) {sw: 1, port: 0})\n",
                "{dst=0, port=2, src=0, sw=1}:0.7500; {dst=0, port=9, src=0, sw=1}:0.2500",
            ),
            (
                "let p1 = (sw = 1 ; port <- 4) & (sw = 1 ; port <- 5)\n"
                "emit (run p1 {sw: 1, port: 0})\n",
                "{dst=0, port=4, src=0, sw=1}:1.0000; {dst=0, port=5, src=0, sw=1}:1.0000",
            ),
            (
                "let add = \\x -> \\y -> x + y\n"
                "emit (add 19 23)\n",
                "42",
            ),
        ],
        [
            "emit (run ((port <- 1) +[1.5] drop) {sw: 1})\n",
            "emit undefined_var\n",
            "let x = (1 +\n",
        ],
    ),
    "rbscript62005": (
        "rbscript",
        "REALbasic Script / XojoScript (Dim, Sub/Function, If/For/While/Select Case, Print, Mid/Chr) / CPython WASI",
        "https://pldb.io/concepts/rbscript.html",
        emit_rbscript,
        [
            (
                "Function Fact(n As Integer) As Integer\n"
                "  If n <= 1 Then\n"
                "    Return 1\n"
                "  End If\n"
                "  Return n * Fact(n - 1)\n"
                "End Function\n"
                "Print(Str(Fact(5)))\n",
                "120",
            ),
            (
                "Dim s As String = \"\"\n"
                "For i As Integer = 1 To 4\n"
                "  Select Case i\n"
                "  Case 2\n"
                '    s = s + "B"\n'
                "  Case Else\n"
                "    s = s + Str(i)\n"
                "  End Select\n"
                "Next\n"
                "Print(s)\n",
                "1B34",
            ),
            (
                'Dim msg As String = "XojoScript"\n'
                'Print(Mid(msg, 5, 6) + ":" + Str(Len(msg)))\n',
                "Script:10",
            ),
        ],
        [
            "x = 10\n",
            "Print(1 / 0)\n",
            "If 1 = 1 Then\n",
        ],
    ),
    "rigel62005": (
        "Rigel",
        "Rowe & Schoens 1979 UC Berkeley database language (RELATION, VIEW/UPDATE translation, FOR..IN) / CPython WASI",
        "https://dl.acm.org/doi/10.1145/582095.582107",
        emit_rigel,
        [
            (
                "RELATION emp (id : INTEGER, name : STRING, sal : INTEGER);\n"
                'INSERT INTO emp VALUES (1, "Ada", 40);\n'
                'INSERT INTO emp VALUES (2, "Bob", 70);\n'
                "VIEW high AS SELECT id, name, sal FROM emp WHERE sal > 50\n"
                "  UPDATE (new_e, old_e) BEGIN\n"
                "    REPLACE emp SET sal = new_e.sal WHERE id = old_e.id;\n"
                "  END;\n"
                "REPLACE high SET sal = 95 WHERE id = 2;\n"
                "FOR r IN emp WHERE r.sal > 50 DO\n"
                '  WRITE(r.name, "=", r.sal);\n'
                "END;\n",
                "Bob=95",
            ),
            (
                "RELATION items (k : INTEGER, v : INTEGER);\n"
                "INSERT INTO items VALUES (1, 10);\n"
                "INSERT INTO items VALUES (2, 20);\n"
                "INSERT INTO items VALUES (3, 30);\n"
                "DELETE FROM items WHERE k = 2;\n"
                "WRITE(COUNT(items), \":\", COUNT(items WHERE v > 15));\n",
                "2:1",
            ),
            (
                "LET x = 6 * 7;\n"
                "IF x = 42 THEN\n"
                '  WRITE("OK:", x);\n'
                "ELSE\n"
                '  WRITE("NO");\n'
                "END;\n",
                "OK:42",
            ),
        ],
        [
            "INSERT INTO missing VALUES (1);\n",
            "RELATION t (a : INTEGER);\nINSERT INTO t VALUES (1, 2);\n",
            "WRITE(1 / 0);\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp62005a.py", k], tests, ref)
