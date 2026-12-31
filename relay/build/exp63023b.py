import json

D = "__INSERT_TABLE__"
KEY = "yedalog63023"
NAME = "Yedalog"
REF = "pldb.io/concepts/yedalog.html"


class Source(str):
    pass


def _esc_dq(s):
    if "\\" not in s and '"' not in s and "\n" not in s and "\r" not in s and "\t" not in s:
        return s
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


def _chunk(s, size=65536):
    return [s[i : i + size] for i in range(0, len(s), size)] if s else []


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('? Emit("' + _esc_dq(ch) + '");\n')
    parts.append('? Emit("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('? Emit("' + _esc_dq(ch) + '");\n')
    res = Source("".join(parts))
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@YEDALOG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@YEDALOG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "Yedalog (Google Datalog with nested extensible records & aggregators)"]}
wrap = {KEY: emit}
bad = [
    "",
    "# comment only\n",
    "Fact(1);\n",
    "BadRule(x) :- ;\n",
    'Fact("unterminated);\n? Fact(x);\n',
    "module M { P(1);\n",
]

tests = [
    (
        '// Extensible nested records, shorthand {name}, and ..rest extraction\n'
        'Person{name: "Ada", dept: "eng", level: 5};\n'
        'Person{name: "Bob", dept: "ops", level: 3};\n'
        'Person{name: "Cy", dept: "eng", level: 4};\n'
        'EngMatch(name, rest.level) :- Person{name, dept: "eng", ..rest};\n'
        '? EngMatch(n, l), Emit(n + ":" + l + "\\n");\n',
        "Ada:5\nCy:4\n",
    ),
    (
        '# Aggregators (+=, Min=, Max=, Avg=)\n'
        'Sale("north", 10);\n'
        'Sale("north", 20);\n'
        'Sale("south", 15);\n'
        'Total(r) += v :- Sale(r, v);\n'
        'Low(r) Min= v :- Sale(r, v);\n'
        'High(r) Max= v :- Sale(r, v);\n'
        'Mean(r) Avg= v :- Sale(r, v);\n'
        '? Total("north", t), Low("north", lo), High("north", hi), Mean("north", m), '
        'Emit("sum=" + t + " min=" + lo + " max=" + hi + " avg=" + m + "\\n");\n',
        "sum=30 min=10 max=20 avg=15\n",
    ),
    (
        '/* Transitive closure + stratified negation + trailing query */\n'
        'Edge("a", "b");\n'
        'Edge("b", "c");\n'
        'Edge("a", "d");\n'
        'Blocked("d");\n'
        'Reach(x, y) :- Edge(x, y), !Blocked(y);\n'
        'Reach(x, z) :- Reach(x, y), Edge(y, z), !Blocked(z);\n'
        'Reach("a", dest) ?;\n',
        "b\nc\n",
    ),
    (
        '/* Module scoping + list indexing + Emit */\n'
        'module Math = {\n'
        '  Pair([10, 20, 30]);\n'
        '  Pick(v) :- Pair(xs), v = xs[1] + xs[2];\n'
        '};\n'
        '? Math.Pick(v), Emit("pick=" + v + "\\n");\n',
        "pick=50\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp63023b.py", KEY], tests, REF)
