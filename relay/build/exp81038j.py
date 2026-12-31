D = "__INSERT_TABLE__"
K = "zuv81038"
NAME = "zuv"
REF = "https://github.com/zuv-lang/zuv"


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
        raise ValueError("Zuv prnt wrapper requires trailing LF")
    left, right = raw[:-1].split(D)
    prog = f'main {{\n  prnt "{_esc_str(left)}{D}{_esc_str(right)}"\n}}\n'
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
        "Parenthesis-free compiled language (main/mut/->/wh/fr/arrays/methods/prnt/lg) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        "main { x = 10\n x = 20 }",
        "main { prnt missingVar }",
        "add a, b { -> a + b }\nmain { prnt add 1 }",
        "helper x { -> x }",
        "main { prnt 10 / 0 }",
    ]
}


def register(reg):
    t1 = (
        "calculateTotal price, tax, discount {\n"
        "  -> price + tax - discount\n"
        "}\n"
        "main {\n"
        "  total = calculateTotal 100, 15, 5\n"
        "  prnt total\n"
        "}\n"
    )
    t2 = (
        "main {\n"
        "  mut items = [10, 20]\n"
        "  items.psh 30\n"
        "  lg items.ln\n"
        "  msg = \"Hello World\"\n"
        "  if msg.contains \"World\" {\n"
        "    lg msg.ln\n"
        "  }\n"
        "}\n"
    )
    t3 = (
        "fact n {\n"
        "  if n <= 1 { -> 1 }\n"
        "  -> n * (fact n - 1)\n"
        "}\n"
        "main {\n"
        "  mut s = 0\n"
        "  fr i in 1..5 {\n"
        "    s = s + i\n"
        "  }\n"
        "  prnt s\n"
        "  prnt fact 5\n"
        "}\n"
    )
    tests = [
        (t1, "110\n"),
        (t2, "3\n11\n"),
        (t3, "10\n120\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038j_zuv.js"], tests, REF)
