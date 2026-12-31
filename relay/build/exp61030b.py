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
    t = Source(
        "class Wrap\n"
        "chan out : [s! : String]\n"
        "state ok : Int\n"
        "INIT ok = 1\n"
        f'effect out == [ s! = {_q(left)} ++ "{D}" ++ {_q(right)} ]\n'
        "main = out -> SKIP\n"
        "end\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "cspoz61030": [
        "CSP-OZ",
        "Fischer CSP + Object-Z classes (chan, state, INIT, Delta effects, main) / CPython WASI",
    ]
}

wrap = {"cspoz61030": emit}

tests = [
    (
        "class Counter\n"
        "chan inc\n"
        "chan out : [y! : Int]\n"
        "state n : Int\n"
        "INIT n = 0\n"
        "effect\n"
        "  inc == [ Delta(n) | n < 3 & n' = n + 1 ]\n"
        "  out == [ y! = n ]\n"
        "main = (inc -> main) [] (out -> SKIP)\n"
        "end\n",
        "3",
    ),
    (
        "class Buffer\n"
        "chan push1; push2; out : [v! : Int]\n"
        "state q : seq Int\n"
        "INIT q = <>\n"
        "effect\n"
        "  push1 == [ Delta(q) | q' = q ++ <10> ]\n"
        "  push2 == [ Delta(q) | q' = q ++ <32> ]\n"
        "  out == [ Delta(q) | len(q) > 0 & v! = head(q) & q' = tail(q) ]\n"
        "main = push1 -> push2 -> out -> out -> SKIP\n"
        "end\n",
        "1032",
    ),
    (
        "class Guarded\n"
        "chan out : [s! : String]\n"
        "state x : Int\n"
        "INIT x = 42\n"
        "effect out == [ s! = \"OK\" ]\n"
        "main = (x > 10 & out -> SKIP) [] STOP\n"
        "end\n",
        "OK",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "cspoz61030": [
        "class Bad\nstate x : Int\nINIT x = 1\neffect inc == [ x' = 2 ]\nmain = inc -> SKIP\nend\n",
        "class Bad\nstate x : Int\nINIT x = 0\nend\n",
        "class Bad\nmain = out!\"unclosed -> SKIP\nend\n",
    ]
}

ref = "pldb.io/concepts/csp-oz.html"


def register(reg):
    reg("cspoz61030", "python", ["-B", "/tools/exp61030b.py", "cspoz61030"], tests, ref)
