import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _ti_str_expr(s):
    if not s:
        return '""'
    chunks = []
    cur = []
    for ch in s:
        o = ord(ch)
        if ch == '"':
            if cur:
                chunks.append('"' + "".join(cur) + '"')
                cur = []
            chunks.append("char(34)")
        elif o < 32 or o == 127:
            if cur:
                chunks.append('"' + "".join(cur) + '"')
                cur = []
            chunks.append("char(%d)" % o)
        else:
            cur.append(ch)
    if cur:
        chunks.append('"' + "".join(cur) + '"')
    return "+".join(chunks)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("TI Program Disp requires trailing LF")
    a, b = raw.split(D)
    a_lines = a.split("\n")
    a_prefix = a_lines[:-1]
    left_on_line = a_lines[-1]

    b_lines = b.split("\n")
    right_on_line = b_lines[0]
    b_suffix = b_lines[1:-1]  # drop final empty element after trailing LF

    out = []
    for ln in a_prefix:
        out.append(":Disp " + _ti_str_expr(ln) + "\n")
    mid_exprs = []
    if left_on_line:
        mid_exprs.append(_ti_str_expr(left_on_line))
    mid_exprs.append('"' + D + '"')
    if right_on_line:
        mid_exprs.append(_ti_str_expr(right_on_line))
    out.append(":Disp " + "+".join(mid_exprs) + "\n")
    for ln in b_suffix:
        out.append(":Disp " + _ti_str_expr(ln) + "\n")

    t = Source("".join(out))
    t.raw = raw
    return t


def dyn(d, k="tiprog60005"):
    return d


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "tiprog60005": [
        "TI Program",
        "TI-83/84 TI-BASIC (Disp, Output, ->, A-Z, Str0-Str9, If/Then/Else/End, For, While, Repeat, Lbl/Goto, sub, length, inString) / C17 WASI",
    ]
}

wrap = {"tiprog60005": emit}

tests = [
    (
        ":0->S\n:For(I,1,5)\n:S+I*I->S\n:End\n:Disp S\n",
        "55\n",
    ),
    (
        ':"TI-BASIC"->Str0\n:Disp sub(Str0,4,5),length(Str0),inString(Str0,"BAS")\n',
        "BASIC\n8\n4\n",
    ),
    (
        ':1->N\n:0->A\n:Repeat N>4\n:If N!=2\n:A+N->A\n:N+1->N\n:End\n:Disp A\n',
        "8\n",
    ),
]

bad = [
    ":For(I,1,3)\n:Disp I",
    ':5->Str0',
    ":Disp 1/0",
]


def register(reg):
    reg("tiprog60005", "exp60005d", [], tests, "en.wikipedia.org/wiki/TI-BASIC")
