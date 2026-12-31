import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _emit_chunks(text, out):
    i = 0
    n = len(text)
    while i < n:
        j = i
        while j < n and 32 <= ord(text[j]) < 127:
            j += 1
        if j > i:
            seg = text[i:j].replace('"', '""')
            out.append('PRINT("' + seg + '"),\n')
            i = j
        else:
            out.append(f"PRINTC({ord(text[i])}),\n")
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = [
        "# BC NELIAC stream emitter #\n",
        "INTEGER OK,\n",
        "$\n",
        "1 => OK,\n",
    ]
    _emit_chunks(before, out)
    out.append('PRINT("' + D + '"),\n')
    _emit_chunks(after, out)
    out.append("$\n")
    res = Source("".join(out))
    res.raw = raw
    return res


def dyn(d, k=None):
    return d


def py_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "print(" + json.dumps(body) + ".replace(" + json.dumps(tok) + ', "' + D + '"), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "std.out.puts(" + json.dumps(body) + ".split(" + json.dumps(tok) + ').join("' + D + '"));\n'


labels = {
    "bcneliac60016": [
        "BC NELIAC",
        "Berkeley Computer NELIAC right-assignment ALGOL-58 subset / C17 WASI",
    ]
}
wrap = {"bcneliac60016": emit}
bad = {"bcneliac60016": "# unterminated\n$ 1 => => X $"}

tests = [
    (
        "# Chained => and array indexing #\n"
        "INTEGER A, B, C, D(5),\n"
        "$\n"
        "1 => A => B,\n"
        "A + B => C,\n"
        "C * 21 => D(3),\n"
        "PRINT(D(3)),\n"
        "$\n",
        "42",
    ),
    (
        "# FOR step-until loop #\n"
        "INTEGER S, I,\n"
        "$\n"
        "0 => S,\n"
        "FOR I = 1 (2) 9 DO S + I => S,\n"
        "PRINT(S),\n"
        "$\n",
        "25",
    ),
    (
        "# IF THEN ELSE and GO TO #\n"
        "INTEGER N, ACC,\n"
        "$\n"
        "5 => N, 1 => ACC,\n"
        "L1: IF N <= 1 THEN GO TO DONE,\n"
        "ACC * N => ACC,\n"
        "N - 1 => N,\n"
        "GO TO L1,\n"
        "DONE: PRINT(ACC),\n"
        "$\n",
        "120",
    ),
    (
        "# PROCEDURE call #\n"
        "PROCEDURE SQ(X);\n"
        "$ RETURN X * X; $\n"
        "$\n"
        "PRINT(SQ(7)),\n"
        "$\n",
        "49",
    ),
]


def register(reg):
    reg(
        "bcneliac60016",
        "exp60016c",
        [],
        tests,
        "dl.acm.org/doi/10.1145/366663.366664",
    )
