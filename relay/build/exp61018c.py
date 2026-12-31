import json

D = "__INSERT_TABLE__"
KEY = "gentran61018"
NAME = "GENTRAN"
REF = "reduce-algebra.com/manual/manualch20.html"


class Source(str):
    pass


def _gt_str(s):
    return "'" + s.replace("'", "''") + "'"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "gentranlang: c $\n"
        f"gentran(literal({_gt_str(left)})) $\n"
        f"gentran(literal('{D}')) $\n"
        f"gentran(literal({_gt_str(right)})) $\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@GENTRAN_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@GENTRAN_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Symbolic CAS-to-FORTRAN/C/RATFOR code generator & translator / QuickJS"]
}
wrap = {KEY: emit}
bad = [
    "gentranlang: unknown $",
    "gentran(unclosed(",
    "bad_keyword $",
]
tests = [
    (
        "gentranlang: c $\n"
        "gentran(fac(n) := block(type(int, fac, n, i, f), f: 1, for i: 2 thru n do f: f * i, return(f))) $\n",
        "int fac(n)\nint n;\n{\n  int i, f;\n  f = 1;\n  for (i = 2; i <= n; i++)\n    f = (f * i);\n  return f;\n}\n",
    ),
    (
        "gentranlang: fortran $\n"
        "gentran(y : a * x^2 + b * x) $\n",
        "      y = ((a * x ** 2) + (b * x))\n",
    ),
    (
        "gentranlang: c $\n"
        "gentran(if x > 0 then y : x^2 else y : 0) $\n",
        "if (x > 0)\n  y = pow(x, 2);\nelse\n  y = 0;\n",
    ),
]


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp61018b_gentran.js"], tests, REF)
