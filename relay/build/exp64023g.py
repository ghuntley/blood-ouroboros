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
        "def main():\n"
        f'  return {_q(left)} ++ "{D}" ++ {_q(right)}\n'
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
    "bend64023": [
        "Bend",
        "HigherOrderCO parallel functional language (type, def, bend/fork, fold/match) / CPython WASI",
    ]
}

wrap = {"bend64023": emit}

tests = [
    (
        "type Tree:\n"
        "  Node { ~lft, ~rgt }\n"
        "  Leaf { val }\n"
        "\n"
        "def main():\n"
        "  tree = bend x = 0:\n"
        "    when x < 3:\n"
        "      node = Tree/Node { lft: fork(x + 1), rgt: fork(x + 1) }\n"
        "    else:\n"
        "      node = Tree/Leaf { val: 1 }\n"
        "  res = fold tree:\n"
        "    case Tree/Node:\n"
        "      return tree.lft + tree.rgt\n"
        "    case Tree/Leaf:\n"
        "      return tree.val\n"
        '  return "leaves=" ++ res ++ "\\n"\n',
        "leaves=8\n",
    ),
    (
        "def fact(n):\n"
        "  switch n:\n"
        "    case 0:\n"
        "      return 1\n"
        "    case _:\n"
        "      return n * fact(n - 1)\n"
        "\n"
        "def main():\n"
        '  return "fact6=" ++ fact(6) ++ "\\n"\n',
        "fact6=720\n",
    ),
    (
        "def apply2(f, x):\n"
        "  return f(f(x))\n"
        "\n"
        "def main():\n"
        "  inc3 = lambda n: n + 3\n"
        "  return apply2(inc3, 10)\n",
        "16",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "hvm2-parallel"),
        "PREFIX\nhvm2-parallel\nSUFFIX\n",
    ),
]

bad = {
    "bend64023": [
        "def helper():\n  return 1\n",
        "def main():\n  return missing_sym\n",
        "def main():\n  return 1 / 0\n",
    ]
}


def register(reg):
    reg(
        "bend64023",
        "python",
        ["-B", "/tools/exp64023g.py", "bend64023"],
        tests,
        "github.com/HigherOrderCO/Bend",
    )
