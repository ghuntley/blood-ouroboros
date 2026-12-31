"""Module contract for exp800 lane 07: L-system and Brainrotix."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "lsys80007": [
        "L-system",
        "Lindenmayer parallel string-rewriting (D0L/D1L/D2L, implicit identity, adult halting) / CPython WASI",
    ],
    "brot80007": [
        "Brainrotix",
        "Polynomix-derived keyword esolang (67-only direct literal, tung/brr digits, spill/fuck strings) / CPython WASI",
    ],
}

refs = {
    "lsys80007": "esolangs.org/wiki/L-system",
    "brot80007": "esolangs.org/wiki/Brainrotix",
}

tests = {
    "lsys80007": [
        (
            "Symbols: {a, b}\n"
            "Rules:\n"
            "  a -> b\n"
            "  b -> ab\n"
            "Axiom: a\n"
            "Steps: 5\n",
            "bababbab",
        ),
        (
            "Symbols: {a, b}\n"
            "Rules:\n"
            "  b < a -> b\n"
            "  b -> a\n"
            "Axiom: baaaa\n",
            "aaaaa",
        ),
        (
            "Symbols: {a, b, c, W, X, Y, Z}\n"
            "Rules:\n"
            "  a < b > c -> X\n"
            "  b > c -> Y\n"
            "  a < b -> Z\n"
            "  b -> W\n"
            "Axiom: abc ab bc b\n"
            "Steps: 1\n",
            "aXc aZ Yc W",
        ),
        (
            "Symbols: {a, b, c}\n"
            "Rules:\n"
            "  b -> \n"
            "  a < a -> c\n"
            "Axiom: abba\n",
            "ac",
        ),
    ],
    "brot80007": [
        (
            "spill A fuck slay spill BC fuck lit pro\n",
            "ABC",
        ),
        (
            "roflmao arithmetic with 67 and tung/brr digits\n"
            "yap brr patapim thicc brr brr patapim period lit pro rn\n"
            "yap 67 cap tung tung sahur period lit pro\n",
            "4265",
        ),
        (
            "rofl comment block lmfao\n"
            "spill ababaxaba fuck fanum yap spill aba fuck spill 123 fuck period lit pro rn\n"
            "asshole fr brr patapim patapim rn lit pro\n",
            "123bax123A",
        ),
        (
            "x brainrot spill hello fuck rn\n"
            "yap x over period lit pro rn\n"
            "yap x smol period lit pro\n",
            "olleh5",
        ),
    ],
}

bad = {
    "lsys80007": [
        "Symbols: {a, b}\nRules:\n  a -> b\n",
        "Symbols: {a, b}\nRules:\n  a b\nAxiom: a\n",
        "Symbols: {a}\nRules:\n  a -> aa\nAxiom: a\n",
        "Symbols: {a}\nRules:\n  a -> a\nAxiom: a\nSteps: nope\n",
    ],
    "brot80007": [
        "42 lit pro\n",
        "spill unterminated lit pro\n",
        "tung tung tung tung tung sahur lit pro\n",
        "spill missing_print fuck\n",
    ],
}


def _wrap_lsystem(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    res = Source("Symbols: {*}\nRules:\nAxiom:\n" + raw)
    res.raw = raw
    return res


def _encode_brainrot_literal(s: str) -> str:
    # Split only if standalone " fuck" followed by whitespace/end appears in static left/right parts.
    parts = []
    pos = 0
    scan = 0
    while True:
        idx = s.find(" fuck", scan)
        if idx == -1:
            parts.append(f"spill {s[pos:]} fuck")
            break
        after = idx + 5
        if after >= len(s) or s[after].isspace():
            if idx > pos:
                parts.append(f"spill {s[pos:idx]} fuck")
            parts.append("asshole n slay spill fuck fuck")
            pos = after
            scan = after
        else:
            scan = after
    return " slay ".join(parts)


def _wrap_brainrotix(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_safe = " fuck" in left
    right_safe = " fuck" in right
    if not left_safe and not right_safe:
        code = f"spill {left}{D}{right} fuck lit pro\n"
    else:
        pieces = []
        if left:
            pieces.append(_encode_brainrot_literal(left))
        pieces.append(f"spill {D} fuck")
        if right:
            pieces.append(_encode_brainrot_literal(right))
        code = " slay ".join(pieces) + " lit pro\n"
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "lsys80007": _wrap_lsystem,
    "brot80007": _wrap_brainrotix,
}


def js_wrap(t: str) -> str:
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = "@@EXP80007_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t: str) -> str:
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = "@@EXP80007_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp80007a.py", k], tests[k], refs[k])
