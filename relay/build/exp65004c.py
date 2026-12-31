import json

D = "__INSERT_TABLE__"
KEY = "dcl65004"
NAME = "DCL"
REF = "en.wikipedia.org/wiki/DIGITAL_Command_Language"


class Source(str):
    pass


def _dcl_expr(s):
    if not s:
        return '""'
    parts = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            cur.append('""')
        elif o < 0x20 or o >= 0x7F:
            if cur:
                parts.append('"' + "".join(cur) + '"')
                cur = []
            parts.append(f"F$CHAR({o})")
        else:
            cur.append(ch)
    if cur:
        parts.append('"' + "".join(cur) + '"')
    return " + ".join(parts)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        f"$ WRITE/STREAM SYS$OUTPUT {_dcl_expr(left)}\n"
        f'$ WRITE/STREAM SYS$OUTPUT "{D}"\n'
        f"$ WRITE/STREAM SYS$OUTPUT {_dcl_expr(right)}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@DCL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@DCL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "OpenVMS DIGITAL Command Language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "$ SUM = 0\n"
            "$ I = 1\n"
            "$ LOOP:\n"
            "$ IF I .GT. 5 THEN GOTO DONE\n"
            "$ SUM = SUM + I * I\n"
            "$ I = I + 1\n"
            "$ GOTO LOOP\n"
            "$ DONE:\n"
            '$ WRITE SYS$OUTPUT "sumsq=", SUM\n',
            "sumsq=55\n",
        ),
        (
            '$ TXT := "  openvms dcl  "\n'
            '$ CLEAN = F$EDIT(TXT, "TRIM,UPCASE")\n'
            "$ L = F$LENGTH(CLEAN)\n"
            "$ SUB = F$EXTRACT(8, 3, CLEAN)\n"
            '$ WRITE SYS$OUTPUT SUB, ":", F$STRING(L)\n',
            "DCL:11\n",
        ),
        (
            "$ X = 7\n"
            "$ IF X .GT. 3 .AND. X .LT. 10 THEN\n"
            "$   GOSUB SHOW\n"
            "$ ELSE\n"
            '$   WRITE SYS$OUTPUT "NO"\n'
            "$ ENDIF\n"
            "$ EXIT\n"
            "$ SHOW:\n"
            '$ WRITE SYS$OUTPUT "OK:", X\n'
            "$ RETURN\n",
            "OK:7\n",
        ),
    ]
}

bad = {
    KEY: [
        "$ BOGUS_CMD 123\n",
        "$ GOTO NO_SUCH_LABEL\n",
        "$ IF 1 .EQ. 1 THEN\n$ WRITE SYS$OUTPUT 1\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004c_dcl.js"], tests[KEY], REF)
