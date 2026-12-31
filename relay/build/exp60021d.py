import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _sq(s):
    out = ["'"]
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == "'":
            out.append("\\'")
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
    out.append("'")
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f"program wrap;\nbegin\n  put({_sq(left)}, '{D}', {_sq(right)});\nend;\n")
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
    "summer60021": [
        "SUMMER",
        "Paul Klint CWI Algol-like string scanning, pattern matching and procedures / CPython WASI",
    ]
}

wrap = {"summer60021": emit}

tests = [
    (
        "program ScanTest;\n"
        "var tok;\n"
        "begin\n"
        "  scan 'abc123xyz' for\n"
        "    if lit('abc') then\n"
        "      tok := span('0123456789');\n"
        "      put(tok, ':', size(tok));\n"
        "    fi;\n"
        "  rof;\n"
        "end;\n",
        "123:3",
    ),
    (
        "program ScanArms;\n"
        "begin\n"
        "  scan 'a12b34' {\n"
        "    pat span('0123456789') => put('N');\n"
        "    els => put('.');\n"
        "  };\n"
        "end;\n",
        ".N.N",
    ),
    (
        "program SumLoop;\n"
        "var s, i;\n"
        "proc mul2(x);\n"
        "begin\n"
        "  return x * 2;\n"
        "end;\n"
        "begin\n"
        "  s := 0;\n"
        "  i := 1;\n"
        "  while i <= 4 do\n"
        "    s := s + mul2(i);\n"
        "    i := i + 1;\n"
        "  od;\n"
        "  put(s);\n"
        "end;\n",
        "20",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "summer60021": [
        "program Bad; begin put(1 div 0); end;\n",
        "program Bad; begin span('a'); end;\n",
        "program Bad; begin put('unclosed); end;\n",
    ]
}

ref = "doi.org/10.1145/800027.808473"


def register(reg):
    reg("summer60021", "python", ["-B", "/tools/exp60021d.py", "summer60021"], tests, ref)
