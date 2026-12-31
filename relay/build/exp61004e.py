import json

D = "__INSERT_TABLE__"
KEY = "fido61004"
NAME = "FIDO"
REF = "foldoc.org/FIDO"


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
    res = Source(":- " + ", ".join(goals) + ".\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@FIDO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@FIDO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "Finite-domain constraint logic language over Prolog (in/ins, #=/#< constraints, all_distinct, label) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "solve(A, B, C) :-\n"
        "  [A, B, C] ins 1..4,\n"
        "  all_distinct([A, B, C]),\n"
        "  A + B #= C,\n"
        "  A #< B,\n"
        "  label([A, B, C]).\n"
        ":- solve(A, B, C), write(A), write(','), write(B), write(','), write(C), nl.\n",
        "1,2,3\n",
    ),
    (
        "color_map(N, S, E, W) :-\n"
        "  [N, S, E, W] ins 1..4,\n"
        "  N #\\= E, N #\\= W, S #\\= E, S #\\= W, E #\\= W,\n"
        "  N #= 1, S #= 2,\n"
        "  label([N, S, E, W]).\n"
        ":- color_map(N, S, E, W), write(E), write('-'), write(W), nl.\n",
        "3-4\n",
    ),
    (
        "sum_list([], 0).\n"
        "sum_list([H|T], S) :- sum_list(T, S1), S is H + S1.\n"
        ":- sum_list([10, 20, 12], S), write(S), nl.\n",
        "42\n",
    ),
    (
        emit("a'b\\c\nd\n__INSERT_TABLE__").replace(D, "Z"),
        "a'b\\c\nd\nZ",
    ),
]

bad = [
    ":- X in 1..3, X #> 5, label([X]).\n",
    ":- [A, B] ins 1..1, all_distinct([A, B]), label([A, B]).\n",
    ":- 1 = 2.\n",
    ":- bad_syntax(.\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004e.py", KEY], tests, REF)
