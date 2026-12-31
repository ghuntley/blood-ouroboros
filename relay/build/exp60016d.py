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
            seg = text[i:j].replace("\\", "\\\\").replace('"', '\\"')
            out.append('out "' + seg + '";\n')
            i = j
        else:
            out.append(f"WRITEC {ord(text[i])};\n")
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = ["LET out IS \\s. WRITE s IN (\n"]
    _emit_chunks(before, out)
    out.append('out "' + D + '";\n')
    _emit_chunks(after, out)
    out.append("0)\n")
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
    "gedanken60016": [
        "Gedanken",
        "Reynolds typeless lambda, references and functional vectors / C17 WASI",
    ]
}
wrap = {"gedanken60016": emit}
bad = {"gedanken60016": "LET x IS 1 IN x := 2"}

tests = [
    (
        "LET Y IS \\g. (LET u IS \\v. g (\\x. (v v) x) IN u u) IN\n"
        "LET fact IS Y (\\self. \\n. IF n <= 1 THEN 1 ELSE n * self (n - 1)) IN\n"
        "WRITE (fact 5)\n",
        "120",
    ),
    (
        "LET r IS REF 10 IN (r := DEREF r + 32; WRITE (DEREF r))\n",
        "42",
    ),
    (
        "LET CONS IS \\a. \\b. \\sel. IF sel THEN a ELSE b IN\n"
        "LET CAR IS \\p. p TRUE IN\n"
        "LET CDR IS \\p. p FALSE IN\n"
        "LET pair IS CONS 17 25 IN\n"
        "WRITE (CAR pair + CDR pair)\n",
        "42",
    ),
    (
        'LET v IS ["G", "E", "D"] IN (WRITE (v 0); WRITE (v 2); WRITE (LENGTH v))\n',
        "GD3",
    ),
]


def register(reg):
    reg(
        "gedanken60016",
        "exp60016d",
        [],
        tests,
        "dl.acm.org/doi/10.1145/362349.362364",
    )
