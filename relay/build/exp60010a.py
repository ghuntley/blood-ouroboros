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
    t = Source(f'WRAP SYS-PROC $\n  WRITE ("{_esc(a)}{D}{_esc(b)}") $\nEND-SYS-PROC $\n')
    t.raw = raw
    t.k = "cms260010"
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


wrap = {"cms260010": emit}
labels = {
    "cms260010": [
        "CMS-2",
        "SYS-DD, SYS-PROC, VRBL, VARY, PROCEDURE and WRITE / QuickJS",
    ]
}

tests = [
    (
        "''Sum 1..5 using VARY''\n"
        "MAIN SYS-PROC $\n"
        "  VRBL I I 16 S $\n"
        "  VRBL TOT I 16 S $\n"
        "  SET TOT TO 0 $\n"
        "  VARY I FROM 1 THRU 5 DO\n"
        "  BEGIN\n"
        "    SET TOT TO TOT + I $\n"
        "  END $\n"
        "  WRITE (TOT) $\n"
        "END-SYS-PROC $\n",
        "15",
    ),
    (
        "DEMO SYS-DD $\n"
        "  VRBL X I 16 S $\n"
        "  VRBL OK B $\n"
        "END-SYS-DD $\n"
        "DEMO SYS-PROC $\n"
        "  SET X TO 12 $\n"
        "  IF X GTR 10 AND NOT FALSE THEN\n"
        "    SET OK TO TRUE $\n"
        "  ELSE\n"
        "    SET OK TO FALSE $\n"
        "  IFEND $\n"
        "  IF OK EQL TRUE THEN\n"
        "    WRITE (5HVALID) $\n"
        "  IFEND $\n"
        "END-SYS-PROC $\n",
        "VALID",
    ),
    (
        "PROC_DEMO SYS-PROC $\n"
        "  VRBL RES I 16 S $\n"
        "  PROCEDURE MULADD (A, B) OUTPUT (C) $\n"
        "    VRBL A I 16 S $\n"
        "    VRBL B I 16 S $\n"
        "    VRBL C I 16 S $\n"
        "  BEGIN\n"
        "    C = A * 6 + B $\n"
        "    RETURN $\n"
        "  END-PROCEDURE $\n"
        "  CALL MULADD (6, 6) OUTPUT (RES) $\n"
        "  WRITE (\"ANS=\", RES) $\n"
        "END-SYS-PROC $\n",
        "ANS=42",
    ),
]

bad = [
    "MAIN SYS-PROC $\n  WRITE (1)\nEND-SYS-PROC $\n",
    "MAIN SYS-PROC $\n  SET UNDECL TO 5 $\nEND-SYS-PROC $\n",
    "MAIN SYS-PROC $\n  WRITE (10 / 0) $\nEND-SYS-PROC $\n",
]


def register(reg):
    reg(
        "cms260010",
        "qjs",
        ["--std", "--script", "/tools/exp60010a_cms260010.js"],
        tests,
        "en.wikipedia.org/wiki/CMS-2_(programming_language)",
    )
