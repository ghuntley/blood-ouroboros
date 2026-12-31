import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _rel_escape(s):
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
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('echo "' + _rel_escape(a) + '"\n')
    if b.startswith("\n"):
        # Quote-line syntax (' ...) outputs the entire line verbatim + trailing LF without quote escaping.
        parts.append("' " + D + "\n")
        b_rest = b[1:]
    else:
        parts.append('echo "' + D + '"\n')
        b_rest = b
    if b_rest:
        parts.append('echo "' + _rel_escape(b_rest) + '"\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def dyn(d, k="relation60005"):
    return _rel_escape(d)


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "relation60005": [
        "Relation",
        "Belle Nuit Relation relational algebra and notebook scripting (relation, insert, select, project, extend, order, print, set, while, function, echo) / C17 WASI",
    ]
}

wrap = {"relation60005": emit}

tests = [
    (
        'relation name age;\ninsert "Alice", 30;\ninsert "Bob", 22;\ninsert "Carol", 35;\n'
        "select age >= 30;\norder name asc;\nproject name, age;\nprint;\n",
        "name\tage\nAlice\t30\nCarol\t35\n",
    ),
    (
        "function factorial(n)\n  set res = 1\n  set k = 2\n  while k <= n\n"
        "    set res = res * k\n    set k = k + 1\n  end while\n  return res\nend function\n"
        "echo factorial(6)\n",
        "720",
    ),
    (
        "' Start\nrelation item qty;\ninsert \"A\", 4;\ninsert \"B\", 6;\n"
        "extend doubled qty * 2;\nproject sum(doubled);\nprint;\n",
        "Start\nsum(doubled)\n20\n",
    ),
]

bad = [
    "select x > 1;",
    "while 1 < 2\nset x = 1",
    "echo unknown_fn(1)",
]


def register(reg):
    reg("relation60005", "exp60005c", [], tests, "rosettacode.org/wiki/Category:Relation")
