"""Build module for Wave 750 Lane 14 (part14.csv): levy & tab."""
D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "levy75014": [
        "levy",
        "Andrej Bauer PL Zoo Call-by-Push-Value (CBPV) language / CPython WASI",
    ],
    "tab75014": [
        "tab",
        "Tkatchev functional stream, sequence and map language / CPython WASI",
    ],
}

refs = {
    "levy75014": "pldb.io/concepts/levy.html",
    "tab75014": "pldb.io/concepts/tab.html",
}

tests = {
    "levy75014": [
        (
            "(rec f -> fun n -> if n = 0 then return 1 else (f (n - 1)) to r in return (n * r)) 5\n",
            "120",
        ),
        (
            "let t = thunk (return (6 * 7)) in (force t) to x in return (x + 1)\n",
            "43",
        ),
        (
            "let p = (10, 32) in match p with (a, b) -> return (a + b)\n",
            "42",
        ),
    ],
    "tab75014": [
        (
            "sum((1..6).?[@ % 2 = 0].[@ * @])\n",
            "56",
        ),
        (
            'join("-", sort(uniq(split(",", "c,a,b,a"))))\n',
            "a-b-c",
        ),
        (
            "def fact(n) n < 2 ? 1 : n * fact(n - 1);\nfact(6)\n",
            "720",
        ),
    ],
}

bad = {
    "levy75014": [
        "force 42\n",
        "(fun x -> return x) to y in return y\n",
    ],
    "tab75014": [
        "sum(missing_seq)\n",
        "[1, 2\n",
    ],
}


def _c_escape(s):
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


def _check_raw(raw):
    if not isinstance(raw, str) or not raw.isascii() or raw.count(D) != 1:
        raise ValueError("raw must be ASCII containing __INSERT_TABLE__ exactly once")
    return raw.split(D)


def _wrap_source(raw, rendered):
    assert rendered.count(D) == 1 and rendered.isascii()
    t = Source(rendered)
    t.raw = raw
    return t


def _emit_levy(raw):
    left, right = _check_raw(raw)
    prog = f'print (("{_c_escape(left)}" ^ "{D}") ^ "{_c_escape(right)}")\n'
    return _wrap_source(raw, prog)


def _emit_tab(raw):
    left, right = _check_raw(raw)
    prog = f'"{_c_escape(left)}" + "{D}" + "{_c_escape(right)}"\n'
    return _wrap_source(raw, prog)


wrap = {
    "levy75014": _emit_levy,
    "tab75014": _emit_tab,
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
        reg(k, "python", ["-B", "/tools/exp75014a.py", k], tests[k], refs[k])
