import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _escape_t2b_str(s):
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
        elif o < 32 or o == 127:
            out.append("\\u{%x}" % o)
        else:
            out.append(ch)
    return "".join(out)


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
    prog = f'str "{_escape_t2b_str(left)}{D}{_escape_t2b_str(right)}"\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    "t2b77019": [
        "t2b",
        "thosakwe t2b text macro language for building binary/text output (u8..u64, str/strl, set/get, times, if, macro) / Python WASI",
    ]
}

wrap = {"t2b77019": emit}

tests = {
    "t2b77019": [
        (
            "# integers and strings\n"
            "u8 72\n"
            "u8 0x69\n"
            'strl "!"\n'
            "u8 0b01001111\n"
            "u8 0o113\n"
            "endl\n",
            "Hi!\nOK\n",
        ),
        (
            "# variables, times loop, and if/=\n"
            'set prefix (str "[")\n'
            "times 3\n"
            "    get prefix\n"
            "    if = (get i) 1 str mid endif\n"
            '    str "]"\n'
            "endtimes\n"
            "endl\n",
            "[][mid][]\n",
        ),
        (
            "# macros and early return\n"
            "macro emit_twice x\n"
            "begin\n"
            "    times 2\n"
            "        str (get x)\n"
            "    endtimes\n"
            "endmacro\n"
            'emit_twice "ok"\n'
            "if = 1 1\n"
            "    str !\n"
            "    return\n"
            "endif\n"
            'str "UNREACHABLE"\n',
            "okok!",
        ),
    ]
}

bad = {
    "t2b77019": [
        "",
        "times 3 str a",
        "get undefined_var",
        'str "unterminated',
    ]
}


def register(reg):
    reg(
        "t2b77019",
        "python",
        ["-B", "/tools/exp77019a.py", "t2b77019"],
        tests["t2b77019"],
        "github.com/thosakwe/t2b",
    )
