import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "DBD NAME=WRAPDB\n"
        "SEGM NAME=CHUNK,PARENT=0\n"
        'ISRT CHUNK (KEY="T", DATA="' + D + '")\n'
        'GU CHUNK(KEY = "T")\n'
        f"WRITE {_q(left)}, IO_AREA.DATA, {_q(right)}\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "dl161030": [
        "DL/1",
        "IBM IMS Data Language/I hierarchical segments, SSAs (GU/GN/GNP/ISRT/REPL/DLET) and IO_AREA / CPython WASI",
    ]
}

wrap = {"dl161030": emit}

tests = [
    (
        "DBD NAME=CUSTDB\n"
        "SEGM NAME=CUST,PARENT=0\n"
        "SEGM NAME=ORDER,PARENT=CUST\n"
        "ISRT CUST (CKEY=10, CNAME=\"ADA\")\n"
        "ISRT CUST(CKEY = 10) ORDER (OKEY=101, ITEM=\"TAPE\")\n"
        "ISRT CUST(CKEY = 10) ORDER (OKEY=102, ITEM=\"DISK\")\n"
        "GU CUST(CKEY = 10)\n"
        "GNP ORDER\n"
        "WHILE STATUS = \"  \" DO\n"
        "  WRITE IO_AREA.ITEM, \";\"\n"
        "  GNP ORDER\n"
        "END\n",
        "TAPE;DISK;",
    ),
    (
        "DBD NAME=EMPDB\n"
        "SEGM NAME=DEPT,PARENT=0\n"
        "SEGM NAME=EMP,PARENT=DEPT\n"
        "ISRT DEPT (DNO=1, DNAME=\"ENG\")\n"
        "ISRT DEPT(DNO = 1) EMP (ENO=42, ENAME=\"GRACE\")\n"
        "GU DEPT*D(DNO = 1) EMP(ENO = 42)\n"
        "WRITE IO_AREA.DNAME, \":\", IO_AREA.ENAME\n",
        "ENG:GRACE",
    ),
    (
        "DBD NAME=INVDB\n"
        "SEGM NAME=ITEM,PARENT=0\n"
        "ISRT ITEM (ID=1, QTY=5)\n"
        "GU ITEM(ID = 1)\n"
        "REPL (QTY=42)\n"
        "GU ITEM(ID = 99)\n"
        "IF STATUS = \"GE\" THEN\n"
        "  GU ITEM(ID = 1)\n"
        "  WRITE IO_AREA.QTY\n"
        "END\n",
        "42",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "dl161030": [
        "DBD NAME=BAD\nSEGM NAME=ROOT,PARENT=0\nISRT MISSING (A=1)\n",
        "DBD NAME=BAD\nREPL (A=1)\n",
        "WRITE \"unclosed\n",
    ]
}

ref = "en.wikipedia.org/wiki/DL/I"


def register(reg):
    reg("dl161030", "python", ["-B", "/tools/exp61030e.py", "dl161030"], tests, ref)
