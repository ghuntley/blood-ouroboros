import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "ldl60029": [
        "LDL",
        "Naqvi & Tsur Logic Data Language: Horn clauses <-, primitive sets {}, set negation ~, fixpoint, export queries / Python WASI",
    ]
}


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f'chunk(1, "{_esc(left)}").\n'
        f'chunk(2, "{D}").\n'
        f'chunk(3, "{_esc(right)}").\n'
        f"? chunk(_, S), write(S).\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="ldl60029"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"ldl60029": emit}

tests = [
    (
        "parent(alice, bob).\nparent(bob, carol).\nancestor(X, Y) <- parent(X, Y).\nancestor(X, Y) <- parent(X, Z), ancestor(Z, Y).\n? ancestor(alice, D).\n",
        "ancestor(alice, bob)\nancestor(alice, carol)\n",
    ),
    (
        "child(joe, peter).\nchild(joe, john).\nchild(joe, lisa).\nkids(P, <C>) <- child(P, C).\nexport kids(joe, S).\n",
        "kids(joe, {john, lisa, peter})\n",
    ),
    (
        "emp(ada, 1985).\nemp(grace, 1979).\nemp(barbara, 1988).\nsenior(Name) <- emp(Name, Y), Y > 1981, ~retired(Name).\nretired(barbara).\n? senior(Who).\n",
        "senior(ada)\n",
    ),
    (
        'team(bill, {red, mac}).\n? team(bill, S), M in S, write(M), write(" ").\n',
        "mac red ",
    ),
]

bad = {
    "ldl60029": [
        "p(X) <- ~p(X).\n? p(1).\n",
        "? write(Unbound).\n",
        "broken syntax\n",
    ]
}


def register(reg):
    reg(
        "ldl60029",
        "python",
        ["-B", "/tools/exp60029e.py", "ldl60029"],
        tests,
        "pldb.io/concepts/ldl.html",
    )
