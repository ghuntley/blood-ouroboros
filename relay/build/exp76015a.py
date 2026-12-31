"""Build module for Wave 760 Lane 15 (part15.csv): Pointer B."""
D = "__INSERT_TABLE__"
_HDR = "118118e818eQ9" + "e4e7e8O0PY18118181818eQDO"


class Source(str):
    def __new__(cls, text, raw):
        obj = super().__new__(cls, text)
        obj.raw = raw
        return obj


labels = {
    "pointerb76015": [
        "PointerB",
        "Ilari 2010 stack and relative code-memory language / CPython WASI",
    ],
}

refs = {
    "pointerb76015": "esolangs.org/wiki/Pointer_B",
}

tests = {
    "pointerb76015": [
        (
            "118e41OHWe41OeWe41OlWe41OlWe41OoWe41O,#\n"
            "We41O We41OWWe41OoWe41OrWe41OlWe41OdWe41O!W41O\n"
            "W0P",
            "Hello, World!\n",
        ),
        (
            "118e8e8eQ1812312eV8eW19DW0P",
            "BA",
        ),
        (
            "i18e818eQ11818Q118e8eQ118181818Q118e8eQ11818Q118e8eQ118181818Q118e88118188#comment\n666",
            "K",
        ),
    ],
}

bad = {
    "pointerb76015": [
        "",
        "!",
        "10B",
        "0V",
        "1",
    ],
}


def _emit_pointerb(raw):
    if not isinstance(raw, str) or not raw.isascii():
        raise ValueError("Pointer B requires ASCII source")
    if D not in raw or "\x00" in raw:
        raise ValueError("Pointer B wrapper requires __INSERT_TABLE__ and no NUL bytes")
    return Source(_HDR + raw + "\x00", raw)


wrap = {
    "pointerb76015": _emit_pointerb,
}


def dyn(d, k=None):
    return d


def _unique_tag(t):
    for cand in ("@TBL@", "~TBL~", "!TBL!", "^TBL^"):
        if cand not in t:
            return cand
    i = 0
    while True:
        cand = f"@T{i}@"
        if cand not in t:
            return cand
        i += 1


def py_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("py_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"d='{D}'\nprint({body!r}.replace({tag!r},d),end='')\n"


def _js_sq(s):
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
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def js_wrap(t):
    if not isinstance(t, str) or not t.isascii() or t.count(D) != 1:
        raise ValueError("js_wrap requires ASCII template with single __INSERT_TABLE__")
    tag = _unique_tag(t)
    body = t.replace(D, tag)
    return f"const d='{D}';std.out.puts('{_js_sq(body)}'.split('{tag}').join(d));\n"


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp76015a.py", k], tests[k], refs[k])
