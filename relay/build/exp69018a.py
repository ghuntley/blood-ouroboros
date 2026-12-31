import re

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


def _emit_stmt_dq(raw, header, prefix, suffix, footer, k):
    left, right = raw.split(D)
    parts = [header]
    for ch in _chunk(left):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    parts.append(prefix + D + suffix)
    for ch in _chunk(right):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    parts.append(footer)
    return _make_source(raw, "".join(parts), k)


def emit_cafeobj(raw):
    return _emit_stmt_dq(raw, "open STRING .\n", 'red "', '" .\n', "close\n", "cafeobj69018")


def emit_cweb(raw):
    header = (
        "@* Emitter.\n"
        "@c\n"
        "#include <stdio.h>\n"
        "int main(void){@<D@>;return 0;}\n"
        "@<D@>=\n"
    )
    left, right = raw.split(D)
    parts = [header]
    for ch in _chunk(left):
        parts.append('printf("%s","' + _esc_quoted(ch, '"').replace("@", "@@") + '");\n')
    parts.append('printf("%s","' + D + '");\n')
    for ch in _chunk(right):
        parts.append('printf("%s","' + _esc_quoted(ch, '"').replace("@", "@@") + '");\n')
    return _make_source(raw, "".join(parts), "cweb69018")


def emit_jsp(raw):
    left, right = raw.split(D)
    esc = lambda s: s.replace("<%", '<%= "<" + "%" %>')
    return _make_source(raw, esc(left) + D + esc(right), "jsp69018")


def _mp_expr(s):
    parts = []
    buf = []
    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            if buf:
                parts.append('"' + "".join(buf) + '"')
                buf.clear()
            parts.append(f"char {o}")
        else:
            buf.append(ch)
    if buf:
        parts.append('"' + "".join(buf) + '"')
    return " & ".join(parts) if parts else '""'


