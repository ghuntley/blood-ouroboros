D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert isinstance(text, str) and text.isascii()
    assert text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s, escape_dollar=False):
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
        elif escape_dollar and ch == "$":
            out.append("\\$")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _directive_expr(s):
    if not s:
        return '""'
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == "\n":
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append("dsLf")
        elif ch == "\r":
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append("dsCr")
        elif ch == "\t":
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append("dsTab")
        elif o < 32 or o >= 127:
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf = []
            parts.append(f"Chr({o})")
        elif ch == '"':
            buf.append('""')
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + "".join(buf) + '"')
    return " & ".join(parts) if parts else '""'


def emit_directive(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    exprs = []
    if left:
        exprs.append(_directive_expr(left))
    exprs.append(f'"{D}"')
    if right:
        exprs.append(_directive_expr(right))
    code = f'Directive.StdOut.Write {" & ".join(exprs)}\n'
    return _make_source(raw, code, "directive82013")


def emit_soleil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['use "std::io"\n']
    for ch in _chunk(left):
        parts.append('io.print("' + _esc_dq(ch, escape_dollar=True) + '")\n')
    parts.append('io.print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('io.print("' + _esc_dq(ch, escape_dollar=True) + '")\n')
    return _make_source(raw, "".join(parts), "soleil82013")


def emit_cylium(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("Cylium wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = ["func main() -> int\n"]
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('    echo("' + _esc_dq(l) + D + _esc_dq(r) + '")\n')
        else:
            parts.append('    echo("' + _esc_dq(ln) + '")\n')
    parts.append("    return 0\nend\n")
    return _make_source(raw, "".join(parts), "cylium82013")


def _ssn_str_expr(s):
    if "&" not in s:
        return '"' + _esc_dq(s) + '"'
    # Split right after '&' so '&' is never followed by an identifier char
    segs = s.split("&")
    pieces = []
    for idx, seg in enumerate(segs):
        tail = "&" if idx < len(segs) - 1 else ""
        pieces.append('"' + _esc_dq(seg + tail) + '"')
    return " + ".join(pieces)


def emit_ssn(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("SSN-Derleyici wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = []
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            segs = []
            if l:
                segs.append(_ssn_str_expr(l))
            segs.append('"' + D + '"')
            if r:
                segs.append(_ssn_str_expr(r))
            parts.append("yaz " + " + ".join(segs) + " ;\n")
        else:
            parts.append("yaz " + _ssn_str_expr(ln) + " ;\n")
    return _make_source(raw, "".join(parts), "ssnderleyici82013")


def emit_compperso(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    args = []
    for ch in _chunk(left):
        args.append('"' + _esc_dq(ch) + '"')
    args.append('"' + D + '"')
    for ch in _chunk(right):
        args.append('"' + _esc_dq(ch) + '"')
    code = "PROGRAM T\nWRITE(" + ", ".join(args) + ");\nEND\n"
    return _make_source(raw, code, "compperso82013")


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    while marker in left or marker in right:
        marker += "@"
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


wrap = {
    "directive82013": emit_directive,
    "soleil82013": emit_soleil,
    "cylium82013": emit_cylium,
    "ssnderleyici82013": emit_ssn,
    "compperso82013": emit_compperso,
}

SPECS = {
    "directive82013": (
        "Directive-The-Enhanced-VBScript-Clone",
        "Enhanced VBScript dialect with Directive host, ds* constants, New List, [brackets], and LongLong / CPython WASI",
        "https://github.com/vbscripting/Directive-The-Enhanced-VBScript-Clone",
        [
            (
                'Option Explicit\n'
                'Dim L, item\n'
                'Set L = New List\n'
                'L.Add "alpha"\n'
                'L.Insert 1, "beta"\n'
                'L.Swap 0, 1\n'
                'For Each item In L\n'
                '    Directive.StdOut.Write item & ":"\n'
                'Next\n'
                'Directive.Echo L.Count\n',
                'beta:alpha:2\n',
            ),
            (
                'Option Explicit\n'
                'Dim [hello world], [End]\n'
                '[hello world] = CLngLng(9007199254740992) + 1\n'
                '[End] = 7\n'
                'Directive.Echo [hello world] & ":" & TypeName([hello world]) & ":" & [End]\n',
                '9007199254740993:LongLong:7\n',
            ),
            (
                'Class Box\n'
                '  Dim v\n'
                '  Sub Class_Initialize()\n'
                '    v = 10\n'
                '  End Sub\n'
                '  Function Add(n)\n'
                '    v = v + n\n'
                '    Add = v\n'
                '  End Function\n'
                'End Class\n'
                'Dim b\n'
                'Set b = New Box\n'
                'Directive.StdOut.Write b.Add(5) & dsTab & b.Add(7) & dsLf\n',
                '15\t22\n',
            ),
            (
                emit_directive('a"b\\c\t\n__INSERT_TABLE__\r\n').replace(D, "Z"),
                'a"b\\c\t\nZ\r\n',
            ),
        ],
        [
            'Option Explicit\nx = 10\nDirective.Echo x\n',
            'WScript.Echo "classic vbscript host rejected"\n',
            'Directive.Echo vbCrLf\n',
        ],
    ),
    "soleil82013": (
        "soleil",
        "Gradually typed GC language with val/var, generic fn[T], class/new, ${...} interpolation, and std::io / CPython WASI",
        "https://github.com/midoublelo/soleil",
        [
            (
                'use "std::io"\n'
                'fn first[T](xs: List[T]) -> T { xs[0] }\n'
                'val n: Integer = first([10, 20, 30])\n'
                'io.println(toStr(n))\n',
                '10\n',
            ),
            (
                'use "std::io"\n'
                'class Point {\n'
                '    var x = 0\n'
                '    var y = 0\n'
                '    fn Point(x, y) {\n'
                '        this.x = x; this.y = y\n'
                '    }\n'
                '    fn toString() {\n'
                '        "(${this.x}, ${this.y})"\n'
                '    }\n'
                '}\n'
                'io.println(toStr(new Point(3, 4)))\n',
                '(3, 4)\n',
            ),
            (
                'use "std::io"\n'
                'fn sum_evens(limit: Integer) -> Integer {\n'
                '    var acc: Integer = 0\n'
                '    var i: Integer = 1\n'
                '    while (i <= limit) {\n'
                '        if (i % 2 == 0) {\n'
                '            acc = acc + i\n'
                '        }\n'
                '        i = i + 1\n'
                '    }\n'
                '    acc\n'
                '}\n'
                'io.println(toStr(sum_evens(10)))\n',
                '30\n',
            ),
            (
                emit_soleil('a$b${c}"d\\e\n__INSERT_TABLE__').replace(D, "Z"),
                'a$b${c}"d\\e\nZ',
            ),
        ],
        [
            'io.println("missing std::io import")\n',
            'use "std::io"\nval x: Integer = 1\nx = 2\n',
            'use "std::io"\nval n: Integer = "not_an_int"\nio.println(toStr(n))\n',
        ],
    ),
    "cylium82013": (
        "Cylium",
        "Strongly typed imperative language with func main() -> int, end blocks, and echo() / CPython WASI",
        "https://github.com/Ztry8/Cylium",
        [
            (
                'func greet(string name) -> string\n'
                '    return "Hello, " + name + "!"\n'
                'end\n'
                'func main() -> int\n'
                '    # printing on stdout\n'
                '    echo(greet("Cylium"))\n'
                '    return 0\n'
                'end\n',
                'Hello, Cylium!\n',
            ),
            (
                'func fib(int n) -> int\n'
                '    if n < 2\n'
                '        return n\n'
                '    end\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                'end\n'
                'func main() -> int\n'
                '    echo(str(fib(9)))\n'
                '    return 0\n'
                'end\n',
                '34\n',
            ),
            (
                'func main() -> int\n'
                '    int total = 0\n'
                '    for i in 1..6\n'
                '        total = total + i\n'
                '    end\n'
                '    echo(str(total))\n'
                '    return 0\n'
                'end\n',
                '15\n',
            ),
            (
                emit_cylium('line1"a\\b\n__INSERT_TABLE__\n').replace(D, "Z"),
                'line1"a\\b\nZ\n',
            ),
        ],
        [
            'func helper() -> void\n    echo("no main")\nend\n',
            'func main() -> int\n    int x = "bad"\n    return 0\nend\n',
            'func main() -> int\n    echo(undeclared)\n    return 0\nend\n',
        ],
    ),
    "ssnderleyici82013": (
        "SSN-Derleyici",
        "Turkish-keyword bytecode-compiled stack-VM language (degisken, yaz, eger/iken..ise, !...! grouping, &var) / CPython WASI",
        "https://github.com/SelamiKalay/SSN-Derleyici",
        [
            (
                '// Fibonacci sequence (first 7 terms)\n'
                'degisken a = 0 ;\n'
                'degisken b = 1 ;\n'
                'degisken i = 0 ;\n'
                'iken i < 7 ise (\n'
                '    yaz a ;\n'
                '    degisken temp = b ;\n'
                '    b = a + b ;\n'
                '    a = temp ;\n'
                '    i = i + 1 ;\n'
                ')\n',
                '0\n1\n1\n2\n3\n5\n8\n',
            ),
            (
                'degisken x = !5 + 3! * 2 ;\n'
                'yaz "Sonuc: &x" ;\n'
                'yaz "Tom & Jerry" ;\n',
                'Sonuc: 16\nTom & Jerry\n',
            ),
            (
                'degisken k = 12 ;\n'
                'eger k > 10 ise (\n'
                '    yaz 0 == "a" ;\n'
                '    yaz 0 != "a" ;\n'
                ')\n',
                '0\n1\n',
            ),
            (
                emit_ssn('Tom & Jerry &x "q\\r\n__INSERT_TABLE__\n').replace(D, "Z"),
                'Tom & Jerry &x "q\\r\nZ\n',
            ),
        ],
        [
            'x = 1 ;\n',
            'yaz "a" * 2 ;\n',
            'degisken x = (5 + 3) * 2 ;\nyaz x ;\n',
        ],
    ),
    "compperso82013": (
        "Compilateur_personnalis-",
        "French-documented FLEX/Bison language (PROGRAM/END, ROUTINE/ENDR, DIMENSION, EQUIVALENCE, DOWHILE, WRITE) / CPython WASI",
        "https://github.com/pinky1matcha/Compilateur_personnalis-",
        [
            (
                'INTEGER ROUTINE fact (INTEGER n)\n'
                'INTEGER r, i;\n'
                'r = 1;\n'
                'i = 2;\n'
                'DOWHILE (i <= n)\n'
                '  r = r * i;\n'
                '  i = i + 1;\n'
                'ENDDO\n'
                'fact = r;\n'
                'ENDR\n'
                'PROGRAM Main\n'
                'INTEGER res;\n'
                'res = CALL fact (6);\n'
                'WRITE("fact=", res, "\\n");\n'
                'END\n',
                'fact=720\n',
            ),
            (
                'PROGRAM ArrEquiv\n'
                '% Test DIMENSION and EQUIVALENCE\n'
                'INTEGER a, b;\n'
                'INTEGER arr DIMENSION (5);\n'
                'EQUIVALENCE (a, b);\n'
                'a = 42;\n'
                'arr(2) = b + 8;\n'
                'IF (arr(2) == 50) THEN\n'
                '  WRITE("ok:", b, ":", arr(2), "\\n");\n'
                'ELSE\n'
                '  WRITE("fail\\n");\n'
                'ENDIF\n'
                'END\n',
                'ok:42:50\n',
            ),
            (
                'PROGRAM RealOps\n'
                'REAL x;\n'
                'LOGICAL flag;\n'
                'x = 3.5;\n'
                'flag = x > 3.0;\n'
                'WRITE(x, ":", flag, "\\n");\n'
                'END\n',
                '3.5:TRUE\n',
            ),
            (
                emit_compperso('a"b\\c\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nZ',
            ),
        ],
        [
            'PROGRAM BadSpace\nINTEGER x;\nx = 1+2;\nEND\n',
            'PROGRAM Undecl\ny = 5;\nEND\n',
            'PROGRAM TypeErr\nINTEGER x;\nx = "hello";\nEND\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp82013a.py", k], tests, ref)
