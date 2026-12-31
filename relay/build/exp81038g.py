D = "__INSERT_TABLE__"
K = "mingus81038"
NAME = "mingus"
REF = "https://github.com/Maximilian-Winter/mingus"


class Source(str):
    pass


def _esc_str(s):
    out = []
    n = len(s)
    for i, c in enumerate(s):
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "$" and i + 1 < n and s[i + 1] == "{":
            out.append("\\$")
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
    prog = f'func main() => int {{\n  printf("%s", "{_esc_str(left)}{D}{_esc_str(right)}");\n  return 0;\n}}\n'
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
        "LLVM systems language (structs/operator overloading/enums/match guards/pipes |> /captures/printf) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'func main() => int { printf("unterminated); return 0; }',
        "func main() => int { puts(missingVar); return 0; }",
        "func add(int a, int b) => int => a + b;\nfunc main() => int { add(1); return 0; }",
        "func main() => int { printf(\"%d\", 5 / 0); return 0; }",
        "func main() => int { int x = 1",
    ]
}


def register(reg):
    t1 = (
        "struct Vec2 {\n"
        "  int x;\n"
        "  int y;\n"
        "  func operator+(Vec2 other) => Vec2 {\n"
        "    Vec2 r = Vec2();\n"
        "    r.x = this.x + other.x;\n"
        "    r.y = this.y + other.y;\n"
        "    return r;\n"
        "  }\n"
        "}\n"
        "func dbl(int n) => int => n * 2;\n"
        "func addK(int n, int k) => int => n + k;\n"
        "func main() => int {\n"
        "  Vec2 a = Vec2(); a.x = 3; a.y = 4;\n"
        "  Vec2 b = Vec2(); b.x = 10; b.y = 20;\n"
        "  Vec2 c = a + b;\n"
        "  int p = 5 |> dbl |> addK(7);\n"
        "  printf(\"%d,%d:%d\\n\", c.x, c.y, p);\n"
        "  return 0;\n"
        "}\n"
    )
    t2 = (
        "func swap(int& a, int& b) => void {\n"
        "  var tmp = a;\n"
        "  a = b;\n"
        "  b = tmp;\n"
        "}\n"
        "func main() => int {\n"
        "  var x = 10;\n"
        "  var y = 20;\n"
        "  swap(x, y);\n"
        "  var total = 0;\n"
        "  var scale = 2;\n"
        "  var acc = [=, &total](int v) => {\n"
        "    total = total + v * scale;\n"
        "    return total;\n"
        "  };\n"
        "  acc(3);\n"
        "  acc(4);\n"
        "  printf(\"x=%d y=%d total=%d\\n\", x, y, total);\n"
        "  return 0;\n"
        "}\n"
    )
    t3 = (
        "func clip(double s) => double {\n"
        "  return match s {\n"
        "    var x if x > 1.0 => 1.0,\n"
        "    var x if x < -1.0 => -1.0,\n"
        "    var x => x,\n"
        "  };\n"
        "}\n"
        "func main() => int {\n"
        "  (int) => int fib = [=](int n) => {\n"
        "    if (n <= 1) { return n; }\n"
        "    return fib(n - 1) + fib(n - 2);\n"
        "  };\n"
        "  double c = clip(2.5);\n"
        "  printf(\"fib=${fib(9)} clip=%.1f\\n\", c);\n"
        "  return 0;\n"
        "}\n"
    )
    tests = [
        (t1, "13,24:17\n"),
        (t2, "x=20 y=10 total=14\n"),
        (t3, "fib=34 clip=1.0\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038g_mingus.js"], tests, REF)
