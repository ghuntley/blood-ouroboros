import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _emit_chunks(text, out):
    i = 0
    n = len(text)
    while i < n:
        j = i
        while j < n and 32 <= ord(text[j]) < 127 and text[j] not in "'\\":
            j += 1
        if j > i:
            out.append("write('" + text[i:j] + "') *\n")
            i = j
        else:
            out.append(f"put({ord(text[i])}) *\n")
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = ["?- "]
    _emit_chunks(before, out)
    out.append('write("' + D + '") *\n')
    _emit_chunks(after, out)
    out.append("one.\n")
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
    "lygon60016": [
        "Lygon",
        "Harland-Pym-Winikoff linear logic programming subset / C17 WASI",
    ]
}
wrap = {"lygon60016": emit}
bad = {"lygon60016": "edge(a, b).\n?- edge(a, b) * edge(a, b).\n"}

tests = [
    (
        "% Cyclic graph path finding consuming each edge once\n"
        "edge(a, b).\n"
        "edge(b, a).\n"
        "edge(b, c).\n"
        "! (path(X, Y) <- edge(X, Y)).\n"
        "! (path(X, Y) <- edge(X, Z) * path(Z, Y)).\n"
        "?- path(a, c) * write(reached_c).\n",
        "reached_c",
    ),
    (
        "% Linear state toggle with @ choice and * tensor\n"
        "state(off).\n"
        "! (toggle(Next) <- (state(on) * Next = off) @ (state(off) * Next = on)).\n"
        "?- toggle(S) * write(S).\n",
        "on",
    ),
    (
        "% Classical ! exponential recursion with arithmetic\n"
        "! (fact(0, 1)).\n"
        "! (fact(N, F) <- N > 0 * N1 is N - 1 * fact(N1, F1) * F is (N * F1)).\n"
        "?- fact(5, R) * write(R).\n",
        "120",
    ),
    (
        "% List append and linear token consumption\n"
        "token(ok).\n"
        "! (app([], Ys, Ys)).\n"
        "! (app([X|Xs], Ys, [X|Zs]) <- app(Xs, Ys, Zs)).\n"
        "?- app([1, 2], [3], [1, 2, 3]) * token(T) * write(T).\n",
        "ok",
    ),
]


def register(reg):
    reg(
        "lygon60016",
        "exp60016f",
        [],
        tests,
        "pldb.io/concepts/lygon.html",
    )
