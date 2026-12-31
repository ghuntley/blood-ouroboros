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
    t = Source(f'SELECT "{_esc(a)}{D}{_esc(b)}" INTO raw;\n')
    t.raw = raw
    t.k = "webql63018"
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


wrap = {"webql63018": emit}
labels = {
    "webql63018": [
        "webql",
        "QL2 WebQL document extraction with TAG/PATTERN/WHERE/INTO CSV/TSV / CPython WASI",
    ]
}

tests = [
    (
        'DOCUMENT catalog = "<ul><item sku=\\"A1\\" price=\\"15\\">Drill</item><item sku=\\"B2\\" price=\\"5\\">Bit</item><item sku=\\"C3\\" price=\\"25\\">Saw</item></ul>";\n'
        "SELECT @sku, text, @price FROM catalog TAG \"item\" WHERE @price >= 10 INTO csv;\n",
        "A1,Drill,15\nC3,Saw,25\n",
    ),
    (
        'DOCUMENT log = "id=10 status=OK; id=20 status=ERR; id=30 status=OK;";\n'
        "SELECT id, status FROM log PATTERN \"id=(?P<id>\\\\d+) status=(?P<status>[A-Z]+)\" WHERE status = \"OK\" INTO tsv;\n",
        "10\tOK\n30\tOK\n",
    ),
    (
        "SELECT \"sum=\", 6 * 7 INTO raw;\n",
        "sum=42",
    ),
]

bad = [
    "SELECT x FROM missing_doc;",
    "DOCUMENT d = \"<a>1</a>\";\nSELECT nonexistent FROM d TAG \"a\";",
    "SELECT \"unclosed;",
]


def register(reg):
    reg(
        "webql63018",
        "python",
        ["-B", "/tools/exp63018e.py", "webql63018"],
        tests,
        "pldb.io/concepts/webql.html",
    )
