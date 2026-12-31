import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f'main = putStr "{_esc(a)}{D}{_esc(b)}"\n')
    t.raw = raw
    t.k = "c2hshaskell66027"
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


wrap = {"c2hshaskell66027": emit}
labels = {
    "c2hshaskell66027": [
        "C2hs Haskell",
        "Haskell-to-C .chs FFI DSL with #c/#endc, sizeof, offsetof, enum, get/set hooks / QuickJS",
    ]
}

tests = [
    (
        "#c\n"
        "typedef struct { char tag; int x; long y; } Rec;\n"
        "#endc\n"
        "main = do {\n"
        "  putStr ((show {#sizeof Rec#}) ++ \":\" ++ (show {#offsetof Rec->y#}) ++ \":\" ++ (show {#alignof Rec#}))\n"
        "}\n",
        "16:8:8",
    ),
    (
        "#c\n"
        "enum Color { COLOR_RED = 10, COLOR_GREEN, COLOR_BLUE = 40 };\n"
        "#endc\n"
        "{#enum Color {underscoreToCase}#}\n"
        "main = do {\n"
        "  print (ColorRed + ColorGreen + ColorBlue)\n"
        "}\n",
        "61",
    ),
    (
        "#c\n"
        "typedef struct { int x; int y; } Point;\n"
        "#endc\n"
        "main = do {\n"
        "  p <- newStruct {#sizeof Point#};\n"
        "  {#set Point->x#} p 19;\n"
        "  {#set Point->y#} p 23;\n"
        "  ax <- {#get Point->x#} p;\n"
        "  ay <- {#get Point->y#} p;\n"
        "  print (ax + ay)\n"
        "}\n",
        "42",
    ),
]

bad = [
    "main = print {#sizeof MissingStruct#}",
    "#c\ntypedef struct { int x; } A;\nmain = print 1",
    "helper = 42",
]


def register(reg):
    reg(
        "c2hshaskell66027",
        "qjs",
        ["--std", "--script", "/tools/exp66027e_c2hshaskell66027.js"],
        tests,
        "github.com/haskell/c2hs",
    )
