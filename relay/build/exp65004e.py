import json

D = "__INSERT_TABLE__"
KEY = "signal65004"
NAME = "SIGNAL"
REF = "en.wikipedia.org/wiki/SIGNAL_(programming_language)"


class Source(str):
    pass


def _esc_dquote(s):
    out = ['"']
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
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f'INPUT s = [{_esc_dquote(left)}, "{D}", {_esc_dquote(right)}];\n'
        "process Relay = (? string s; ! string o;)\n"
        "let\n"
        "  o := s;\n"
        "tel;\n"
        "PRINT RAW o;\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@SIGNAL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@SIGNAL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "INRIA synchronous polychronous dataflow language / CPython WASI"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "INPUT y = [3, -5, 0, -2, 7];\n"
            "process AbsVal = (? integer y; ! integer x;)\n"
            "let\n"
            "  x := (y when (y >= 0)) default ((-y) when (y < 0));\n"
            "tel;\n",
            "x=[3, 5, 0, 2, 7]\n",
        ),
        (
            "INPUT x = [1, 2, 3, 4];\n"
            "process Accum = (? integer x; ! integer s;)\n"
            "let\n"
            "  s := x + (s $ init 0);\n"
            "tel;\n",
            "s=[1, 3, 6, 10]\n",
        ),
        (
            "INPUT a = [10, _, 30, _];\n"
            "INPUT b = [1, 2, 3, 4];\n"
            "process Merge = (? integer a, b; ! integer o;)\n"
            "let\n"
            "  o := a default (b * 100);\n"
            "tel;\n",
            "o=[10, 200, 30, 400]\n",
        ),
    ]
}

bad = {
    KEY: [
        "INPUT a = [1, _]; INPUT b = [1, 2]; process C = (? integer a, b; ! integer o;) let a ^= b; o := b; tel;\n",
        "INPUT x = [1, 2]; process Cyc = (? integer x; ! integer y;) let y := z + 1; z := y + 1; tel;\n",
        "INPUT x = [1, 2];\n",
    ]
}


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65004e.py", KEY], tests[KEY], REF)
