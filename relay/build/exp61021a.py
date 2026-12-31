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
    t = Source(
        "ON boot(ev):\n"
        "  DO emit(ev.msg);\n"
        "EVENTS {\n"
        f'  boot(msg => "{_esc(a)}{D}{_esc(b)}");\n'
        "}\n"
    )
    t.raw = raw
    t.k = "flowlog61021"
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


wrap = {"flowlog61021": emit}
labels = {
    "flowlog61021": [
        "flowlog",
        "Tierless SDN TABLE, ON/DO/WHERE relational rules and EVENTS / QuickJS",
    ]
}

tests = [
    (
        "TABLE learned(sw, pt, mac);\n"
        "ON packet(p):\n"
        "  INSERT (p.sw, p.pt, p.src) INTO learned;\n"
        "  DO emit(outpt, \":\") WHERE learned(p.sw, outpt, p.dst);\n"
        "  DO emit(\"FLOOD;\") WHERE NOT learned(p.sw, ANY, p.dst);\n"
        "EVENTS {\n"
        '  packet(sw => 1, pt => 3, src => "AA", dst => "BB");\n'
        '  packet(sw => 1, pt => 4, src => "BB", dst => "AA");\n'
        "}\n",
        "FLOOD;3:",
    ),
    (
        "TABLE allow(user, role);\n"
        "ON grant(g):\n"
        "  INSERT (g.u, g.r) INTO allow;\n"
        "ON revoke(r):\n"
        "  DELETE (r.u, ANY) FROM allow;\n"
        "ON check(c):\n"
        "  DO emit(c.u, \"=\", role, \";\") WHERE allow(c.u, role);\n"
        "  DO emit(c.u, \"=NONE;\") WHERE NOT allow(c.u, ANY);\n"
        "EVENTS {\n"
        '  grant(u => "alice", r => "admin");\n'
        '  grant(u => "bob", r => "user");\n'
        '  revoke(u => "bob");\n'
        '  check(u => "alice");\n'
        '  check(u => "bob");\n'
        "}\n",
        "alice=admin;bob=NONE;",
    ),
    (
        "TABLE edge(src, dst);\n"
        "ON link(l):\n"
        "  INSERT (l.a, l.b) INTO edge;\n"
        "ON hop2(q):\n"
        "  DO emit(mid, \"->\", z, \"\\n\") WHERE edge(q.start, mid) AND edge(mid, z) AND z != q.start;\n"
        "EVENTS {\n"
        "  link(a => 1, b => 2);\n"
        "  link(a => 2, b => 3);\n"
        "  hop2(start => 1);\n"
        "}\n",
        "2->3\n",
    ),
]

bad = [
    "ON p(x):\n  DO emit(x.v) WHERE missing_tbl(1);\nEVENTS { p(v => 1); }\n",
    "TABLE t(a, b);\nON p(x):\n  INSERT (1) INTO t;\nEVENTS { p(v => 1); }\n",
    "TABLE t(a);\n",
]


def register(reg):
    reg(
        "flowlog61021",
        "qjs",
        ["--std", "--script", "/tools/exp61021a_flowlog61021.js"],
        tests,
        "cs.brown.edu/~sk/publications/papers/published/nfsk-flowlog-tierless/",
    )
