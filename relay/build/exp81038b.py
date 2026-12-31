D = "__INSERT_TABLE__"
K = "fastcode81038"
NAME = "fastcode"
REF = "https://github.com/TheRealMichaelWang/fastcode"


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
    left, right = raw.split(D)
    prog = f'print("{_esc_str(left)}{D}{_esc_str(right)}")\n'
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
        "Procedural/structural dynamically typed language (struct/new/proc/while/if-elif-else/=>/print/printl) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'print("unterminated)',
        "x = unknownVar",
        "proc f(a) => return a\nf(1, 2)",
        "print(10 / 0)",
        "struct S { x }\nwhile 1 {",
    ]
}


def register(reg):
    t1 = (
        "struct node {\n"
        "  value\n"
        "  next\n"
        "}\n"
        "struct list {\n"
        "  head\n"
        "}\n"
        "proc push(lst, val) {\n"
        "  nh = new node\n"
        "  nh.value = val\n"
        "  nh.next = lst.head\n"
        "  lst.head = nh\n"
        "}\n"
        "lst = new list\n"
        "i = 5\n"
        "while i-- => push(lst, i)\n"
        "cur = lst.head\n"
        "while cur != null {\n"
        "  print(cur.value)\n"
        "  cur = cur.next\n"
        "}\n"
        "printl()\n"
    )
    t2 = (
        "proc fib(n) => if n < 2 => return n else => return fib(n - 1) + fib(n - 2)\n"
        "printl(fib(8))\n"
    )
    t3 = (
        "i = 6\n"
        "while i-- => if i % 2 == 0 => printl(i, \"even\") elif i % 3 == 0 => printl(i, \"three\") else => printl(i, \"odd\")\n"
    )
    tests = [
        (t1, "01234\n"),
        (t2, "21\n"),
        (t3, "5 odd\n4 even\n3 three\n2 even\n1 odd\n0 even\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038b_fastcode.js"], tests, REF)