def emit_metapost(raw):
    left, right = raw.split(D)
    out = []
    for chunk in _chunk(left, 32768):
        out.append(f'write {_mp_expr(chunk)} to "-";\n')
    out.append(f'write "{D}" to "-";\n')
    for chunk in _chunk(right, 32768):
        out.append(f'write {_mp_expr(chunk)} to "-";\n')
    out.append("end.\n")
    return _make_source(raw, "".join(out), "metapost69018")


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
        (marker + "q", r'"\'"'),
        (marker + "d", r"'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"chr({o})"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}',{repl})"
    res = f"import sys;sys.stdout.write({expr})\n"
    assert "\n" not in res[:-1] and res.count(D) == 1
    return res


SPECS = {
    "cafeobj69018": (
        "CafeOBJ",
        "CafeOBJ multi-logic algebraic specification & term rewriting language (mod!, pr, op, eq/ceq, open/red) / CPython WASI",
        "https://cafeobj.org/",
        emit_cafeobj,
        [
            (
                "mod! FACT {\n"
                "  pr(INT)\n"
                "  op fact : Int -> Int\n"
                "  var N : Int\n"
                "  eq fact(0) = 1 .\n"
                "  ceq fact(N) = N * fact(N - 1) if N > 0 .\n"
                "}\n"
                "open FACT .\n"
                "red fact(6) .\n"
                "close\n",
                "720",
            ),
            (
                "mod! LIST {\n"
                "  pr(NAT)\n"
                "  [ List ]\n"
                "  op [] : -> List\n"
                "  op _:_ : Nat List -> List\n"
                "  op len : List -> Nat\n"
                "  var X : Nat\n"
                "  var L : List\n"
                "  eq len([]) = 0 .\n"
                "  eq len(X : L) = 1 + len(L) .\n"
                "}\n"
                "open LIST .\n"
                "red len(10 : 20 : 30 : []) .\n"
                "close\n",
                "3",
            ),
            (
                "open STRING .\n"
                'red "Cafe" + "OBJ" .\n'
                "close\n",
                "CafeOBJ",
            ),
            (
                emit_cafeobj('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "open UNKNOWN_MOD .\nred 1 .\nclose\n",
            "mod! BAD { op f : Int -> Int\neq f(0) = }\n",
        ],
    ),
    "cweb69018": (
        "CWeb",
        "Knuth & Levy CWEB literate programming system (@* docs, @c program, @<Section@>= tangling) / CPython WASI",
        "https://cs.stanford.edu/~uno/cweb.html",
        emit_cweb,
        [
            (
                "@* Factorial in CWEB.\n"
                "@c\n"
                "#include <stdio.h>\n"
                "@<Helper function@>\n"
                "int main(void) {\n"
                "  @<Print result@>\n"
                "  return 0;\n"
                "}\n"
                "@<Helper function@>=\n"
                "int fact(int n) {\n"
                "  if (n <= 1) return 1;\n"
                "  return n * fact(n - 1);\n"
                "}\n"
                "@<Print result@>=\n"
                'printf("5!=%d\\n", fact(5));\n',
                "5!=120\n",
            ),
            (
                "@* Macro and Loop.\n"
                "@d LIMIT 4\n"
                "@c\n"
                "#include <stdio.h>\n"
                "int main(void) {\n"
                "  int sum = 0;\n"
                "  @<Accumulate loop@>\n"
                '  printf("%d\\n", sum);\n'
                "  return 0;\n"
                "}\n"
                "@<Accumulate loop@>=\n"
                "for (int i = 1; i <= LIMIT; i++) {\n"
                "  sum += i * i;\n"
                "}\n",
                "30\n",
            ),
            (
                "@* Section Appending.\n"
                "@p\n"
                "#include <stdio.h>\n"
                "int main(void) { @<Body@> return 0; }\n"
                "@<Body@>=\n"
                'printf("A");\n'
                "@<Body@>=\n"
                'printf("B\\n");\n',
                "AB\n",
            ),
            (
                emit_cweb('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "@c\nint main(void) { @<Missing@> return 0; }\n",
            "@* Only documentation without code section.\n",
        ],
    ),
    "jsp69018": (
        "JSP",
        "JavaServer Pages / Jakarta Server Pages (<%@ %>, <%! %>, <%= %>, <% %> scriptlets, out.print) / CPython WASI",
        "https://en.wikipedia.org/wiki/Jakarta_Server_Pages",
        emit_jsp,
        [
            (
                '<%@ page language="java" %>\n'
                "<%-- JSP comment ignored --%>\n"
                "<%! int sq(int x) { return x * x; } %>\n"
                "<% int acc = 0; for (int i = 1; i <= 4; i++) { acc += sq(i); } %>\n"
                "SUM=<%= acc %>\n",
                "\n\n\n\nSUM=30\n",
            ),
            (
                '<% String tag = "JSP"; for (int i = 0; i < 3; i++) { out.print(tag + i + " "); } %>',
                "JSP0 JSP1 JSP2 ",
            ),
            (
                '<%! int fib(int n) { if (n <= 1) return n; return fib(n - 1) + fib(n - 2); } %>'
                "F6=<%= fib(6) %>",
                "F6=8",
            ),
            (
                emit_jsp('a<%b"c\\d\n__INSERT_TABLE__').replace(D, "Z"),
                'a<%b"c\\d\nZ',
            ),
        ],
        [
            "<%= undefinedVar %>",
            "<% int x = 1;",
        ],
    ),
    "metapost69018": (
        "METAPOST",
        "John Hobby MetaPost declarative linear equation solver & graphics language (beginfig, pair, for/upto, write to) / CPython WASI",
        "https://en.wikipedia.org/wiki/MetaPost",
        emit_metapost,
        [
            (
                "numeric x, y;\n"
                "x + y = 10;\n"
                "x - y = 2;\n"
                'write decimal x & ":" & decimal y to "-";\n'
                "end.\n",
                "6:4",
            ),
            (
                "pair z[];\n"
                "z1 = (3, 4);\n"
                "z2 = z1 shifted (2, -1);\n"
                "for i = 1 upto 3:\n"
                '  write decimal (xpart z2 + i) to "-";\n'
                "endfor;\n"
                "end.\n",
                "678",
            ),
            (
                "def sq(expr n) = n * n enddef;\n"
                "beginfig(1);\n"
                "  numeric s; s := 0;\n"
                "  for k = 1 upto 4: s := s + sq(k); endfor;\n"
                '  message decimal s;\n'
                "endfig;\n"
                "end.\n",
                "30\n",
            ),
            (
                emit_metapost('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'write missingVar to "-";\nend.\n',
            'numeric x, y; x + y = 5; write decimal x to "-";\nend.\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: fn for k, (_, _, _, fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp69018a.py", k], tests, ref)
