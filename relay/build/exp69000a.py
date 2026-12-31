import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "parasail69000": [
        "ParaSail",
        "Parallel Specification and Implementation Language: concurrent loops, || blocks, {> <} assertions, optional / Python WASI",
    ]
}


def _esc(s):
    out = []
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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'func main(var IO) is\n  IO.Print("{_esc(left)}{D}{_esc(right)}");\nend func main;\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="parasail69000"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"parasail69000": emit}

tests = [
    (
        "func Sum(N : Integer) {> N >= 0 <} is\n  var S := 0;\n  for I in 1..N concurrent loop\n    S += I;\n  end loop\n  return S;\nend func Sum;\nfunc main(var IO) is\n  var A := 0;\n  var B := 0;\n  A := Sum(5) || B := Sum(4);\n  IO.Println(A + B);\nend func main;\n",
        "25\n",
    ),
    (
        "func main(var IO) is\n  var X : optional Integer := null;\n  if X is null then\n    X := 42;\n  end if\n  if X not null then\n    IO.Print(X);\n  end if\nend func main;\n",
        "42",
    ),
    (
        "func Fib(N : Integer) -> Integer is\n  if N < 2 then\n    return N;\n  else\n    return Fib(N - 1) + Fib(N - 2);\n  end if\nend func Fib;\nfunc main(var IO) is\n  IO.Print(Fib(8));\nend func main;\n",
        "21",
    ),
]

bad = {
    "parasail69000": [
        "func f(X : Integer) {> X > 0 <} is return X; end func f; func main(var IO) is IO.Print(f(0)); end func main;\n",
        "func main(var IO) is const C := 1; C := 2; end func main;\n",
        "func main(var IO) is IO.Print(missing); end func main;\n",
    ]
}


def register(reg):
    reg(
        "parasail69000",
        "python",
        ["-B", "/tools/exp69000a.py", "parasail69000"],
        tests,
        "en.wikipedia.org/wiki/ParaSail_(programming_language)",
    )
