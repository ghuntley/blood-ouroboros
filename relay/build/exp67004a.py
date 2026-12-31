import json

D = "__INSERT_TABLE__"
KEY = "hvm67004"
NAME = "hvm"
REF = "github.com/HigherOrderCO/HVM"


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
    code = f'@Main = (++ {_esc_dquote(left)} (++ "{D}" {_esc_dquote(right)}))\n'
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@HVM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@HVM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "HigherOrderCO HVM interaction-combinator IR / CPython WASI"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "@sum(n) = ~ n {\n"
            "  #0: 0\n"
            "  #1+p: (+ n (@sum p))\n"
            "}\n"
            "@Main = (@sum 10)\n",
            "55\n",
        ),
        (
            "// Interaction combinator superposition & duplication\n"
            "@dup_pair = ! &0{a b} = &0{12 30}; (+ a b)\n"
            "@Main = @dup_pair\n",
            "42\n",
        ),
        (
            "@apply2(f x) = (f (f x))\n"
            "@Main = (@apply2 λn (* n 3) 5)\n",
            "45\n",
        ),
    ]
}

bad = {
    KEY: [
        "@Helper = 42\n",
        "@Main = (@Missing 1)\n",
        "@Main = (/ 10 0)\n",
    ]
}


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp67004a.py", KEY], tests[KEY], REF)
