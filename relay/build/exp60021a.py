import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f'FORMAT 1 ({len(left)}H{left},A,{len(right)}H{right})\nWRITE 1 "{D}"\nSTOP\n')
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
    "omnitab60021": [
        "OMNITAB",
        "NBS worksheet columns, arithmetic, statistics and Fortran FORMAT / CPython WASI",
    ]
}

wrap = {"omnitab60021": emit}

tests = [
    (
        "SET 1, 2, 3 INTO COLUMN 1\n"
        "ADD COLUMN 1 AND 10.0 INTO COLUMN 2\n"
        "MULTIPLY COLUMN 2 BY 2.0 INTO COLUMN 3\n"
        "PRINT COLUMN 3\n"
        "STOP\n",
        "22\n24\n26\n",
    ),
    (
        "GENERATE 1.0 1.0 4.0 INTO COLUMN 1\n"
        "SUM COLUMN 1 INTO COLUMN 2\n"
        "STATISTICS COLUMN 1\n"
        "PRINT COLUMN 2\n"
        "STOP\n",
        "N=4 MEAN=2.5 MIN=1 MAX=4\n10\n",
    ),
    (
        "SET 6 7 INTO COLUMN 1\n"
        "SET 7 6 INTO COLUMN 2\n"
        "MULTIPLY COLUMN 1 AND COLUMN 2 INTO COLUMN 3\n"
        "PRINT COLUMNS 1, 3\n"
        "STOP\n",
        "6 42\n7 42\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "omnitab60021": [
        "SET 1, 2 INTO COLUMN 1\nDIVIDE COLUMN 1 BY 0.0 INTO COLUMN 2\nSTOP\n",
        "SET 1 INTO COLUMN 1\nPRINT COLUMN 1\n",
        "BOGUS COMMAND\nSTOP\n",
    ]
}

ref = "www.govinfo.gov/content/pkg/GOVPUB-C13-daaa8e8e414a51b481ac1395f0f356d5/pdf/GOVPUB-C13-daaa8e8e414a51b481ac1395f0f356d5.pdf"


def register(reg):
    reg("omnitab60021", "python", ["-B", "/tools/exp60021a.py", "omnitab60021"], tests, ref)
