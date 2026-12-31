D = "__INSERT_TABLE__"


class Source(str):
    pass


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _esc_quoted(s, quote):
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


def emit_chronologmc(raw):
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append("write('" + _esc_quoted(ch, "'") + "')")
    goals.append("write('" + D + "')")
    for ch in _chunk(right):
        goals.append("write('" + _esc_quoted(ch, "'") + "')")
    return _make_source(raw, "?- " + ",\n   ".join(goals) + ".\n", "chronologmc61003")


def emit_cogent(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '";\n')
    return _make_source(raw, "".join(parts), "cogent61003")


def emit_dal(raw):
    left, right = raw.split(D)
    parts = ["CONNECT TO local;\n"]
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '";\n')
    parts.append('WRITE "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '";\n')
    parts.append("DISCONNECT;\n")
    return _make_source(raw, "".join(parts), "dal61003")


def emit_detab(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '".\n')
    parts.append('WRITE "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('WRITE "' + _esc_quoted(ch, '"') + '".\n')
    return _make_source(raw, "".join(parts), "detab61003")


def _emit_sq_segments(s, str_fmt, chr_fmt):
    out = []
    buf = []

    def flush():
        if buf:
            out.append(str_fmt("".join(buf).replace("'", "''")))
            buf.clear()

    for ch in s:
        o = ord(ch)
        if (o < 32 and ch not in ("\n", "\r", "\t")) or o >= 127:
            flush()
            out.append(chr_fmt(o))
        else:
            buf.append(ch)
    flush()
    return out


def emit_dmap(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        segs = _emit_sq_segments(ch, lambda txt: f"'{txt}'", lambda code: f"CHAR({code})")
        if segs:
            stmts.append("OUTPUT " + ", ".join(segs) + " $")
    stmts.append(f"OUTPUT '{D}' $")
    for ch in _chunk(right):
        segs = _emit_sq_segments(ch, lambda txt: f"'{txt}'", lambda code: f"CHAR({code})")
        if segs:
            stmts.append("OUTPUT " + ", ".join(segs) + " $")
    stmts.append("END $")
    return _make_source(raw, "\n".join(stmts) + "\n", "dmap61003")


def emit_elisa(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Write "' + _esc_quoted(ch, '"') + '";\n')
    parts.append('Write "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('Write "' + _esc_quoted(ch, '"') + '";\n')
    return _make_source(raw, "".join(parts), "elisa61003")


def emit_fidil(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_quoted(ch, '"') + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_quoted(ch, '"') + '");\n')
    return _make_source(raw, "".join(parts), "fidil61003")


def emit_fork95(raw):
    left, right = raw.split(D)
    parts = ["void main() {\nseq {\n"]
    for ch in _chunk(left):
        parts.append('printf("%s", "' + _esc_quoted(ch, '"') + '");\n')
    parts.append('printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('printf("%s", "' + _esc_quoted(ch, '"') + '");\n')
    parts.append("}\n}\n")
    return _make_source(raw, "".join(parts), "fork9561003")


def emit_iscript(raw):
    left, right = raw.split(D)
    parts = ["<%\n"]
    for ch in _chunk(left):
        parts.append('Response.Write("' + _esc_quoted(ch, '"') + '");\n')
    parts.append('Response.Write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('Response.Write("' + _esc_quoted(ch, '"') + '");\n')
    parts.append("%>")
    return _make_source(raw, "".join(parts), "iscript61003")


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
    "chronologmc61003": emit_chronologmc,
    "cogent61003": emit_cogent,
    "dal61003": emit_dal,
    "detab61003": emit_detab,
    "dmap61003": emit_dmap,
    "elisa61003": emit_elisa,
    "fidil61003": emit_fidil,
    "fork9561003": emit_fork95,
    "iscript61003": emit_iscript,
}

SPECS = {
    "chronologmc61003": (
        "ChronologMC",
        "Chronolog(MC) discrete linear-time temporal logic with first, next, invariant rules and at/until queries / CPython WASI",
        "https://pldb.io/concepts/chronologmc.html",
        [
            (
                "first light(green).\n"
                "next light(amber) :- light(green).\n"
                "next light(red) :- light(amber).\n"
                "next light(green) :- light(red).\n"
                "?- until(4, light(C)).\n",
                "t=0: C=green\nt=1: C=amber\nt=2: C=red\nt=3: C=green\nt=4: C=amber\n",
            ),
            (
                "first fib(0, 1).\n"
                "next fib(B, C) :- fib(A, B), C is A + B.\n"
                "?- at(5, fib(X, Y)).\n",
                "X=5, Y=8\n",
            ),
            (
                "first active(node1).\n"
                "always backup(node2).\n"
                "next ready(node2) :- active(node1), backup(node2).\n"
                "?- at(1, ready(N), not active(N)).\n",
                "N=node2\n",
            ),
            (
                emit_chronologmc("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        [
            "first p(1).\n?- at(3, p(X)).\n",
            "?- unknown_pred(X).\n",
        ],
    ),
    "cogent61003": (
        "COGENT",
        "Reynolds 1965 COGENT syntax-directed compiler, BNF productions, recursive generators and analytical assignment / CPython WASI",
        "https://foldoc.org/COGENT",
        [
            (
                "expr ::= INT '+' INT | INT ;\n"
                "GENERATOR eval(n) {\n"
                "  ANALYZE n {\n"
                "    CASE expr(A, B) => { RETURN A + B; }\n"
                "    CASE expr(A) => { RETURN A; }\n"
                "  }\n"
                "}\n"
                "tree = PARSE expr FROM \"17 + 25\";\n"
                "PRINT eval(tree);\n",
                "42\n",
            ),
            (
                "GENERATOR sumlist(xs) {\n"
                "  ANALYZE xs {\n"
                "    CASE [] => { RETURN 0; }\n"
                "    CASE [H | T] => { RETURN H + sumlist(T); }\n"
                "  }\n"
                "}\n"
                "nums = [3, 4, 5, 6];\n"
                "PRINT sumlist(nums);\n",
                "18\n",
            ),
            (
                "[A, B | Rest] = [10, 20, 30, 40];\n"
                "PRINT A + B + LEN(Rest);\n",
                "32\n",
            ),
            (
                emit_cogent('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "expr ::= INT ;\nt = PARSE expr FROM \"not_an_int\";\n",
            "[X, Y] = [1];\n",
        ],
    ),
    "dal61003": (
        "Data Access Language",
        "Apple Data Access Language (CL/1) procedural SQL with CONNECT, tables, cursors and PRINT/WRITE / CPython WASI",
        "https://en.wikipedia.org/wiki/Data_Access_Language",
        [
            (
                "CONNECT TO main_db;\n"
                "CREATE TABLE items (id INT, price INT);\n"
                "INSERT INTO items VALUES (1, 30);\n"
                "INSERT INTO items VALUES (2, 15);\n"
                "INSERT INTO items VALUES (3, 45);\n"
                "SELECT id, price FROM items WHERE price >= 20 ORDER BY price DESC;\n"
                "DISCONNECT;\n",
                "3|45\n1|30\n",
            ),
            (
                "CONNECT TO crm;\n"
                "CREATE TABLE users (name TEXT, pts INT);\n"
                "INSERT INTO users VALUES ('Ada', 10);\n"
                "INSERT INTO users VALUES ('Bob', 25);\n"
                "DECLARE total INT = 0;\n"
                "FOR row IN (SELECT name, pts FROM users) DO\n"
                "  SET total = total + row.pts;\n"
                "END FOR;\n"
                "PRINT 'SUM=', total;\n"
                "DISCONNECT;\n",
                "SUM=35\n",
            ),
            (
                "CONNECT TO srv;\n"
                "DECLARE i INT = 1;\n"
                "DECLARE acc INT = 1;\n"
                "WHILE i <= 4 DO\n"
                "  SET acc = acc * i;\n"
                "  SET i = i + 1;\n"
                "END WHILE;\n"
                "PRINT acc;\n"
                "DISCONNECT;\n",
                "24\n",
            ),
            (
                emit_dal('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "CREATE TABLE t (x INT);\n",
            "CONNECT TO db;\nSELECT * FROM missing_tbl;\n",
        ],
    ),
    "detab61003": (
        "DETAB",
        "DETAB/65 COBOL decision table processor with condition/action quadrants, Y/N/- rules and PERFORM / CPython WASI",
        "https://hopl.info/showlanguage.prx?exp=242",
        [
            (
                "DETAB PRICING.\n"
                "AMT > 100        | Y | N | N | -\n"
                "VIP = 1          | - | Y | N | -\n"
                "--------------------------------\n"
                "MOVE 20 TO DISC  | X | - | - | -\n"
                "MOVE 10 TO DISC  | - | X | - | -\n"
                "MOVE 0 TO DISC   | - | - | X | X\n"
                "END-DETAB.\n"
                "MOVE 80 TO AMT.\n"
                "MOVE 1 TO VIP.\n"
                "PERFORM PRICING.\n"
                "DISPLAY 'DISC=', DISC.\n",
                "DISC=10\n",
            ),
            (
                "DETAB STEP.\n"
                "N > 0            | Y | -\n"
                "------------------------\n"
                "COMPUTE S = S + N | X | -\n"
                "COMPUTE N = N - 1 | X | -\n"
                "END-DETAB.\n"
                "MOVE 5 TO N.\n"
                "MOVE 0 TO S.\n"
                "PERFORM STEP UNTIL N = 0.\n"
                "DISPLAY S.\n",
                "15\n",
            ),
            (
                "DETAB GRADE.\n"
                "SCORE >= 90      | Y | N | -\n"
                "SCORE >= 70      | - | Y | N\n"
                "----------------------------\n"
                "DISPLAY 'A'      | X | - | -\n"
                "DISPLAY 'B'      | - | X | -\n"
                "DISPLAY 'C'      | - | - | X\n"
                "END-DETAB.\n"
                "MOVE 75 TO SCORE.\n"
                "PERFORM GRADE.\n",
                "B\n",
            ),
            (
                emit_detab('a"b\\c\nd.e\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd.e\nZ',
            ),
        ],
        [
            "DETAB BAD.\nX > 0 | Y\n---\nDISPLAY 'OK' | X\nEND-DETAB.\nMOVE -1 TO X.\nPERFORM BAD.\n",
            "PERFORM MISSING.\n",
        ],
    ),
    "dmap61003": (
        "DMAP",
        "NASA NASTRAN Direct Matrix Abstraction Program (MATRIX, MPYAD, TRANP, SOLVE, MATPRN, PARAM) / CPython WASI",
        "https://pldb.io/concepts/dmap.html",
        [
            (
                "COMPILE STATICS $\n"
                "MATRIX K = [2, 1; 1, 3] $\n"
                "MATRIX F = [5; 10] $\n"
                "SOLVE K, F / U $\n"
                "MATPRN U $\n"
                "END $\n",
                "MATRIX U:\n1\n3\n",
            ),
            (
                "MATRIX A = [1, 2; 3, 4] $\n"
                "TRANP A / AT $\n"
                "ADD A, AT / S $\n"
                "MATPRN S $\n",
                "MATRIX S:\n2 5\n5 8\n",
            ),
            (
                "MATRIX M = [1, 0; 2, 1] $\n"
                "MATRIX V = [3; 4] $\n"
                "MPYAD M, V / R $\n"
                "SCALE R / R2 / 2 $\n"
                "MATPRN R2 $\n",
                "MATRIX R2:\n6\n20\n",
            ),
            (
                emit_dmap("a'b$c\\d\ne\n__INSERT_TABLE__").replace(D, "Z"),
                "a'b$c\\d\ne\nZ",
            ),
        ],
        [
            "MATRIX S = [1, 2; 2, 4] $\nMATRIX B = [1; 2] $\nSOLVE S, B / X $\n",
            "MATRIX A = [1, 2] $\nMATRIX B = [1, 2] $\nMPYAD A, B / C $\n",
        ],
    ),
    "elisa61003": (
        "Elisa",
        "Elisa multi-paradigm component language with type signatures, records, arrays, assignments and Print/Write / CPython WASI",
        "https://rosettacode.org/wiki/Category:Elisa",
        [
            (
                "component Counter;\n"
                "  type Box;\n"
                "  MakeBox(integer) -> Box;\n"
                "  Bump(Box, integer) -> integer;\n"
                "begin\n"
                "  MakeBox(v) = Box:[val = v];\n"
                "  Bump(b, d) = begin b.val := b.val + d; return b.val; end;\n"
                "end;\n"
                "b := MakeBox(10);\n"
                "Print Bump(b, 5);\n",
                "15\n",
            ),
            (
                "Fact(n) = if n <= 1 then 1 else n * Fact(n - 1);\n"
                "Print Fact(6);\n",
                "720\n",
            ),
            (
                "arr := array(integer, 4);\n"
                "for i := 1 to 4 do arr[i] := i * i;\n"
                "s := 0;\n"
                "for i := 1 to 4 do s := s + arr[i];\n"
                "Print s;\n",
                "30\n",
            ),
            (
                emit_elisa('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "Print unknownVar;\n",
            "a := array(integer, 2);\nPrint a[5];\n",
        ],
    ),
    "fidil61003": (
        "FIDIL",
        "Hilfinger & Colella FIDIL finite-difference domains, maps, comprehensions, stencils and reductions / CPython WASI",
        "https://www2.eecs.berkeley.edu/Pubs/TechRpts/1993/CSD-93-759.html",
        [
            (
                "domain D1 = [1..4];\n"
                "domain D2 = [3..6];\n"
                "domain U = D1 + D2;\n"
                "domain I = D1 * D2;\n"
                "writeln(size(U), \",\", size(I));\n",
                "6,2\n",
            ),
            (
                "domain D = [1..5];\n"
                "map A = [i in D] i * i;\n"
                "map B = [i in D] i;\n"
                "map C = A + B;\n"
                "writeln(sum(C), \":\", C[4]);\n",
                "70:20\n",
            ),
            (
                "domain Grid = [1..4];\n"
                "domain Inner = [2..3];\n"
                "map U = [i in Grid] i * 10;\n"
                "map Lap = [i in Inner] (U[i - 1] - 2 * U[i] + U[i + 1]);\n"
                "writeln(Lap[2], \",\", Lap[3]);\n",
                "0,0\n",
            ),
            (
                emit_fidil('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "domain A = [1..3]; domain B = [1..4];\nmap X = [i in A] i; map Y = [i in B] i;\nwriteln(sum(X + Y));\n",
            "domain A = [1..2]; map X = [i in A] i; writeln(X[5]);\n",
        ],
    ),
    "fork9561003": (
        "Fork95",
        "Kessler & Seidl Fork95 SB-PRAM parallel C with sync/seq/farm blocks, # proc id, $ group size and sh/pr vars / CPython WASI",
        "https://pldb.io/concepts/fork95.html",
        [
            (
                "sh int sum = 0;\n"
                "sh int vals[4];\n"
                "void main() {\n"
                "  fork(4) {\n"
                "    sync {\n"
                "      vals[#] = (# + 1) * 10;\n"
                "      sh_add(&sum, vals[#]);\n"
                "    }\n"
                "    seq {\n"
                "      printf(\"sum=%d procs=%d\\n\", sum, $);\n"
                "    }\n"
                "  }\n"
                "}\n",
                "sum=100 procs=4\n",
            ),
            (
                "#pragma pram procs 3\n"
                "sh int out[3];\n"
                "void main() {\n"
                "  farm {\n"
                "    pr int v = # * #;\n"
                "    out[#] = v;\n"
                "  }\n"
                "  seq {\n"
                "    printf(\"%d,%d,%d\\n\", out[0], out[1], out[2]);\n"
                "  }\n"
                "}\n",
                "0,1,4\n",
            ),
            (
                "void main() {\n"
                "  seq {\n"
                "    pr int a = 6;\n"
                "    pr int b = 7;\n"
                "    printf(\"%d\\n\", a * b);\n"
                "  }\n"
                "}\n",
                "42\n",
            ),
            (
                emit_fork95('a%b"c\\d\ne\n__INSERT_TABLE__').replace(D, "Z"),
                'a%b"c\\d\ne\nZ',
            ),
        ],
        [
            "void main() { fork(0) { seq { printf(\"x\"); } } }\n",
            "void not_main() { }\n",
        ],
    ),
    "iscript61003": (
        "iScript",
        "Servertec iScript server-side scripting with <% ... %> template blocks, functions and Response.Write / CPython WASI",
        "https://en.wikipedia.org/wiki/Iscript",
        [
            (
                "<html><%\n"
                "function fact(n) {\n"
                "  if (n <= 1) return 1;\n"
                "  return n * fact(n - 1);\n"
                "}\n"
                "Response.Write(\"F5=\" + fact(5));\n"
                "%></html>\n",
                "<html>F5=120</html>\n",
            ),
            (
                "var arr = [2, 4, 6, 8];\n"
                "var s = 0;\n"
                "for (var i = 0; i < arr.length; i++) {\n"
                "  s += arr[i];\n"
                "}\n"
                "Response.WriteLine(\"SUM=\" + s);\n",
                "SUM=20\n",
            ),
            (
                "<% var name = \"iScript\"; %>Hello, <%= name %>!\n",
                "Hello, iScript!\n",
            ),
            (
                emit_iscript('a%>b"c\\d\ne\n__INSERT_TABLE__').replace(D, "Z"),
                'a%>b"c\\d\ne\nZ',
            ),
        ],
        [
            "<% var x = 1; ",
            "Response.Write(missingVar);\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp61003a.py", k], tests, ref)
