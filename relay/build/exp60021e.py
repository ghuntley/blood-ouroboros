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
    t = Source(f'procedure main()\n  writes({_q(left)}, "{D}", {_q(right)})\nend\n')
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
    "seque60021": [
        "Seque",
        "Griswold & O'Bagy Icon-embedded streams (Phi, Izero, Iplus, derived streams, generators) / CPython WASI",
    ]
}

wrap = {"seque60021": emit}

tests = [
    (
        "procedure main()\n"
        "  local Squares\n"
        "  Squares := [i ^ 2]\n"
        "  every x := Squares \\ 4 do writes(x, \",\")\n"
        "end\n",
        "1,4,9,16,",
    ),
    (
        "procedure main()\n"
        "  local S\n"
        "  S := [i * 2 : i in Izero][1:4]\n"
        "  write(*S, \":\", S[3])\n"
        "end\n",
        "4:4\n",
    ),
    (
        "procedure gen(n)\n"
        "  suspend 10 to n\n"
        "end\n"
        "procedure main()\n"
        "  every writes(gen(12))\n"
        "end\n",
        "101112",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "seque60021": [
        "procedure main()\n  write(Iplus[0])\nend\n",
        "procedure main()\n  write(*Iplus)\nend\n",
        "procedure main()\n  write(\"unclosed)\nend\n",
    ]
}

ref = "www2.cs.arizona.edu/icon/docs/ipd81.pdf"


def register(reg):
    reg("seque60021", "python", ["-B", "/tools/exp60021e.py", "seque60021"], tests, ref)
