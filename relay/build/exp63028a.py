D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_zpl_fh(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in ("_", "^", "~") or o < 32 or o >= 127:
            out.append(f"_{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def emit_zebra(raw):
    assert raw.count(D) == 1
    assert raw.isascii()
    left, right = raw.split(D)
    parts = ["^XA\n"]
    for ch in _chunk(left):
        parts.append("^FH_^FD" + _esc_zpl_fh(ch) + "^FS\n")
    parts.append("^FD" + D + "^FS\n")
    for ch in _chunk(right):
        parts.append("^FH_^FD" + _esc_zpl_fh(ch) + "^FS\n")
    parts.append("^XZ\n")
    text = "".join(parts)
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    return res


def _wrap_common(t):
    assert t.count(D) == 1
    assert t.isascii()
    left, right = t.split(D)
    marker = "@@W63028"
    while marker in t:
        marker += "Z"
    ctrl = sorted({ord(ch) for ch in t if ord(ch) < 32 and ch not in ("\n", "\r", "\t")} | ({127} if "\x7f" in t else set()))

    def encode_half(s):
        s = (
            s.replace("\\", marker + "b")
            .replace('"', marker + "d")
            .replace("'", marker + "q")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    "zebra63028": (
        "Zebra, ZPL, ZPL2",
        "Zebra Programming Language / ZPL II (^XA/^XZ, ^DF/^XF/^FN templates, ^SN/^PQ serialization, ^FH hex) / CPython WASI",
        "https://en.wikipedia.org/wiki/Zebra_(programming_language)",
        emit_zebra,
        [
            (
                "^XA\n"
                "^FX Stored format template macro^FS\n"
                "^DFR:BADGE.ZPL^FS\n"
                "^FO20,20^A0N,30,30^FN1^FS\n"
                "^FO20,60^FD|^FS\n"
                "^FO20,100^FN2^FS\n"
                "^XZ\n"
                "^XA\n"
                "^XFR:BADGE.ZPL^FS\n"
                "^FN1^FDZEBRA^FS\n"
                "^FN2^FD2026^FS\n"
                "^XZ\n",
                "ZEBRA|2026",
            ),
            (
                "^XA\n"
                "^FO10,10^SN005,2,Y^FS\n"
                "^FO10,30^FD;^FS\n"
                "^PQ3\n"
                "^XZ\n",
                "005;007;009;",
            ),
            (
                "^XA\n"
                "^FO50,50^ADN,36,20^FH_^FDHEX_3aA_5eB_0a^FS\n"
                "^XZ\n",
                "HEX:A^B\n",
            ),
        ],
        [
            "^XA\n^FDUNCLOSED\n^XZ\n",
            "^XA\n^XFR:MISSING.ZPL^FS\n^XZ\n",
            "^FO10,10^FDNO_XA^FS\n",
        ],
    ),
}


labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
wrap = {k: v[3] for k, v in SPECS.items()}
bad = {k: v[5] for k, v in SPECS.items()}


def register(reg):
    for k, v in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp63028a.py", k], v[4], v[2])
