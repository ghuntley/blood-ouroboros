D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_dq(s):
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


def emit_esolangspec(raw):
    assert raw.count(D) == 1
    assert raw.isascii()
    left, right = raw.split(D)
    parts = [
        "out is an esolang invented by ouroboros.\n",
        "==Memory==\n",
        "This esolang has an accumulator.\n",
        "==Commands==\n",
    ]
    idx = 0
    for ch in _chunk(left):
        parts.append(f'* c{idx}: Print "{_esc_dq(ch)}"\n')
        idx += 1
    parts.append(f'* c{idx}: Print "{D}"\n')
    idx += 1
    for ch in _chunk(right):
        parts.append(f'* c{idx}: Print "{_esc_dq(ch)}"\n')
        idx += 1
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
    marker = "@@W76024"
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
    "esolangspec76024": (
        "Esolang spec",
        "Specification-style esolang (header, stack/queue/accumulator/tape memory, conditional jumps, arithmetic, Print) / CPython WASI",
        "https://esolangs.org/wiki/Esolang_spec",
        emit_esolangspec,
        [
            (
                "Fact is an esolang invented by None1.\n"
                "==Memory==\n"
                "This esolang has a stack and an accumulator.\n"
                "==Commands==\n"
                "* a: Store 1 in the accumulator and push 5 into stack.\n"
                "* loop: Pop stack, multiply accumulator by it.\n"
                "* dec: Add it by 0.\n" if False else
                "Sum is an esolang invented by Tester.\n"
                "==Memory==\n"
                "This esolang has a stack and an accumulator.\n"
                "==Commands==\n"
                "* init: Store 4 in the accumulator and push 10 into stack.\n"
                "* step: Get value of accumulator, add stack top by it, add accumulator by -1.\n"
                "* cond: If accumulator is nonzero, jump to matching step.\n"
                "* done: Pop stack and print it as an integer.\n",
                "20",
            ),
            (
                "TapeDemo is an esolang invented by Alice.\n"
                "==Memory==\n"
                "This esolang has a queue and a tape.\n"
                "==Commands==\n"
                "* a: Store 65 in current cell, move the tape pointer 1 cell right, store 66 in current cell.\n"
                "* b: Move the tape pointer 1 cell left, get value of current cell, print it as an ASCII character.\n"
                "* c: Move the tape pointer 1 cell right, get value of current cell, print it as an ASCII character.\n",
                "AB",
            ),
            (
                "QueueDemo is an esolang invented by Bob.\n"
                "==Memory==\n"
                "This esolang has a queue.\n"
                "==Commands==\n"
                "* a: Push 7 into queue and push a copy of queue front at queue back.\n"
                "* b: Add queue front by 3 and pop queue.\n"
                '* c: Print it as an integer and print ":OK\\n".\n',
                "10:OK\n",
            ),
        ],
        [
            "MissingHeader\n==Memory==\nThis esolang has a stack.\n==Commands==\n* a: Print \"x\"\n",
            "Bad is an esolang invented by X.\n==Memory==\nThis esolang has nothing.\n==Commands==\n* a: Print \"x\"\n",
            "Bad2 is an esolang invented by X.\n==Memory==\nThis esolang has an accumulator.\n==Commands==\n* a: Jump to matching nonexistent\n",
        ],
    ),
}


labels = {k: [v[0], v[1]] for k, v in SPECS.items()}
wrap = {k: v[3] for k, v in SPECS.items()}
bad = {k: v[5] for k, v in SPECS.items()}


def register(reg):
    for k, v in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp76024a.py", k], v[4], v[2])
