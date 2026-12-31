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
    t = Source(f'program Wrap;\nbegin\n  put({_q(left)}, "{D}", {_q(right)});\nend Wrap;\n')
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
    "proset60021": [
        "ProSet",
        "Doberkat SETL/Ada sets, tuples, maps, quantifiers and procedures / CPython WASI",
    ]
}

wrap = {"proset60021": emit}

tests = [
    (
        "program Sets;\n"
        "var A, B, C, T;\n"
        "begin\n"
        "  A := {1, 2, 3};\n"
        "  B := {2, 3, 4} with 5 less 4;\n"
        "  C := {x * 10 : x in A * B};\n"
        "  T := [x * 10 : x in A * B];\n"
        "  put(#C, \":\", T(2));\n"
        "end Sets;\n",
        "2:30",
    ),
    (
        "program Maps;\n"
        "var M, total;\n"
        "begin\n"
        '  M := {["a", 10], ["b", 32]};\n'
        "  total := M(\"a\") + M(\"b\");\n"
        "  if forall k in domain M | M(k) > 5 then\n"
        "    put(total);\n"
        "  else\n"
        "    put(0);\n"
        "  end if;\n"
        "end Maps;\n",
        "42",
    ),
    (
        "program Fact;\n"
        "proc fact(n);\n"
        "begin\n"
        "  if n <= 1 then return 1; end if;\n"
        "  return n * fact(n - 1);\n"
        "end proc;\n"
        "begin\n"
        "  put(fact(5));\n"
        "end Fact;\n",
        "120",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "proset60021": [
        "program Bad;\nbegin\n  put(1 div 0);\nend Bad;\n",
        "program Bad;\nbegin\n  put(x);\nend Wrong;\n",
        "program Bad;\nbegin\n  put(\"unclosed);\nend Bad;\n",
    ]
}

ref = "pldb.io/concepts/proset.html"


def register(reg):
    reg("proset60021", "python", ["-B", "/tools/exp60021c.py", "proset60021"], tests, ref)
