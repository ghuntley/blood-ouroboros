import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _emit_stmts(s):
    stmts = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c != '"':
            buf.append(c)
        else:
            if buf:
                stmts.append('  Out.String("' + "".join(buf) + '");')
                buf = []
            stmts.append(f"  Out.Char(CHR({o}));")
    if buf:
        stmts.append('  Out.String("' + "".join(buf) + '");')
    return stmts


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    sa = _emit_stmts(a)
    sb = _emit_stmts(b)
    if sa and sa[-1].startswith('  Out.String("') and sb and sb[0].startswith('  Out.String("'):
        mid = sa[-1][:-3] + D + sb[0][14:]
        lines = sa[:-1] + [mid] + sb[1:]
    elif sa and sa[-1].startswith('  Out.String("'):
        lines = sa[:-1] + [sa[-1][:-3] + D + '");'] + sb
    elif sb and sb[0].startswith('  Out.String("'):
        lines = sa + ['  Out.String("' + D + sb[0][14:]] + sb[1:]
    else:
        lines = sa + [f'  Out.String("{D}");'] + sb
    body = "\n".join(lines) if lines else f'  Out.String("{D}");'
    t = Source(
        "MODULE Quine;\n"
        "IMPORT Out;\n"
        "BEGIN\n"
        f"{body}\n"
        "END Quine.\n"
    )
    t.raw = raw
    t.k = "modulap65007"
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


wrap = {"modulap65007": emit}
labels = {
    "modulap65007": [
        "Modula-P",
        "Parallel Modula with CSP PAR/CHANNEL/SEND/RECV/ALT semantics / Python",
    ]
}

tests = [
    (
        "MODULE SumPar;\n"
        "IMPORT Out;\n"
        "CHANNEL c : INTEGER;\n"
        "VAR res : INTEGER;\n"
        "PROCESS Producer(ch : CHANNEL OF INTEGER; n : INTEGER);\n"
        "VAR i, s : INTEGER;\n"
        "BEGIN\n"
        "  s := 0;\n"
        "  FOR i := 1 TO n DO\n"
        "    s := s + i;\n"
        "  END;\n"
        "  SEND(ch, s);\n"
        "END Producer;\n"
        "BEGIN\n"
        "  PAR\n"
        "    Producer(c, 9)\n"
        "  |\n"
        "    RECV(c, res);\n"
        "    Out.Int(res, 0)\n"
        "  END;\n"
        "END SumPar.\n",
        "45",
    ),
    (
        "MODULE AltTest;\n"
        "IMPORT Out;\n"
        "CHANNEL a, b : INTEGER;\n"
        "VAR v : INTEGER;\n"
        "BEGIN\n"
        "  PAR\n"
        "    SEND(b, 77)\n"
        "  |\n"
        "    ALT\n"
        "      RECV(a, v) => Out.Int(v + 1, 0)\n"
        "    |\n"
        "      RECV(b, v) => Out.Int(v + 2, 0)\n"
        "    END\n"
        "  END;\n"
        "END AltTest.\n",
        "79",
    ),
    (
        "MODULE Fib;\n"
        "IMPORT Out;\n"
        "VAR a, b, t, i : INTEGER;\n"
        "BEGIN\n"
        "  a := 0; b := 1;\n"
        "  FOR i := 1 TO 7 DO\n"
        "    t := a + b; a := b; b := t;\n"
        "  END;\n"
        "  Out.Int(a, 0);\n"
        "END Fib.\n",
        "13",
    ),
]

bad = [
    (
        "MODULE Deadlock;\n"
        "IMPORT Out;\n"
        "CHANNEL c : INTEGER;\n"
        "VAR x : INTEGER;\n"
        "BEGIN\n"
        "  RECV(c, x);\n"
        "END Deadlock.\n"
    ),
    (
        "MODULE Mismatch;\n"
        "IMPORT Out;\n"
        "BEGIN\n"
        "  Out.Int(1, 0);\n"
        "END WrongName.\n"
    ),
    "MODULE Broken; BEGIN Out.Int(1, 0) END Broken",
]


def register(reg):
    reg(
        "modulap65007",
        "python",
        ["-B", "/tools/exp65007g.py", "modulap65007"],
        tests,
        "pldb.io/concepts/modula-p.html",
    )
