import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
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
    t = Source(
        f"load str {_q(left)}\n"
        "put str\n"
        f"load str '{D}'\n"
        "put str\n"
        f"load str {_q(right)}\n"
        "put str\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP680_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP680_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "lasagna68004": [
        "Lasagna",
        "Typed stack-based esolang (.txt.lsg load/put/add/subtract/order/cast/jumpzero/return) / CPython WASI",
    ]
}

wrap = {"lasagna68004": emit}

tests = [
    (
        "[Sum recursion using jumpnonzero + jump stack return]\n"
        "load u16 0_u16\n"
        "load u16 5_u16\n"
        "jump sum_loop\n"
        "discard u16\n"
        "put u16\n"
        "load str '\\n'\n"
        "put str\n"
        "return\n"
        "label sum_loop\n"
        "copy u16\n"
        "jumpnonzero do_step\n"
        "return\n"
        "label do_step\n"
        "copy u16\n"
        "rotleft\n"
        "rotleft\n"
        "add u16\n"
        "discard u8\n"
        "rotright\n"
        "load u16 1_u16\n"
        "subtract u16\n"
        "discard u8\n"
        "jump sum_loop\n"
        "return\n",
        "15\n",
    ),
    (
        "load i32 42_i32\n"
        "load i32 -12_i32\n"
        "add i32\n"
        "discard u8\n"
        "cast i32 str\n"
        "discard u8\n"
        "load str 'val='\n"
        "put str\n"
        "put str\n"
        "load str '\\n'\n"
        "put str\n",
        "val=30\n",
    ),
    (
        "load u8 7_u8\n"
        "load u8 3_u8\n"
        "order u8\n"
        "load u8 255_u8\n"
        "order u8\n"
        "discard u8\n"
        "load str 'gt='\n"
        "put str\n"
        "load float 3.5\n"
        "load float 2.0\n"
        "multiply float\n"
        "discard u8\n"
        "put float\n",
        "gt=7",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "lasagna-txt-lsg"),
        "PREFIX\nlasagna-txt-lsg\nSUFFIX\n",
    ),
]

bad = {
    "lasagna68004": [
        "put str\n",
        "load u8 999_u8\n",
        "jump missing_label\n",
    ]
}


def register(reg):
    reg(
        "lasagna68004",
        "python",
        ["-B", "/tools/exp68004a.py", "lasagna68004"],
        tests,
        "esolangs.org/wiki/Lasagna",
    )
