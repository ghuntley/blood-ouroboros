import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "eml65025": [
        "Extended ML",
        "Sannella & Tarlecki wide-spectrum SML: signatures/structures, axiom verification, pattern matching / Python WASI",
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
    code = f'val _ = print "{_esc(left)}{D}{_esc(right)}";\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="eml65025"):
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


wrap = {"eml65025": emit}

tests = [
    (
        "signature MONOID = sig\n  type t\n  val zero : int\n  val add : int * int -> int\n  axiom forall x in [0, 1, 5] => add x zero = x\nend;\nstructure SumMonoid : MONOID = struct\n  val zero = 0\n  fun add x y = x + y\n  fun fact 0 = 1 | fact n = n * fact (n - 1)\nend;\nval _ = print (Int.toString (SumMonoid.fact 5));\n",
        "120",
    ),
    (
        'fun foldsum xs = foldl (fn (x, acc) => x + acc) 0 xs;\nval ys = map (fn x => x * x) [1, 2, 3, 4];\nval _ = print (Int.toString (foldsum ys) ^ "\\n");\n',
        "30\n",
    ),
    (
        "fun sumlist [] = 0 | sumlist (x::xs) = x + sumlist xs;\nval _ = print (let val a = sumlist [10, 20, 12] in Int.toString a end);\n",
        "42",
    ),
]

bad = {
    "eml65025": [
        "signature S = sig val x : int axiom x > 10 end; structure M : S = struct val x = 3 end;\n",
        "val _ = print missing_id;\n",
        "fun f 0 = 1;\nval _ = f 2;\n",
    ]
}


def register(reg):
    reg(
        "eml65025",
        "python",
        ["-B", "/tools/exp65025h.py", "eml65025"],
        tests,
        "en.wikipedia.org/wiki/Extended_ML",
    )
