import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        f"VECTOR VALUES F = ${len(left)}H{left},S,{len(right)}H{right}*$\n"
        f"PRINT FORMAT F, ${D}$\n"
        f"END OF PROGRAM\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP600_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "gom60021": [
        "GOM",
        "Good Old MAD (Michigan Algorithm Decoder) formats, THROUGH loops and WHENEVER / CPython WASI",
    ]
}

wrap = {"gom60021": emit}

tests = [
    (
        "NORMAL MODE IS INTEGER\n"
        "INTEGER S, I\n"
        "S = 0\n"
        "THROUGH LOOP, FOR I = 1, 1, I.G.6\n"
        "LOOP S = S + I\n"
        "VECTOR VALUES FMT = $I2*$\n"
        "PRINT FORMAT FMT, S\n"
        "END OF PROGRAM\n",
        "21",
    ),
    (
        "NORMAL MODE IS INTEGER\n"
        "INTERNAL FUNCTION F.(X) = X * X + 6\n"
        "INTEGER Y\n"
        "Y = F.(6)\n"
        "WHENEVER Y.E.42\n"
        "PRINT COMMENT $OK$\n"
        "OTHERWISE\n"
        "PRINT COMMENT $NO$\n"
        "END OF CONDITIONAL\n"
        "END OF PROGRAM\n",
        "OK\n",
    ),
    (
        "NORMAL MODE IS INTEGER\n"
        "DIMENSION A(3)\n"
        "A(1) = 7\n"
        "A(2) = A(1) * 6\n"
        "VECTOR VALUES FMT = $I2,1H ,I2*$\n"
        "PRINT FORMAT FMT, A(1), A(2)\n"
        "END OF PROGRAM\n",
        " 7 42",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "gom60021": [
        "INTEGER X\nX = 1 / 0\nEND OF PROGRAM\n",
        "PRINT COMMENT $NO END$\n",
        "WHENEVER 1.E.1\nPRINT COMMENT $X$\nEND OF PROGRAM\n",
    ]
}

ref = "en.wikipedia.org/wiki/MAD_(programming_language)"


def register(reg):
    reg("gom60021", "python", ["-B", "/tools/exp60021b.py", "gom60021"], tests, ref)
