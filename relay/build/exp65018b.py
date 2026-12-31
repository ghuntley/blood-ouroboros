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
            seg = text[i:j].replace('"', '""')
            out.append('    Print "' + seg + '";\n')
            i = j
        else:
            out.append(f"    Print Chr({ord(text[i])});\n")
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = ["Sub Main()\n"]
    _emit_chunks(before, out)
    out.append('    Print "' + D + '";\n')
    _emit_chunks(after, out)
    out.append("End Sub\n")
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
    "brightscript65018": [
        "Brightscript",
        "Roku BrightScript Sub/Function, arrays and associative arrays / CPython WASI",
    ]
}
wrap = {"brightscript65018": emit}
bad = {"brightscript65018": "Sub Main()\n    If 1 Then\nEnd Sub\n"}

tests = [
    (
        "REM BrightScript For/Next and Function\n"
        "Function Fact(n As Integer) As Integer\n"
        "    If n <= 1 Then Return 1\n"
        "    Return n * Fact(n - 1)\n"
        "End Function\n"
        "Sub Main()\n"
        "    Print Fact(5);\n"
        "End Sub\n",
        "120",
    ),
    (
        "Sub Main()\n"
        "    items = [4, 8, 15, 15]\n"
        "    sum = 0\n"
        "    For Each v In items\n"
        "        sum = sum + v\n"
        "    Next\n"
        "    Print sum\n"
        "End Sub\n",
        "42\n",
    ),
    (
        "Sub Main()\n"
        '    cfg = {mode: "roku", count: 3}\n'
        "    For i = 1 To cfg.count Step 1\n"
        '        If i = 2 Then Print cfg.mode;\n'
        "    Next\n"
        "End Sub\n",
        "roku",
    ),
]


def register(reg):
    reg(
        "brightscript65018",
        "python",
        ["-B", "/tools/exp65018b.py", "brightscript65018"],
        tests,
        "pldb.io/concepts/roku-brightscript.html",
    )
