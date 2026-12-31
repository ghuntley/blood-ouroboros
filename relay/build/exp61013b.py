import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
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
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def emit_foundry(raw):
    a, b = _check_raw(raw)
    lines = []
    if a:
        lines.append(f'print("{_esc_cstr(a)}")')
    lines.append(f"print('{D}')")
    if b:
        lines.append(f'print("{_esc_cstr(b)}")')
    t = Source("\n".join(lines) + "\n")
    t.raw = raw
    return t


def _holon_chunks(s):
    parts = []
    cur = []
    for c in s:
        o = ord(c)
        if c == '"' or o < 32 or o >= 127:
            if cur:
                parts.append('." ' + "".join(cur) + '"')
                cur = []
            parts.append(f"{o} emit")
        else:
            cur.append(c)
    if cur:
        parts.append('." ' + "".join(cur) + '"')
    return parts


def emit_holonforth(raw):
    a, b = _check_raw(raw)
    parts = _holon_chunks(a) + [f'." {D}"'] + _holon_chunks(b)
    t = Source(" ".join(parts) + "\n")
    t.raw = raw
    return t


def emit_ices(raw):
    a, b = _check_raw(raw)
    body = a.replace("'", "''") + D + b.replace("'", "''")
    t = Source(f'PROBLEM "P"\nPRINT \'{body}\'\nFINISH\n')
    t.raw = raw
    return t


def emit_kevo(raw):
    a, b = _check_raw(raw)
    parts = []
    if a:
        parts.append(f'"{_esc_cstr(a)}" print')
    parts.append(f"'{D}' print")
    if b:
        parts.append(f'"{_esc_cstr(b)}" print')
    t = Source(" ".join(parts) + "\n")
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP610_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "foundry61013": emit_foundry,
    "holonforth61013": emit_holonforth,
    "ices61013": emit_ices,
    "kevo61013": emit_kevo,
}

labels = {
    "foundry61013": [
        "foundry",
        "2013 statically-typed Ruby-syntax language targeting native code / QuickJS",
    ],
    "holonforth61013": [
        "holonforth",
        "Wolf Wejgaard Holonforth with typed local stack signatures / QuickJS",
    ],
    "ices61013": [
        "ICES",
        "MIT Integrated Civil Engineering System COGO geometry language / QuickJS",
    ],
    "kevo61013": [
        "Kevo",
        "Taivalsaari concatenation-based prototype OO Forth-syntax language / QuickJS",
    ],
}

tests = {
    "foundry61013": [
        (
            "def add(a: Int, b: Int) -> Int\n  return a + b\nend\nprint(add(19, 23))\n",
            "42",
        ),
        (
            "class Counter\n  def initialize(start: Int)\n    @n = start\n  end\n"
            "  def inc(step: Int) -> Int\n    @n = @n + step\n    return @n\n  end\nend\n"
            "c = Counter.new(10)\nprint(c.inc(5))\n",
            "15",
        ),
        (
            "i = 1\ns = 0\nwhile i <= 4 do\n  s = s + i\n  i = i + 1\nend\nputs(s)\n",
            "10\n",
        ),
    ],
    "holonforth61013": [
        (
            ": calc-sum ( in1 in2 | loc-sum -- out )\n"
            "  in1 in2 + to loc-sum\n  loc-sum\n;\n"
            "19 23 calc-sum .\n",
            "42",
        ),
        (
            ": sum-loop ( n | acc -- out )\n"
            "  0 to acc\n  n 1 + 1 do acc i + to acc loop\n  acc\n;\n"
            "5 sum-loop .\n",
            "15",
        ),
        (
            ': greet ( x -- ) x 0 > if ." POS" else ." NEG" then ;\n'
            '3 greet ." !" cr\n',
            "POS!\n",
        ),
    ],
    "ices61013": [
        (
            'PROBLEM "SURVEY"\nDIMENSION METERS\n'
            "STORE POINT 1 0, 0\n"
            "LOCATE POINT 2 FROM 1, DISTANCE 5, BEARING N 90-00-00 E\n"
            "LOCATE POINT 3 FROM 2, DISTANCE 12, BEARING N 0-00-00 E\n"
            "DISTANCE 1 TO 3\nPRINT POINT 3\nFINISH\n",
            "DISTANCE=13\nPOINT 3 N=12 E=5\n",
        ),
        (
            "STORE POINT 1 100, 200\nSTORE POINT 2 103, 204\nDISTANCE 1 TO 2\nFINISH\n",
            "DISTANCE=5\n",
        ),
        (
            "PRINT 'ICES COGO OK\n'\nFINISH\n",
            "ICES COGO OK\n",
        ),
    ],
    "kevo61013": [
        (
            "object {\n  0 x !\n  : move 10 x @ + x ! ;\n} p1\n"
            "p1 clone p2\n"
            "p2.move\n"
            "p1.x @ . \",\" print p2.x @ .\n",
            "0,10",
        ),
        (
            "object {\n  6 val !\n  : mul7 val @ 7 * ;\n} box\n"
            "box.mul7 .\n",
            "42",
        ),
        (
            "\"Kevo\" print 33 emit cr\n",
            "Kevo!\n",
        ),
    ],
}

bad = {
    "foundry61013": [
        'def f(x: Int) -> Int\n  return x\nend\nprint(f("oops"))\n',
        "if true\n  print(1)\n",
        "print(1 / 0)\n",
    ],
    "holonforth61013": [
        ": broken 1 2 +\n",
        "1 0 /\n",
        "unknown_word\n",
    ],
    "ices61013": [
        "STORE POINT 1 0, 0\nPRINT POINT 1\n",
        "DISTANCE 1 TO 99\nFINISH\n",
        "BOGUS CARD\nFINISH\n",
    ],
    "kevo61013": [
        "missing clone p2\n",
        "object { 0 x ! \n",
        "1 0 /\n",
    ],
}

refs = {
    "foundry61013": "pldb.io/concepts/foundry.html",
    "holonforth61013": "pldb.io/concepts/holonforth.html",
    "ices61013": "en.wikipedia.org/wiki/ICES_(programming_language)",
    "kevo61013": "en.wikipedia.org/wiki/Kevo_(programming_language)",
}


def register(reg):
    for k in ("foundry61013", "holonforth61013", "ices61013", "kevo61013"):
        reg(k, "qjs", ["--std", "--script", f"/tools/exp61013b_{k}.js"], tests[k], refs[k])
