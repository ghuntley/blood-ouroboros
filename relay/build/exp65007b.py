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
    t = Source(f'RETURN "{_esc(a)}{D}{_esc(b)}";\n')
    t.raw = raw
    t.k = "cypher65007"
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


wrap = {"cypher65007": emit}
labels = {
    "cypher65007": [
        "Cypher Query Language",
        "Property graph CREATE/MATCH/WHERE/WITH/UNWIND/ORDER BY/RETURN queries / CPython WASI",
    ]
}

tests = [
    (
        "CREATE (a:Person {name: \"Ada\", age: 36})-[:KNOWS {since: 1842}]->(b:Person {name: \"Charles\", age: 50}),\n"
        "       (b)-[:KNOWS {since: 1840}]->(c:Person {name: \"Mary\", age: 60})\n"
        "MATCH (x:Person)-[:KNOWS]->(y:Person)-[:KNOWS]->(z:Person)\n"
        "WHERE x.name = \"Ada\"\n"
        "RETURN x.name, y.name, z.name;\n",
        "Ada|Charles|Mary\n",
    ),
    (
        "CREATE (:Item {k: \"A\", v: 10}), (:Item {k: \"B\", v: 25}), (:Item {k: \"C\", v: 15})\n"
        "MATCH (i:Item)\n"
        "WHERE i.v >= 15\n"
        "RETURN COUNT(*), SUM(i.v);\n",
        "2|40\n",
    ),
    (
        "UNWIND [3, 1, 2] AS n\n"
        "WITH n, n * n AS sq\n"
        "WHERE sq > 1\n"
        "RETURN n, sq ORDER BY n ASC;\n",
        "2|4\n3|9\n",
    ),
]

bad = [
    "MATCH (a) RETURN b.name;",
    "CREATE (a)-[]->(b) RETURN a;",
    "MATCH (a)",
]


def register(reg):
    reg(
        "cypher65007",
        "python",
        ["-B", "/tools/exp65007b.py", "cypher65007"],
        tests,
        "en.wikipedia.org/wiki/Cypher_Query_Language",
    )
