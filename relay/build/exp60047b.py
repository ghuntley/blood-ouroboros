import json

D = "__INSERT_TABLE__"
KEY = "forth5160047"
NAME = "51forth"
REF = "pldb.io/concepts/51forth.html"


class Source(str):
    pass


def _forth_str(s):
    parts = s.split('"')
    out = []
    for i, p in enumerate(parts):
        if i > 0:
            out.append("34 EMIT ")
        if p:
            out.append(f'." {p}" ')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = _forth_str(left) + f'." {D}" ' + _forth_str(right)
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@FORTH51_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)}.split('\"').join('\" 34 EMIT .\" ');"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@FORTH51_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}.replace('\"', '\" 34 EMIT .\" ')\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "1989 Intel 8051 subroutine-threaded Forth with SFR/XDATA/bit words / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "UNKNOWNWORD",
    "DUP",
    "1 0 /",
    ": UNCLOSED 1 2 +",
    '." unterminated',
]
tests = [
    (
        ": FACT DUP 1 > IF DUP 1- RECURSE * ELSE DROP 1 THEN ;\n"
        "6 FACT .\n",
        "720 ",
    ),
    (
        ": INIT8051 $A5 P1 SFR! $94 SETB $94 BIT@ $1234 $0200 X! $0200 X@ ;\n"
        "INIT8051 HEX . . P1 SFR@ .\n",
        "1234 1 B5 ",
    ),
    (
        "VARIABLE SUM 0 SUM !\n"
        ": ACC 11 1 DO I SUM +! LOOP ;\n"
        'ACC ." sum=" SUM @ .\n',
        "sum=55 ",
    ),
]


def register(reg):
    reg(KEY, "exp60047b", [], tests, REF)
