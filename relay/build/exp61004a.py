import json

D = "__INSERT_TABLE__"
KEY = "chronologz61004"
NAME = "ChronologZ"
REF = "pldb.io/concepts/chronologz.html"


class Source(str):
    pass


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\": out.append("\\\\")
        elif ch == "'": out.append("\\'")
        elif ch == "\n": out.append("\\n")
        elif ch == "\r": out.append("\\r")
        elif ch == "\t": out.append("\\t")
        elif o < 32 or o >= 127: out.append(f"\\x{o:02x}")
        else: out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    return [s[i : i + size] for i in range(0, len(s), size)] if s else []


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    goals = []
    for ch in _chunk(left):
        goals.append("write('" + _esc_sq(ch) + "')")
    goals.append("write('" + D + "')")
    for ch in _chunk(right):
        goals.append("write('" + _esc_sq(ch) + "')")
    res = Source("?- " + ", ".join(goals) + ".\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@CZ_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@CZ_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "Temporal logic programming over Z (first/next/prev, Horn clauses, arithmetic & queries) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "first pow2(1).\n"
        "next pow2(N) :- pow2(X), N is X * 2.\n"
        "?- pow2(V) @ 5, write(V), nl.\n",
        "32\n",
    ),
    (
        "first seed(7).\n"
        "next shifted(X) :- seed(X).\n"
        "prev restored(Y) :- shifted(Y).\n"
        "first prev past(42).\n"
        "?- next prev restored(A), past(B) @ -1, write(A), write(':'), write(B), nl.\n",
        "7:42\n",
    ),
    (
        "append([], Ys, Ys).\n"
        "append([H|T], Ys, [H|Zs]) :- append(T, Ys, Zs).\n"
        "?- append([1, 2], [3, 4], R), write(R), nl.\n",
        "[1,2,3,4]\n",
    ),
    (
        emit("a'b\\c\nd\n__INSERT_TABLE__").replace(D, "Z"),
        "a'b\\c\nd\nZ",
    ),
]

bad = [
    "?- undefined_pred(X).\n",
    "?- X is 1 // 0.\n",
    "?- 1 = 2.\n",
    "unclosed(X\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004a.py", KEY], tests, REF)
