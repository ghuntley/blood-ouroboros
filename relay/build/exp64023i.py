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
        "function main() {\n"
        f'  print("{{}}", {_q(left)})\n'
        f'  print("{{}}", "{D}")\n'
        f'  print("{{}}", {_q(right)})\n'
        "}\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "jakt64023": [
        "Jakt",
        "SerenityOS systems language (struct, enum, match, mut/let, for..in, println) / CPython WASI",
    ]
}

wrap = {"jakt64023": emit}

tests = [
    (
        "enum Expr {\n"
        "  Val(n: i64)\n"
        "  Add(a: i64, b: i64)\n"
        "}\n"
        "function eval_expr(e: Expr) -> i64 {\n"
        "  match e {\n"
        "    Val(n) => return n\n"
        "    Add(a, b) => return a + b\n"
        "  }\n"
        "}\n"
        "function main() {\n"
        "  let e = Expr::Add(a: 19, b: 23)\n"
        '  println("res={}", eval_expr(e))\n'
        "}\n",
        "res=42\n",
    ),
    (
        "struct Pt { x: i64, y: i64 }\n"
        "function main() {\n"
        "  let p = Pt(x: 3, y: 4)\n"
        "  let mut s = 0\n"
        "  for i in 1..6 {\n"
        "    s += i\n"
        "  }\n"
        '  println("norm={};sum={}", p.x * p.x + p.y * p.y, s)\n'
        "}\n",
        "norm=25;sum=15\n",
    ),
    (
        "function main() {\n"
        "  let arr = [10, 20, 30]\n"
        '  println("n={};last={}", arr.size(), arr[2])\n'
        "}\n",
        "n=3;last=30\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "jakt-safe-0"),
        "PREFIX\njakt-safe-0\nSUFFIX\n",
    ),
]

bad = {
    "jakt64023": [
        "function helper() { }\n",
        "function main() {\n  let x = 1\n  x = 2\n}\n",
        "function main() {\n  println(\"{}\", 1 / 0)\n}\n",
    ]
}


def register(reg):
    reg(
        "jakt64023",
        "python",
        ["-B", "/tools/exp64023i.py", "jakt64023"],
        tests,
        "github.com/SerenityOS/jakt",
    )
