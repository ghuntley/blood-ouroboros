import json

D = "__INSERT_TABLE__"
K = "getchl80038"
NAME = "Getchl"
REF = "https://esolangs.org/wiki/Getchl"


class Source(str):
    pass


def _emit_literal(s):
    if not s:
        return ""
    parts = []
    for i, chunk in enumerate(s.split('"')):
        if i > 0:
            # 34 ('"') via 10 * 3 + 4 = 34; works in empty Q mode cleanly
            parts.append("A3*4+.")
        if chunk:
            parts.append('"' + chunk + '".@')
    return "".join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = "Q" + _emit_literal(left) + '"' + D + '".@' + _emit_literal(right)
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = "@@GETCHL_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )


labels = {
    K: [
        NAME,
        'Tape-of-stacks esoteric shell (Q queue, " str, ( ) block, @ reduce, \' prime, arithmetic/bitwise) / QuickJS',
    ]
}

wrap = {K: emit}

bad = {
    K: [
        '"unterminated',
        "(12+",
        "12)",
        "{unclosed comment",
        "Z",
    ]
}


def register(reg):
    tests = [
        # 1. Arithmetic, accumulator (^/_), and printing: 10*6+5=65 ('A'), 12*5+6=66 ('B') -> "BA"
        ("A6*5+^C5*6+._.", "BA"),
        # 2. Block loop (@) countdown 5..1 using divisor-zero fail-break: "54321"
        ("5(:86*+.1-:0\\/$)@", "54321"),
        # 3. Queue mode toggle (Q) + tape move (L/R) + prime XOR ('|): "abxyC"
        ('Q"ab"L"xy"R.@L.@QF8\'|A6*+.', "abxyC"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp80038a_getchl.js"], tests, REF)
