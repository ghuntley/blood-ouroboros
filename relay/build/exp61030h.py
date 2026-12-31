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
        f'let a : String = {_q(left)} in\n'
        f'let b : String = "{D}" in\n'
        f'let c : String = {_q(right)} in\n'
        "emit ((a ++ b) ++ c)\n"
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
    "henk61030": [
        "henk",
        "Simon Peyton Jones & Erik Meijer Pure Type System (lambda-cube) typed intermediate language / CPython WASI",
    ]
}

wrap = {"henk61030": emit}

tests = [
    (
        "let id : Pi (a : *) -> a -> a =\n"
        "  \\ (a : *) (x : a) -> x\n"
        "in\n"
        "emit (id Int (6 * 7))\n",
        "42",
    ),
    (
        "data Bool : * = { True : Bool; False : Bool };\n"
        "let choose : Pi (a : *) -> Bool -> a -> a -> a =\n"
        "  \\ (a : *) (b : Bool) (t : a) (f : a) ->\n"
        "    case b of { True -> t; False -> f }\n"
        "in\n"
        'emit (choose String True "YES" "NO")\n',
        "YES",
    ),
    (
        "let apply : Pi (a : *) -> (a -> a) -> a -> a =\n"
        "  \\ (a : *) (f : a -> a) (x : a) -> f (f x)\n"
        "in\n"
        "let inc : Int -> Int = \\ (n : Int) -> n + 1 in\n"
        "emit (apply Int inc 40)\n",
        "42",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "henk61030": [
        'let x : Int = "wrong" in emit x\n',
        "let f : Int -> Int = \\ (n : Int) -> n + 1 in emit (f \"bad\")\n",
        'emit ("unclosed)\n',
    ]
}

ref = "www.microsoft.com/en-us/research/publication/henk-a-typed-intermediate-language/"


def register(reg):
    reg("henk61030", "python", ["-B", "/tools/exp61030h.py", "henk61030"], tests, ref)
