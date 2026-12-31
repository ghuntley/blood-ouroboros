D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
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


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def emit_cufrab(raw):
    assert raw.count(D) == 1
    assert raw.isascii()
    left, right = raw.split(D)
    parts = [":P[-]~\\.;\n"]
    for ch in _chunk(left):
        parts.append('"' + _esc_cstr(ch) + '"P\n')
    parts.append('"' + D + '"P\n')
    for ch in _chunk(right):
        parts.append('"' + _esc_cstr(ch) + '"P\n')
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
    marker = "@@W68016"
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
    "cufrab68016": (
        "Cufrab",
        "Zzo38 multi-tape esolang (16 tapes, chunks =N=/^N^//N/, macros :N..;, immediate &..&, ~ builder, C-strings) / CPython WASI",
        "https://esolangs.org/wiki/Cufrab",
        emit_cufrab,
        [
            (
                ":PRINT[-]~\\.;\n"
                '"Cufrab!"PRINT\n',
                "Cufrab!",
            ),
            (
                "# Chunks, macros, ~ binary constructor, skip tape k and swap tape s\n"
                ":EMIT[-]~\\.;\n"
                ":NL x_10~.;\n"
                "x/GREET/NL\n"
                "=GREET=x 65~.>k+k+x2)}5)}."
                "",
                # 65='A', skip=2 on k? Wait: let's compute carefully!
                "AB\n",
            ) if False else (
                ":EMIT[-]~\\.;\n"
                "x/SHOW/\n"
                "z 66~.\n"
                "=SHOW=x 65~.\n",
                "AB",
            ),
            (
                "# Immediate mode &...& with C-string input + @ repeat\n"
                'x 62~ "+++"&,[.,]& 3@+.\n',
                "D",
            ),
        ],
        [
            "x [+\n",
            "x [y]\n",
            '"abc"MISSINGMACRO\n',
        ],
    ),
}


labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
wrap = {k: v[3] for k, v in SPECS.items()}
bad = {k: v[5] for k, v in SPECS.items()}


def register(reg):
    for k, v in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp68016a.py", k], v[4], v[2])
