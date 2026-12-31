import json
import re

D = "__INSERT_TABLE__"
KEY = "detabx61004"
NAME = "DETAB-X"
REF = "pldb.io/concepts/detab-x.html"


class Source(str):
    pass


def _encode_actions(s):
    if not s:
        return []
    actions = []
    # Split into printable runs without "'" and single "'" / control chars
    parts = re.findall(r"[\x20-\x26\x28-\x7e]+|[^\x20-\x26\x28-\x7e]", s)
    # Group into reasonable action lines (max 20 items per DISPLAY line)
    items = []
    for p in parts:
        if 32 <= ord(p[0]) <= 126 and p[0] != "'":
            for i in range(0, len(p), 65536):
                items.append("'" + p[i : i + 65536] + "'")
        else:
            items.append(f"CHAR({ord(p)})")
    for i in range(0, len(items), 16):
        actions.append("DISPLAY " + ", ".join(items[i : i + 16]) + " | X")
    return actions


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = [
        "TABLE EMIT",
        "CONDITIONS",
        "1 = 1 | Y",
        "============",
        "ACTIONS",
    ]
    lines.extend(_encode_actions(left))
    lines.append(f"DISPLAY '{D}' | X")
    lines.extend(_encode_actions(right))
    lines.append("END TABLE")
    res = Source("\n".join(lines) + "\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@DETAB_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@DETAB_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "CODASYL/RAND limited-entry decision tables (Y/N/- conditions, X/- actions, COBOL verbs) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "DATA\n"
        "  01 QTY VALUE 12\n"
        "  01 VIP VALUE 1\n"
        "  01 DISC VALUE 0\n"
        "END DATA\n"
        "TABLE PRICING\n"
        "CONDITIONS\n"
        "QTY IS GREATER THAN 10 | Y | Y | N\n"
        "VIP = 1                | Y | N | -\n"
        "==================================\n"
        "ACTIONS\n"
        "MOVE 25 TO DISC        | X | - | -\n"
        "MOVE 10 TO DISC        | - | X | -\n"
        "MOVE 0 TO DISC         | - | - | X\n"
        "DISPLAY_LN DISC        | X | X | X\n"
        "END TABLE\n",
        "25\n",
    ),
    (
        "DATA\n"
        "  I = 1\n"
        "  SUM = 0\n"
        "END DATA\n"
        "TABLE ACCUM\n"
        "CONDITIONS\n"
        "I <= 5         | Y | N\n"
        "======================\n"
        "ACTIONS\n"
        "ADD I TO SUM   | X | -\n"
        "ADD 1 TO I     | X | -\n"
        "PERFORM ACCUM  | X | -\n"
        "DISPLAY SUM    | - | X\n"
        "END TABLE\n",
        "15",
    ),
    (
        "DATA\n"
        "  X = 9\n"
        "  Y = 4\n"
        "  Z = 0\n"
        "END DATA\n"
        "TABLE CALC\n"
        "CONDITIONS\n"
        "X < Y               | Y | -\n"
        "===========================\n"
        "ACTIONS\n"
        "MOVE 0 TO Z         | X | -\n"
        "COMPUTE Z = X * Y   | - | X\n"
        "SUBTRACT 6 FROM Z   | - | X\n"
        "DISPLAY 'Z=', Z     | X | X\n"
        "END TABLE\n",
        "Z=30",
    ),
    (
        emit("a'b*c|d\n__INSERT_TABLE__").replace(D, "Z"),
        "a'b*c|d\nZ",
    ),
]

bad = [
    "TABLE NOACT\nCONDITIONS\n1 = 1 | Y | N\n======\nACTIONS\nDISPLAY 'OK' | X | -\nEND TABLE\n",
    "TABLE BADCOL\nCONDITIONS\n1 = 1 | Y | N\n======\nACTIONS\nDISPLAY 'OK' | X\nEND TABLE\n",
    "TABLE DIV0\nCONDITIONS\n1 = 1 | Y\n======\nACTIONS\nCOMPUTE X = 1 / 0 | X\nEND TABLE\n",
    "TABLE UNCLOSED\nCONDITIONS\n1 = 1 | Y\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004b.py", KEY], tests, REF)
