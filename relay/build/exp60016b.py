import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _emit_chunks(text, out):
    i = 0
    n = len(text)
    while i < n:
        j = i
        while j < n and 32 <= ord(text[j]) < 127:
            j += 1
        if j > i:
            out.append("= " + text[i:j] + "\n")
            i = j
        else:
            out.append(f"N {ord(text[i])}\n")
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = [
        ".$;@0\n",
        "= $.\n",
        "@F8@10;\n",
        ";\n",
        "N $.\n",
        "@F9(@10);\n",
        ";\n",
        ".\n",
    ]
    _emit_chunks(before, out)
    out.append("= " + D + "\n")
    _emit_chunks(after, out)
    res = Source("".join(out))
    res.raw = raw
    return res


def dyn(d, k=None):
    return d


def py_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "print(" + json.dumps(body) + ".replace(" + json.dumps(tok) + ', "' + D + '"), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "std.out.puts(" + json.dumps(body) + ".split(" + json.dumps(tok) + ').join("' + D + '"));\n'


labels = {
    "stage260016": [
        "STAGE2",
        "Waite Mobile Programming System line-driven macro processor / C17 WASI",
    ]
}
wrap = {"stage260016": emit}
bad = {"stage260016": "bad_flag_line\n"}

tests = [
    (
        ".$;@0\nSET $ TO $.\n@F1(@10=@20);\n;\nGET $.\n@F0@11;\n;\n.\nSET K TO 42\nGET K\n",
        "42\n",
    ),
    (
        ".$;@0\nEVAL $.\n@F0@12;\n;\nLEN $.\n@F0@13;\n;\n.\nEVAL 6*(4+3)\nLEN stage2\n",
        "42\n6\n",
    ),
    (
        ".$;@0\nPAIR $,$..\n;\nIF $ = $ THEN $.\n@F2(1,@10=@20);\n@F5;\n@F0@30;\n;\n.\nIF A = A THEN YES\nIF A = B THEN NO\n",
        "YES\n",
    ),
    (
        ".$;@0\nADD $ TO $.\n@F0LOAD @10;\n@F0ADDTO @20;\n;\nDOUBLE $.\nADD @10 TO @10;\n;\n.\nDOUBLE ACC\n",
        "LOAD ACC\nADDTO ACC\n",
    ),
]


def register(reg):
    reg(
        "stage260016",
        "exp60016b",
        [],
        tests,
        "en.wikipedia.org/wiki/STAGE2",
    )
