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
        f"write({_q(left)})\n"
        f'write("{D}")\n'
        f"write({_q(right)})\n"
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
    "vigil64023": [
        "Vigil",
        "Bob Nystrom contract-enforcing language (def, implore preconditions, swear postconditions) / CPython WASI",
    ]
}

wrap = {"vigil64023": emit}

tests = [
    (
        "def safe_div(a, b):\n"
        "  implore b != 0\n"
        "  q = a / b\n"
        "  swear q * b <= a\n"
        "  return q\n"
        'print("q=" + str(safe_div(42, 6)))\n',
        "q=7\n",
    ),
    (
        "def fib(n):\n"
        "  implore n >= 0\n"
        "  if n <= 1:\n"
        "    return n\n"
        "  return fib(n - 1) + fib(n - 2)\n"
        'print("fib8=" + str(fib(8)))\n',
        "fib8=21\n",
    ),
    (
        "i = 1\n"
        "acc = 0\n"
        "while i <= 5:\n"
        "  acc += i\n"
        "  i += 1\n"
        'print("sum=" + str(acc))\n',
        "sum=15\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "oath-kept-100"),
        "PREFIX\noath-kept-100\nSUFFIX\n",
    ),
]

bad = {
    "vigil64023": [
        "def safe_div(a, b):\n  implore b != 0\n  return a / b\nprint(safe_div(10, 0))\n",
        "def bad_post(x):\n  r = x - 1\n  swear r > x\n  return r\nprint(bad_post(5))\n",
        "print(missing_var)\n",
    ]
}


def register(reg):
    reg(
        "vigil64023",
        "python",
        ["-B", "/tools/exp64023k.py", "vigil64023"],
        tests,
        "github.com/munificent/vigil",
    )
