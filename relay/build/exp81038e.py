D = "__INSERT_TABLE__"
K = "mimi81038"
NAME = "mimi"
REF = "https://github.com/ontonous/mimi"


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
    prog = f'func main() -> i32 {{\n  print_format("%s", "{_esc_str(left)}{D}{_esc_str(right)}")\n  0\n}}\n'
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
        "Flow-first typestate systems language (flow/state/transition linear consumption/func/match/println/print_format) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        # Use-after-move linear Flow state error (E0423)
        "flow C { state S { v: i32 } transition step(S) -> S { return S { v: self.v + 1 } } }\nfunc main() -> i32 { let s0 = S { v: 1 }\nlet s1 = C::step(s0)\nprintln(s0.v)\n0 }",
        # Sparse transition error: calling transition on wrong state
        "flow C { state A { v: i32 } state B { v: i32 } transition go(A) -> B { return B { v: self.v } } }\nfunc main() -> i32 { let b = B { v: 1 }\nlet x = C::go(b)\n0 }",
        # Missing main function
        "func helper(x: i32) -> i32 { x + 1 }",
        # Contract violation
        "func pos(x: i32) -> i32 { requires: x > 0\nx }\nfunc main() -> i32 { pos(-1)\n0 }",
        # Unclosed string
        'func main() -> i32 { println("unterminated)\n0 }',
    ]
}


def register(reg):
    t1 = (
        "flow Counter {\n"
        "  state Zero { count: i32 }\n"
        "  state Positive { count: i32 }\n"
        "  transition inc(Zero) -> Positive { return Positive { count: self.count + 1 } }\n"
        "  transition inc(Positive) -> Positive { return Positive { count: self.count + 1 } }\n"
        "  transition reset(Positive) -> Zero { return Zero { count: 0 } }\n"
        "}\n"
        "func main() -> i32 {\n"
        "  let s0 = Zero { count: 0 }\n"
        "  let s1 = Counter::inc(s0)\n"
        "  let s2 = Counter::inc(s1)\n"
        "  println(s2.count)\n"
        "  let s3 = Counter::reset(s2)\n"
        "  println(s3.count)\n"
        "  0\n"
        "}\n"
    )
    t2 = (
        "enum Mode { Fast, Safe }\n"
        "func score(m: Mode, x: i32) -> i32 {\n"
        "  requires: x >= 0\n"
        "  ensures: result >= 0\n"
        "  match m {\n"
        "    Mode::Fast => x * 3,\n"
        "    Mode::Safe => x + 10,\n"
        "  }\n"
        "}\n"
        "func main() -> i32 {\n"
        "  print_format(\"%d-%d\\n\", score(Mode::Fast, 7), score(Mode::Safe, 5))\n"
        "  0\n"
        "}\n"
    )
    t3 = (
        "func fib(n: i32) -> i32 {\n"
        "  if n <= 1 { return n }\n"
        "  fib(n - 1) + fib(n - 2)\n"
        "}\n"
        "func main() -> i32 {\n"
        "  let mut i = 1\n"
        "  while i <= 6 {\n"
        "    print_format(\"%d \", fib(i))\n"
        "    i = i + 1\n"
        "  }\n"
        "  println(\"\")\n"
        "  0\n"
        "}\n"
    )
    tests = [
        (t1, "2\n0\n"),
        (t2, "21-15\n"),
        (t3, "1 1 2 3 5 8 \n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038e_mimi.js"], tests, REF)
