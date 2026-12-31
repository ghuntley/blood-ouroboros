import json

D = "__INSERT_TABLE__"
KEY = "ella61004"
NAME = "ELLA 2000"
REF = "en.wikipedia.org/wiki/ELLA_(programming_language)"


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
    parts = ["FN EMIT = () -> INT:\nBEGIN\n"]
    for ch in _chunk(left):
        parts.append('  PRINT("' + _esc_dq(ch) + '").\n')
    parts.append('  PRINT("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('  PRINT("' + _esc_dq(ch) + '").\n')
    parts.append("  OUTPUT 0\nEND.\nEVAL EMIT().\n")
    res = Source("".join(parts))
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@ELLA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@ELLA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "RSRE functional hardware description language (MAC/FN higher-order blocks, TYPE, ZIP, TRANSPOSE, IF..FI) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "FN MULT = (INT: a, b) -> INT: a * b.\n"
        "FN PLUS = (INT: a, b) -> INT: a + b.\n"
        "MAC MATRIX_MULT {FN mul = INT, FN add = INT} = ([2][2]INT: m1, [2][2]INT: m2) -> [2][2]INT:\n"
        "BEGIN\n"
        "  LET t2 = TRANSPOSE(m2).\n"
        "  OUTPUT [INT i = 1..2][INT j = 1..2] INNER_PRODUCT{mul, add}(ZIP(m1[i], t2[j]))\n"
        "END.\n"
        "EVAL MATRIX_MULT{MULT, PLUS}([[1, 2], [3, 4]], [[5, 6], [7, 8]]).\n",
        "[[19, 22], [43, 50]]",
    ),
    (
        "FN FACT = (INT: n) -> INT:\n"
        "  IF n <= 1 THEN 1 ELSE n * FACT(n - 1) FI.\n"
        "EVAL FACT(6).\n",
        "720",
    ),
    (
        "TYPE elem = NEW elt/(1..20).\n"
        "FN SQUARES = () -> [5]INT:\n"
        "BEGIN\n"
        "  LET sq = [INT i = 1..5] (i * i).\n"
        "  OUTPUT sq[2..4]\n"
        "END.\n"
        "EVAL SQUARES().\n",
        "[4, 9, 16]",
    ),
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
        'a"b\\c\nd\nZ',
    ),
]

bad = [
    "FN BAD = (INT: x) -> INT: IF x = 0 THEN 1 ELSE 2.\nEVAL BAD(0).\n",
    "EVAL MISSING_FN(1).\n",
    "EVAL ZIP([1, 2], [1, 2, 3]).\n",
    "EVAL 10 / 0.\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004c.py", KEY], tests, REF)
