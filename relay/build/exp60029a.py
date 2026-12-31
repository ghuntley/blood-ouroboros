import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "mapper60029": [
        "MAPPER",
        "Unisys MAPPER / BIS run script variables, output area, @BRK/-0, @LCH, @IF/@GTO, @DSP/@OUT / C17 WASI",
    ]
}


def _esc(s):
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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'@OUT "{_esc(left)}{D}{_esc(right)}"\n@END\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="mapper60029"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"mapper60029": emit}

tests = [
    (
        ". MAPPER Output Area + BRK + DSP\n@LDV <A>I3=6, <B>I3=7\n@CHG <P> <A>*<B>\nProduct=<P>\n@BRK\n@DSP,-0\n",
        "Product=42\n",
    ),
    (
        "@LDV <I>I2=1, <SUM>I4=0\n@LOOP:\n@CHG <SUM> <SUM>+<I>\n@INC <I>\n@IF <I> <= 5 GTO @LOOP\n@OUT <SUM>\n",
        "15",
    ),
    (
        '@LDV <MSG>S12="hello world"\n<MSG>\n@BRK\n@LCH,-0,1,1 "world"/"MAPPER"\n@DSP,-0\n',
        "hello MAPPER\n",
    ),
    (
        '@LDV <X>I2=10\n@IF <X> > 5 GTO @OK\n@OUT "bad"\n@END\n@OK:\n@OUT "ok"\n@END\n',
        "ok",
    ),
]

bad = {
    "mapper60029": [
        "@UNKNOWN <X>=1\n",
        "@OUT <MISSING>\n",
        "@GTO @NOPE\n",
        '@OUT "unterminated\n',
    ]
}


def register(reg):
    reg(
        "mapper60029",
        "exp60029a",
        [],
        tests,
        "en.wikipedia.org/wiki/MAPPER",
    )
