import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "powerhouse69000": [
        "PowerHouse",
        "Cognos PowerHouse 4GL: SCREEN, TEMPORARY/DEFINE, PROCEDURE INITIALIZE, LET/WHILE/IF, DISPLAY/INFO / Python WASI",
    ]
}


def _esc(s):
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'DISPLAY "{_esc(left)}{D}{_esc(right)}"\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="powerhouse69000"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"powerhouse69000": emit}

tests = [
    (
        "SCREEN TEST\nTEMPORARY T_TOTAL INTEGER*4 = 0\nTEMPORARY T_I INTEGER*4 = 1\nDEFINE D_LIMIT INTEGER*4 = 5\nPROCEDURE INITIALIZE\nBEGIN\n  WHILE T_I <= D_LIMIT\n  BEGIN\n    LET T_TOTAL = T_TOTAL + T_I * 2\n    LET T_I = T_I + 1\n  END\n  INFO T_TOTAL\nEND\nBUILD\n",
        "30\n",
    ),
    (
        'TEMPORARY T_MSG CHARACTER*20 = "powerhouse"\nIF SIZE(T_MSG) = 10 THEN DISPLAY UPSHIFT(T_MSG) ELSE DISPLAY "no"\n',
        "POWERHOUSE",
    ),
    (
        "TEMPORARY T_A INTEGER*4 = 6\nTEMPORARY T_B INTEGER*4 = 7\nDEFINE D_PROD INTEGER*4 = T_A * T_B\nDISPLAY D_PROD\n",
        "42",
    ),
]

bad = {
    "powerhouse69000": [
        "LET MISSING = 1\n",
        "DISPLAY UNKNOWN\n",
        "PROCEDURE INIT\nBEGIN\n  DISPLAY 1\n",
    ]
}


def register(reg):
    reg(
        "powerhouse69000",
        "python",
        ["-B", "/tools/exp69000c.py", "powerhouse69000"],
        tests,
        "pldb.io/concepts/powerhouse-programming-language.html",
    )
