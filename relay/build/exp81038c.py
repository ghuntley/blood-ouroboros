D = "__INSERT_TABLE__"
K = "tank81038"
NAME = "Tank"
REF = "https://github.com/AmrDeveloper/Tank"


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
    prog = f'print("{_esc_str(left)}{D}{_esc_str(right)}");\n'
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
        "Dynamic OOP scripting language (func/infix func/prefix func/class/repeat/ternary-elvis/print) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'print("unterminated);',
        "var x = missingVar;",
        "func f(a, b) { return a + b; }\nf(1);",
        'test ("failing") { return 1 == 2; }',
        "print(1 / 0);",
    ]
}


def register(reg):
    t1 = (
        "prefix func say(msg) { print(msg + \"\\n\"); }\n"
        "infix func to(l, r) { return l + \" \" + r; }\n"
        "prefix func mul10(x) { return x * 10; }\n"
        "say \"Hello\" to \"Tank\";\n"
        "var n = mul10 4;\n"
        "print((n > 30 ? n : 0) + \"\\n\");\n"
    )
    t2 = (
        "class Box {\n"
        "  func init(v) { this.val = v; }\n"
        "  func double() { return this.val << 1; }\n"
        "}\n"
        "var b = Box(7);\n"
        "var arr = [1, 2];\n"
        "repeat (3) { arr.push(b.double()); }\n"
        "var x = null;\n"
        "print(str(arr.length) + \":\" + str(x ? 99) + \":\" + str(b.double()) + \"\\n\");\n"
    )
    t3 = (
        "func sum(x, y) { return x + y; }\n"
        "test (\"sum check\") { return sum(20, 22) == 42; }\n"
        "var i = 0;\n"
        "do {\n"
        "  i = i + 1;\n"
        "  if (i == 2) continue;\n"
        "  print(str(i));\n"
        "  if (i == 4) break;\n"
        "} while (i < 10);\n"
        "print(\"\\n\");\n"
    )
    tests = [
        (t1, "Hello Tank\n40\n"),
        (t2, "5:99:14\n"),
        (t3, "134\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038c_tank.js"], tests, REF)
