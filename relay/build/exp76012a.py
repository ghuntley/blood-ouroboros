import json

D = "__INSERT_TABLE__"
SLOT = "__EXP760_SLOT__"


class Source(str):
    pass


def _esc_cstr(s):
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
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def emit_twocode(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(
        "{ i~0;\n"
        f': *i~"{body}";\n'
        ": 0 }v\n"
        "/====<\n"
        "\\>{!*i}=S={putc(*i)}=\\\n"
        " ^      #            |\n"
        " \\======{i~i+1}======/\n"
    )
    t.raw = raw
    return t


labels = {
    "twocode76012": ["Twocode", "Fergusq 2014 2D control-flow grid + Onecode blocks / QuickJS WASI"],
}

wrap = {
    "twocode76012": emit_twocode,
}

bad = {
    "twocode76012": [
        "{ putn(1)\n",
        ">{ x~5 }===?\n",
        "{ putn(10 / 0) }#\n",
    ],
}


def register(reg):
    reg(
        "twocode76012",
        "qjs",
        ["--std", "--script", "/tools/exp76012a_twocode76012.js"],
        [
            (
                ">{x~7}==v  {n}n#\n"
                "v{x~x+1}<  |\n"
                ">{t~1}{n~1}+===v\n"
                ">====={t=x}Z===v\n"
                "^{t~t+1}{n~n*t}<\n",
                "5040",
            ),
            (
                "{ i~0;\n"
                ": *i~\"Hi\\n\";\n"
                ": 0 }v\n"
                "/====<\n"
                "\\>{!*i}=S={putc(*i)}=\\\n"
                " ^      #            |\n"
                " \\======{i~i+1}======/\n",
                "Hi\n",
            ),
            (
                "{ p~10;\n"
                ": *p~[11,22,33];\n"
                ": *(p+1)+*(p+2) }n{65}c#\n",
                "55A",
            ),
            (
                ">{a~0;b~1;k~0}=v\n"
                "/==============<\n"
                "\\>{c~a+b;a~b;b~c;k~k+1}={!(k=6)}S={putn(b)}#\n"
                " ^                              |\n"
                " \\==============================/\n",
                "13",
            ),
        ],
        "esolangs.org/wiki/Twocode",
    )


def dyn(d, k=None):
    return d


def _slot(t):
    m = SLOT
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )
