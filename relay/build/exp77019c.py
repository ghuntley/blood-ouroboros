D = "__INSERT_TABLE__"


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_cpp_str(s):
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
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _pick_tag(t):
    tag = "~T0~"
    i = 0
    while tag in t:
        i += 1
        tag = f"~T{i}~"
    return tag


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'@cpp\nstd::cout << "{_escape_cpp_str(left)}{D}{_escape_cpp_str(right)}";\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    "conflate77019": [
        "Conflate",
        "Polyglot language combining @python, @cpp, @rust, @java, @go, and @javascript blocks with typed in/out boundaries and cross-language calls / Python WASI",
    ]
}

wrap = {"conflate77019": emit}

tests = {
    "conflate77019": [
        (
            "@python(out: seed: int)\n"
            "seed = 40\n"
            'local_note = "This stays inside the block"\n'
            "@cpp(in: seed: int; out: answer: int)\n"
            "int answer = seed.as<int>() + 2;\n"
            "@python(in: answer: int)\n"
            "print(answer)\n",
            "42\n",
        ),
        (
            "@python\n"
            "def square(n):\n"
            "    return n * n\n"
            "@rust\n"
            "fn bump(x: i64) -> i64 {\n"
            "    return x + 1;\n"
            "}\n"
            "@cpp\n"
            "std::cout << square(12) << \":\" << bump(9) << std::endl;\n",
            "144:10\n",
        ),
        (
            "@go(out: total: int)\n"
            "total := 0\n"
            "for i := 1; i <= 4; i++ {\n"
            "    total += i;\n"
            "}\n"
            "@java(in: total: int)\n"
            "if (total == 10) {\n"
            '    System.out.print("sum=10;");\n'
            "}\n"
            "@javascript\n"
            'console.log("done");\n',
            "sum=10;done\n",
        ),
    ]
}

bad = {
    "conflate77019": [
        "@cpp(in: missing: int)\nstd::cout << missing;\n",
        '@python(out: x: int)\nx = "wrong_type"\n',
        "@unknownlang\nprint(1)\n",
    ]
}


def register(reg):
    reg(
        "conflate77019",
        "python",
        ["-B", "/tools/exp77019c.py", "conflate77019"],
        tests["conflate77019"],
        "github.com/Hacker-lot/conflate",
    )
