D = "__INSERT_TABLE__"
K = "tholang81038"
NAME = "tholangforfun"
REF = "https://github.com/thoqbk/tholangforfun"


class Source(str):
    pass


def _esc_str(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("tholangforfun put requires trailing LF")
    left, right = raw[:-1].split(D)
    prog = f'put "{_esc_str(left)}{D}{_esc_str(right)}";\n'
    res = Source(prog)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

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
    return f"std.out.puts({expr});\n"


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
    return f"print(({expr}), end='')\n"


labels = {
    K: [
        NAME,
        "Imperative/functional interpreted language (let/function closures/if-else/while/return/put) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'put "unterminated;',
        "put missingVar;",
        "let f = function (x) { return x; }; put f(1, 2);",
        "put 10 / 0;",
        "let x = 1\nput x;",
    ]
}


def register(reg):
    t1 = (
        "let fib = function (n) {\n"
        "  if (n == 0) { return 0; }\n"
        "  if (n == 1) { return 1; }\n"
        "  return fib(n - 1) + fib(n - 2);\n"
        "};\n"
        "put fib(8);\n"
    )
    t2 = (
        "let n = 5;\n"
        "let message = \"Count \";\n"
        "while (n > 0) {\n"
        "  message = message + n + \" \";\n"
        "  n = n - 1;\n"
        "}\n"
        "put message;\n"
    )
    t3 = (
        "let makeAdder = function (k) {\n"
        "  return function (x) { return x + k; };\n"
        "};\n"
        "let add7 = makeAdder(7);\n"
        "put add7(35);\n"
    )
    tests = [
        (t1, "21\n"),
        (t2, "Count 5 4 3 2 1 \n"),
        (t3, "42\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038d_tholang.js"], tests, REF)
