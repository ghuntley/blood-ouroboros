import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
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
    a, b = raw.split(D)
    t = Source(f'?- write("{_esc(a)}{D}{_esc(b)}").\n')
    t.raw = raw
    t.k = "login60010"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"login60010": emit}
labels = {
    "login60010": [
        "LOGIN",
        "Order-sorted psi-terms, GLB inheritance and Horn clauses / CPython WASI",
    ]
}

tests = [
    (
        "% Taxonomy GLB unification & feature inheritance\n"
        "employee < person.\n"
        "student < person.\n"
        "workstudy < employee, student.\n"
        "?- X = employee(dept => cs), X = student(year => 3), write(X).\n",
        "workstudy(dept => cs, year => 3)",
    ),
    (
        "% Coreference psi-term matching\n"
        "person < top.\n"
        "same_surname(P) :-\n"
        "  P isa person(name => n(last => L), father => person(name => n(last => L))),\n"
        "  write(L).\n"
        "?- same_surname(person(name => n(last => \"Turing\"), father => person(name => n(last => \"Turing\")))).\n",
        "Turing",
    ),
    (
        "% Recursive Horn clause factorial\n"
        "fact(0, 1).\n"
        "fact(N, R) :- N > 0, N1 is N - 1, fact(N1, R1), R is N * R1.\n"
        "?- fact(5, F), write(F), nl.\n",
        "120\n",
    ),
]

bad = [
    "a < b. b < a. ?- write(1).",
    "employee < person. student < person. ?- X = employee(a => 1), X = student(b => 2).",
    "?- write(\"unclosed).",
]


def register(reg):
    reg(
        "login60010",
        "python",
        ["-B", "/tools/exp60010d.py", "login60010"],
        tests,
        "pldb.io/concepts/login.html",
    )
