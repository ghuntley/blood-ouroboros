import json

D = "__INSERT_TABLE__"
KEY = "ideal61018"
NAME = "IDEAL"
REF = "techdocs.broadcom.com/us/en/ca-mainframe-software/database-management/ca-ideal-for-ca-datacom/15-1/programming/procedure-definition-language-pdl-language-elements.html"


class Source(str):
    pass


def _ideal_str(s):
    return "'" + s.replace("'", "''") + "'"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "<<RELAY>> PROCEDURE\n"
        f"  LIST {_ideal_str(left)}\n"
        f"  LIST '{D}'\n"
        f"  LIST {_ideal_str(right)}\n"
        "ENDPROC\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@IDEAL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@IDEAL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "CA-IDEAL mainframe 4GL Procedure Definition Language (PDL) / QuickJS"]
}
wrap = {KEY: emit}
bad = [
    "<<MAIN>> PROCEDURE\n  LIST MISSING_VAR\nENDPROC\n",
    "<<MAIN>> PROCEDURE\n  SET X = 1 / 0\nENDPROC\n",
    "<<UNCLOSED>> PROCEDURE\n  LIST 'hi'\n",
]
tests = [
    (
        "<<MAIN-LOGIC>> PROCEDURE\n"
        "  SET ACC = 0\n"
        "  FOR I = 1 TO 5\n"
        "    SET ACC = ACC + I * I\n"
        "  ENDFOR\n"
        "  IF ACC GT 50\n"
        "    LIST 'sum=' & $STRING(ACC) SKIP\n"
        "  ELSE\n"
        "    LIST 'low' SKIP\n"
        "  ENDIF\n"
        "ENDPROC\n",
        "sum=55\n",
    ),
    (
        "<<STR-PROC>> PROCEDURE\n"
        "  SET W = $TRIM('  CA-IDEAL  ')\n"
        "  LIST $SUBSTR(W, 4, 5), $LENGTH(W)\n"
        "ENDPROC\n",
        "IDEAL8",
    ),
    (
        "<<LOOP-SEL>> PROCEDURE\n"
        "  SET I = 1\n"
        "  LOOP\n"
        "    QUIT WHEN I GT 3\n"
        "    SELECT I\n"
        "      WHEN 2\n"
        "        LIST 'B'\n"
        "      WHEN OTHER\n"
        "        LIST 'A'\n"
        "    ENDSEL\n"
        "    SET I = I + 1\n"
        "  ENDLOOP\n"
        "ENDPROC\n",
        "ABA",
    ),
]


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp61018d_ideal.js"], tests, REF)
