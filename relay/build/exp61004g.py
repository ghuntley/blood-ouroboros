import json

D = "__INSERT_TABLE__"
KEY = "ipl61004"
NAME = "Imandra Protocol Language"
REF = "pldb.io/concepts/imandra.html"


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\": out.append("\\\\")
        elif ch == '"': out.append('\\"')
        elif ch == "\n": out.append("\\n")
        elif ch == "\r": out.append("\\r")
        elif ch == "\t": out.append("\\t")
        elif o < 32 or o >= 127: out.append(f"\\x{o:02x}")
        else: out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    return [s[i : i + size] for i in range(0, len(s), size)] if s else []


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = []
    for ch in _chunk(left):
        lines.append('emit "' + _esc_dq(ch) + '"')
    lines.append('emit "' + D + '"')
    for ch in _chunk(right):
        lines.append('emit "' + _esc_dq(ch) + '"')
    res = Source("\n".join(lines) + "\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@IPL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@IPL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "Stateful financial protocol DSL (alias, precision, message, extend, must be/when validation, state) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "alias Price : float\n"
        "precision (Price, 2)\n"
        "enum OrdType { Limit, Market, Stop }\n"
        'declare message NewOrderSingle "D" {\n'
        '  ClOrdID "11" : string\n'
        '  ClOrdID must not be "N/A"\n'
        '  OrdType "40" : OrdType\n'
        "  OrdType must be one of [Limit, Market, Stop]\n"
        '  Price "44" : ? Price\n'
        "}\n"
        "extend message NewOrderSingle {\n"
        '  Spread "10001" : ? float\n'
        "  when Spread is present {\n"
        "    Spread > 0.0\n"
        "    and Spread <= 1.0\n"
        "  }\n"
        "}\n"
        "state { open_orders : int = 0 }\n"
        'receive NewOrderSingle { ClOrdID = "ORD1", OrdType = Limit, Price = 12.346, Spread = 0.5 } {\n'
        "  open_orders = open_orders + 1\n"
        "  emit Price\n"
        '  emit ":"\n'
        "  emit open_orders\n"
        '  emit "\\n"\n'
        "}\n",
        "12.35:1\n",
    ),
    (
        'declare message Heartbeat "0" {\n'
        '  SeqNum "34" : int\n'
        "}\n"
        "state { last_seq : int = 10 }\n"
        "receive Heartbeat { SeqNum = 11 } {\n"
        "  last_seq = SeqNum\n"
        "}\n"
        "receive Heartbeat { SeqNum = 12 } {\n"
        "  last_seq = SeqNum\n"
        "}\n"
        "emit last_seq\n",
        "12",
    ),
    (
        "enum Side { Buy, Sell }\n"
        'declare message Cancel "F" {\n'
        '  Side "54" : Side\n'
        "}\n"
        "validate Cancel { Side = Buy }\n",
        "VALID:Cancel\n",
    ),
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
        'a"b\\c\nd\nZ',
    ),
]

bad = [
    'declare message M "D" { ClOrdID "11" : string ClOrdID must not be "N/A" }\nvalidate M { ClOrdID = "N/A" }\n',
    'declare message M "D" { Spread "1" : ? float when Spread is present { Spread > 0.0 } }\nvalidate M { Spread = 0.0 }\n',
    'declare message M "D" { Req "1" : int }\nvalidate M {}\n',
    "extend message Missing { x : int }\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004g.py", KEY], tests, REF)
