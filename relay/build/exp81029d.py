import json

D = "__INSERT_TABLE__"
K = "dipdup81029"


class Source(str):
    pass


def _balanced_brackets(s: str) -> bool:
    depth = 0
    for ch in s:
        if ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def emit_dipdup(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not _balanced_brackets(raw):
        raise ValueError("DipDup [...] lists require balanced square brackets")
    code = f"[{raw}]"
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    if not _balanced_brackets(d):
        raise ValueError("DipDup table must have balanced square brackets")
    return d


def _slot(t: str) -> str:
    m = "@@DIP_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "depth = 0\n"
        "for ch in d:\n"
        "    if ch == '[': depth += 1\n"
        "    elif ch == ']':\n"
        "        depth -= 1\n"
        "        if depth < 0: raise ValueError('unbalanced brackets')\n"
        "if depth != 0: raise ValueError('unbalanced brackets')\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "let depth = 0;\n"
        "for (let i = 0; i < d.length; i++) {\n"
        "  const ch = d[i];\n"
        "  if (ch === '[') depth++;\n"
        "  else if (ch === ']' && --depth < 0) throw new Error('unbalanced brackets');\n"
        "}\n"
        "if (depth !== 0) throw new Error('unbalanced brackets');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


SPECS = {
    K: (
        "DipDup",
        "Joy/Underload-inspired concatenative stack-of-lists esolang (^ dip, _ dup, ! pop, : cons, [...]) / QuickJS WASI",
        "https://github.com/AlephAlpha/DipDup",
        emit_dipdup,
        [
            ("[Hello, World!]", "Hello, World!"),
            ("[_:]_:", "[_:]_:"),
            ("[A][B][]:^!", "B"),
            ("[left][right]:", "[left]right"),
            ("[kept][discarded][!]^", "discarded"),
        ],
        [
            "[unclosed",
            "unopened]",
            "[[nested]",
            "",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029d_{k}.js"], tests, ref)
