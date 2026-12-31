D = "__INSERT_TABLE__"
K = "nepalilang81038"
NAME = "NepaliLang"
REF = "https://github.com/NepaliSource/NepaliLang"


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
        raise ValueError("NepaliLang print wrapper requires trailing LF")
    left, right = raw[:-1].split(D)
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
        "Python-inspired Nepali-keyword language (kaam/firta/yedi/athawa/natra/ko_lagi/jabasamma/kakshya/ganit/print) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'print("unterminated)',
        "print(missingVar)",
        "kaam f(x):\n    firta x\nprint(f())",
        "print(10 / 0)",
        "yedi sacho:\nprint(1)",
    ]
}


def register(reg):
    t1 = (
        "lyau ganit\n"
        "kaam add(a, b=10):\n"
        "    firta ganit.jod(a, b)\n"
        "age = 18\n"
        "yedi age >= 18 ra hoina jhut:\n"
        "    print(f\"Adult:{add(5)}\")\n"
        "athawa age >= 13:\n"
        "    print(\"Teen\")\n"
        "natra:\n"
        "    print(\"Child\")\n"
    )
    t2 = (
        "kakshya Person:\n"
        "    kaam __init__(self, name, age):\n"
        "        self.name = name\n"
        "        self.age = age\n"
        "    kaam greet(self):\n"
        "        firta f\"Namaste {self.name}:{self.age}\"\n"
        "p = Person(\"Diwas\", 21)\n"
        "print(p.greet())\n"
    )
    t3 = (
        "total = 0\n"
        "ko_lagi x ma range(1, 6):\n"
        "    yedi x == 3:\n"
        "        agadi\n"
        "    total += x\n"
        "n = 0\n"
        "jabasamma n < 5:\n"
        "    n += 1\n"
        "    yedi n == 4:\n"
        "        rok\n"
        "print(f\"{total}:{n}\")\n"
    )
    tests = [
        (t1, "Adult:15\n"),
        (t2, "Namaste Diwas:21\n"),
        (t3, "12:4\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038h_nepalilang.js"], tests, REF)
