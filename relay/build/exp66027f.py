import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _print_terms(s):
    terms = []
    buf = []
    for c in s:
        o = ord(c)
        if 32 <= o < 127 and c != '"':
            buf.append(c)
        else:
            if buf:
                terms.append('"' + "".join(buf) + '"')
                buf = []
            terms.append(f"CHR$({o})")
    if buf:
        terms.append('"' + "".join(buf) + '"')
    return terms


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    pa = _print_terms(a)
    pb = _print_terms(b)
    if pa and pa[-1].startswith('"') and pb and pb[0].startswith('"'):
        mid = pa[-1][:-1] + D + pb[0][1:]
        terms = pa[:-1] + [mid] + pb[1:]
    elif pa and pa[-1].startswith('"'):
        terms = pa[:-1] + [pa[-1][:-1] + D + '"'] + pb
    elif pb and pb[0].startswith('"'):
        terms = pa + ['"' + D + pb[0][1:]] + pb[1:]
    else:
        terms = pa + [f'"{D}"'] + pb
    expr = ";".join(terms) if terms else f'"{D}"'
    t = Source(f"1000 GOSUB 100:PRINT {expr};:GOSUB 950\n")
    t.raw = raw
    t.k = "basicode66027"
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


wrap = {"basicode66027": emit}
labels = {
    "basicode66027": [
        "BASICODE",
        "Portable broadcast BASIC standard (lines 1000..29999, GOSUB 100..950) / Python",
    ]
}

tests = [
    (
        "1000 GOSUB 100\n"
        "1010 LET S=0\n"
        "1020 FOR I=1 TO 6\n"
        "1030 LET S=S+I\n"
        "1040 NEXT I\n"
        "1050 PRINT S;\n"
        "1060 GOSUB 950\n",
        "21",
    ),
    (
        "1000 GOSUB 100\n"
        '1010 SR$="Hello BASICODE"\n'
        "1020 GOSUB 280\n"
        '1030 PRINT LEFT$(SR$,5);":";LEN(SR$);\n'
        "1040 GOSUB 950\n",
        "hello:14",
    ),
    (
        "1000 GOSUB 100\n"
        "1010 HO=10:VE=5:GOSUB 110\n"
        "1020 DIM A(3)\n"
        "1030 A(1)=12:A(2)=30\n"
        "1040 PRINT A(1)+A(2);\n"
        "1050 GOSUB 950\n",
        "42",
    ),
]

bad = [
    '500 PRINT "bad line number"',
    '1010 PRINT "missing entry 1000"',
    "1000 GOSUB 777",
]


def register(reg):
    reg(
        "basicode66027",
        "python",
        ["-B", "/tools/exp66027f.py", "basicode66027"],
        tests,
        "pldb.io/concepts/basicode.html",
    )
