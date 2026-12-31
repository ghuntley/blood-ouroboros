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
        "        DECLARE('OPTION', 'NO.STNO')\n"
        "        DECLARE('FORMAT', 'RAW', '(A)')\n"
        f'        RAW = "{_esc(a)}{D}{_esc(b)}"\n'
        "END\n"
    )
    t.raw = raw
    t.k = "fasbol61021"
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


wrap = {"fasbol61021": emit}
labels = {
    "fasbol61021": [
        "FASBOL",
        "PDP-10 SNOBOL4 compiler with DECLARE directives, pattern matching and goto fields / CPython WASI",
    ]
}

tests = [
    (
        "        DECLARE('SNOBOL.MAIN', 'DEMO')\n"
        "        DECLARE('OPTION', 'NO.STNO')\n"
        "        S = 'alpha=12, beta=34'\n"
        "        ACC = ''\n"
        "LOOP    S SPAN('0123456789') . NUM = '#' :F(DONE1)\n"
        "        ACC = ACC '[' NUM ']'\n"
        "        :(LOOP)\n"
        "DONE1   OUTPUT = S ' -> ' ACC\n"
        "END\n",
        "alpha=#, beta=# -> [12][34]\n",
    ),
    (
        "        DEFINE('FACT(N)', 'FACT0') :(MAIN)\n"
        "FACT0   LE(N, 1) :F(FACT1)\n"
        "        FACT = 1 :(RETURN)\n"
        "FACT1   FACT = N * FACT(N - 1) :(RETURN)\n"
        "MAIN    OUTPUT = FACT(6)\n"
        "END\n",
        "720\n",
    ),
    (
        "        TEXT = 'key:value'\n"
        "        TEXT BREAK(':') . K ':' REM . V :F(FAIL)\n"
        "        OUTPUT = V '=' K\n"
        "        :(DONE)\n"
        "FAIL    OUTPUT = 'NO'\n"
        "DONE\n"
        "END\n",
        "value=key\n",
    ),
]

bad = [
    "        OUTPUT = 1\n        DECLARE('OPTION', 'NO.STNO')\nEND\n",
    "LBL     DECLARE('OPTION', 'NO.STNO')\nEND\n",
    "        OUTPUT = 1\n",
]


def register(reg):
    reg(
        "fasbol61021",
        "python",
        ["-B", "/tools/exp61021e.py", "fasbol61021"],
        tests,
        "www2.eecs.berkeley.edu/Pubs/TechRpts/1971/29297.html",
    )
