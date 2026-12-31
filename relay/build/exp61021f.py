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
    t = Source(f'PROCEDURE\n  DISPLAY "{_esc(a)}{D}{_esc(b)}".\n  STOP RUN.\n')
    t.raw = raw
    t.k = "idsi61021"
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


wrap = {"idsi61021": emit}
labels = {
    "idsi61021": [
        "IDS/I",
        "Bachman Integrated Data Store navigational SCHEMA, RECORD/SET, STORE/RETRIEVE DML / QuickJS",
    ]
}

tests = [
    (
        "SCHEMA ORDERS.\n"
        "  RECORD CUSTOMER FIELDS CUST-ID, CUST-NAME.\n"
        "  RECORD ORDER-REC FIELDS ORD-NO, AMT.\n"
        "  SET CUST-ORDERS OWNER CUSTOMER MEMBER ORDER-REC.\n"
        "PROCEDURE\n"
        "  MOVE 1 TO CUST-ID IN CUSTOMER.\n"
        "  MOVE \"ACME\" TO CUST-NAME IN CUSTOMER.\n"
        "  STORE CUSTOMER.\n"
        "  MOVE 101 TO ORD-NO IN ORDER-REC.\n"
        "  MOVE 25 TO AMT IN ORDER-REC.\n"
        "  STORE ORDER-REC.\n"
        "  MOVE 102 TO ORD-NO IN ORDER-REC.\n"
        "  MOVE 17 TO AMT IN ORDER-REC.\n"
        "  STORE ORDER-REC.\n"
        "  MOVE 0 TO TOTAL.\n"
        "  RETRIEVE FIRST ORDER-REC IN CUST-ORDERS.\n"
        "  WHILE NOT AT END DO\n"
        "    MOVE TOTAL + AMT IN ORDER-REC TO TOTAL.\n"
        "    RETRIEVE NEXT ORDER-REC IN CUST-ORDERS.\n"
        "  END-WHILE.\n"
        "  RETRIEVE OWNER CUSTOMER IN CUST-ORDERS.\n"
        "  DISPLAY CUST-NAME IN CUSTOMER, \"=\", TOTAL.\n"
        "  STOP RUN.\n",
        "ACME=42",
    ),
    (
        "SCHEMA INV.\n"
        "  RECORD ITEM FIELDS CODE, QTY.\n"
        "PROCEDURE\n"
        "  MOVE \"A1\" TO CODE IN ITEM.\n"
        "  MOVE 5 TO QTY IN ITEM.\n"
        "  STORE ITEM.\n"
        "  RETRIEVE FIRST ITEM.\n"
        "  MOVE QTY IN ITEM + 10 TO QTY IN ITEM.\n"
        "  MODIFY ITEM.\n"
        "  RETRIEVE FIRST ITEM.\n"
        "  DISPLAY CODE IN ITEM, \":\", QTY IN ITEM.\n"
        "  STOP RUN.\n",
        "A1:15",
    ),
    (
        "SCHEMA EMPTY.\n"
        "  RECORD NODE FIELDS VAL.\n"
        "PROCEDURE\n"
        "  RETRIEVE FIRST NODE.\n"
        "  IF AT END THEN\n"
        "    DISPLAY \"EMPTY\".\n"
        "  ELSE\n"
        "    DISPLAY \"FOUND\".\n"
        "  END-IF.\n"
        "  STOP RUN.\n",
        "EMPTY",
    ),
]

bad = [
    "SCHEMA S. RECORD A FIELDS X. PROCEDURE MOVE 1 TO Y IN A. STOP RUN.",
    "SCHEMA S. RECORD A FIELDS X. RECORD B FIELDS Y. SET AB OWNER A MEMBER B. PROCEDURE MOVE 1 TO Y IN B. STORE B. STOP RUN.",
    "PROCEDURE DISPLAY \"missing dot\"",
]


def register(reg):
    reg(
        "idsi61021",
        "qjs",
        ["--std", "--script", "/tools/exp61021f_idsi61021.js"],
        tests,
        "en.wikipedia.org/wiki/Integrated_Data_Store",
    )
