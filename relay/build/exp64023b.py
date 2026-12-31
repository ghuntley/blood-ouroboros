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
        "block:\n"
        f"  print({_q(left)})\n"
        f'  print("{D}")\n'
        f"  print({_q(right)})\n"
        "end\n"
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
    "pyret64023": [
        "Pyret",
        "Brown PLT functional educational language (fun, data, cases, where/is, [list:]) / CPython WASI",
    ]
}

wrap = {"pyret64023": emit}

tests = [
    (
        "data Tree:\n"
        "  | leaf(val :: Number)\n"
        "  | node(lft :: Tree, rgt :: Tree)\n"
        "end\n"
        "fun tree-sum(t :: Tree) -> Number:\n"
        "  cases (Tree) t:\n"
        "    | leaf(v) => v\n"
        "    | node(l, r) => tree-sum(l) + tree-sum(r)\n"
        "  end\n"
        "where:\n"
        "  tree-sum(node(leaf(4), node(leaf(5), leaf(6)))) is 15\n"
        "end\n"
        "block:\n"
        "  t = node(leaf(10), node(leaf(20), leaf(12)))\n"
        "  print(string-append(string-append(\"sum=\", num-to-string(tree-sum(t))), \"\\n\"))\n"
        "end\n",
        "sum=42\n",
    ),
    (
        "fun sq(n :: Number) -> Number:\n"
        "  n * n\n"
        "end\n"
        "block:\n"
        "  xs = [list: 1, 2, 3, 4]\n"
        "  ys = map(sq, xs)\n"
        "  tot = foldl(lam(acc, x): acc + x end, 0, ys)\n"
        "  print(string-append(num-to-string(tot), \"\\n\"))\n"
        "end\n",
        "30\n",
    ),
    (
        "fun fact(n :: Number) -> Number:\n"
        "  if n <= 1:\n"
        "    1\n"
        "  else:\n"
        "    n * fact(n - 1)\n"
        "  end\n"
        "where:\n"
        "  fact(5) is 120\n"
        "end\n"
        "block:\n"
        "  print(string-append(num-to-string(fact(6)), \"\\n\"))\n"
        "end\n",
        "720\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "list:1,2,3"),
        "PREFIX\nlist:1,2,3\nSUFFIX\n",
    ),
]

bad = {
    "pyret64023": [
        "fun bad(x): x where: bad(2) is 9 end\n",
        "block: print(unbound_name) end\n",
        "block: print(1 / 0) end\n",
    ]
}


def register(reg):
    reg(
        "pyret64023",
        "python",
        ["-B", "/tools/exp64023b.py", "pyret64023"],
        tests,
        "www.pyret.org",
    )
