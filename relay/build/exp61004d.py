import json
import re

D = "__INSERT_TABLE__"
KEY = "eumel61004"
NAME = "EUMEL"
REF = "pldb.io/concepts/eumel.html"


class Source(str):
    pass


def _encode_puts(s):
    if not s:
        return []
    out = []
    for part in re.findall(r"[\x20-\x7e]+|[^\x20-\x7e]", s):
        if 32 <= ord(part[0]) <= 126:
            for i in range(0, len(part), 65536):
                chunk = part[i : i + 65536].replace('"', '""')
                out.append(f'put ("{chunk}")')
        else:
            out.append(f"put (code({ord(part)}))")
    return out


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    stmts.extend(_encode_puts(left))
    stmts.append(f'put ("{D}")')
    stmts.extend(_encode_puts(right))
    res = Source(";\n".join(stmts) + ".\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@EUMEL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@EUMEL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "Liedtke EUMEL/ELAN system (CONST/VAR, stepwise refinements, space-insensitive names, PROC/LEAVE, putline) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "initialize values;\n"
        "calculate result.\n"
        "initialize values:\n"
        "  INT CONST a :: 27;\n"
        "  INT CONST b :: 15.\n"
        "calculate result:\n"
        "  INT VAR the answer;\n"
        "  the answer := a + b;\n"
        "  putline (theanswer).\n",
        "42\n",
    ),
    (
        "INT PROC fact (INT CONST n):\n"
        "  IF n <= 1 THEN LEAVE 1\n"
        "  ELSE LEAVE n * fact (n - 1)\n"
        "  FI\n"
        "END PROC fact;\n"
        "putline (fact (5)).\n",
        "120\n",
    ),
    (
        "INT VAR k :: 1;\n"
        "TEXT VAR msg :: \"\";\n"
        "WHILE k <= 3 REPEAT\n"
        "  IF k = 1 THEN msg := msg + \"A\"\n"
        "  ELIF k = 2 THEN msg := msg + \"B\"\n"
        "  ELSE msg := msg + \"C\"\n"
        "  FI;\n"
        "  k := k + 1\n"
        "OD;\n"
        "putline (msg).\n",
        "ABC\n",
    ),
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
        'a"b\\c\nd\nZ',
    ),
]

bad = [
    "INT CONST c :: 5; c := 6.\n",
    "IF 1 = 1 THEN put (1).\n",
    "missing refinement.\n",
    "put (10 DIV 0).\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004d.py", KEY], tests, REF)
