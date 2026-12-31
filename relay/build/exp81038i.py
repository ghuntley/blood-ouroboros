D = "__INSERT_TABLE__"
K = "djawa81038"
NAME = "djawa-script"
REF = "https://github.com/elepepdev/djawa-script"


class Source(str):
    pass


def _esc_str(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("djawa-script cetakno wrapper requires trailing LF")
    left, right = raw[:-1].split(D)
    prog = f'cetakno("{_esc_str(left)}{D}{_esc_str(right)}")\n'
    res = Source(prog)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + "a")
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


labels = {
    K: [
        NAME,
        "Javanese block-based language (iki iku/jarno/yoiku/terus-mbari/lek/kanggo/gawe/lakoni/cocok/cetakno) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        "iki iku x yoiku 10\nx yoiku 20",
        "cetakno(missingVar)",
        "pasten(1 tambah 1 plek 3, \"gagal\")",
        "lek (tenan) terus\n  cetakno(1)",
        "cetakno(10 bagi 0)",
    ]
}


def register(reg):
    t1 = (
        "gawe area(l, w) terus\n"
        "  balekno l ping w\n"
        "mbari\n"
        "iki iku xs yoiku [1, 2, 3]\n"
        "iki iku doubled yoiku xs.petakake(n lakoni n ping 2)\n"
        "jarno score yoiku 0\n"
        "kanggo i soko 1..4 terus\n"
        "  score tambahKaro i\n"
        "mbari\n"
        "iki iku st yoiku score luwihGedhePodo 10 ta \"OK\" lek gak \"LOW\"\n"
        "pasten(area(3, 4) plek 12)\n"
        "cetakno(area(6, 7), doubled[2], st)\n"
    )
    t2 = (
        "cacah Werna yoiku abang, ijo, biru yoiku 10, ungu mbari\n"
        "struktur Titik terus x, y mbari\n"
        "jarno p yoiku anyar Titik(3, 4)\n"
        "jarno k yoiku 0\n"
        "cetakno(Werna.ungu, Werna.jenenge(10), k utowoYenKosong 99, p.x tambah p.y)\n"
    )
    t3 = (
        "jarno out yoiku \"\"\n"
        "kanggo x soko [-2, 0, 2] terus\n"
        "  cocok x terus\n"
        "    kalo 0 dadi out tambahKaro \"Z\"\n"
        "    kalo v ngendi v luwihCilik 0 dadi out tambahKaro \"N\"\n"
        "    kalo _ dadi out tambahKaro \"P\"\n"
        "  mbari\n"
        "mbari\n"
        "cetakno(out)\n"
    )
    tests = [
        (t1, "42 6 OK\n"),
        (t2, "11 biru 0 7\n"),
        (t3, "NZP\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038i_djawa.js"], tests, REF)
