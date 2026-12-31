import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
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
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _sq_body(raw):
    a, b = _check_raw(raw)
    return a.replace("'", "''") + D + b.replace("'", "''")


def emit_abc(raw):
    t = Source(f"WRITE '{_sq_body(raw)}'\n")
    t.raw = raw
    return t


def emit_hobbes(raw):
    t = Source(f"putStr('{_sq_body(raw)}')\n")
    t.raw = raw
    return t


def emit_moonbit(raw):
    t = Source(f"fn main {{\n  print('{_sq_body(raw)}')\n}}\n")
    t.raw = raw
    return t


def emit_dale(raw):
    a, b = _check_raw(raw)
    body = f"{_esc_cstr(a)}{D}{_esc_cstr(b)}"
    t = Source(f'(import cstdio)\n(def main (fn extern-c int (void) (printf "%s" "{body}") 0))\n')
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP640_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "abc64003": emit_abc,
    "hobbes64003": emit_hobbes,
    "moonbit64003": emit_moonbit,
    "dale64003": emit_dale,
}

labels = {
    "abc64003": [
        "ABC",
        "CWI 1987 language with HOW TO, PUT IN, WRITE and exact rationals / CPython WASI",
    ],
    "hobbes64003": [
        "Hobbes",
        "Morgan Stanley typed functional language with match, tuples and comprehensions / CPython WASI",
    ],
    "moonbit64003": [
        "MoonBit",
        "MoonBit typed language with struct, enum, match and fn main / CPython WASI",
    ],
    "dale64003": [
        "Dale",
        "Lisp-flavored C systems language with S-expression def, fn, let and printf / CPython WASI",
    ],
}

tests = {
    "abc64003": [
        (
            "PUT 0 IN s\nFOR i IN {1..6}:\n    PUT s + i IN s\nWRITE s /\n",
            "21\n",
        ),
        (
            "HOW TO RETURN double x:\n    RETURN x * 2\nPUT 1 / 3 + 1 / 6 IN r\nWRITE double(r), ' ', 'ABC'\n",
            "1 ABC",
        ),
        (
            "PUT {['k']: 42} IN t\nWRITE t['k']\n",
            "42",
        ),
    ],
    "hobbes64003": [
        (
            "let (h, p) = (\"localhost\", 8080) in match p with | 80 -> h ++ \":http\" | 8080 -> h ++ \":alt\" | _ -> h",
            "localhost:alt",
        ),
        (
            "sum([x * x | x <- [1..4]])",
            "30",
        ),
        (
            "double x = x * 2;\nputStr(show(double(21)))",
            "42",
        ),
    ],
    "moonbit64003": [
        (
            "enum Expr { Num(Int); Add(Expr, Expr) }\n"
            "fn eval(e : Expr) -> Int {\n"
            "  match e {\n"
            "    Num(n) => n,\n"
            "    Add(a, b) => eval(a) + eval(b)\n"
            "  }\n"
            "}\n"
            "fn main {\n"
            "  println(eval(Add(Num(19), Num(23))))\n"
            "}\n",
            "42\n",
        ),
        (
            "struct Pt { x : Int; y : Int }\n"
            "fn main {\n"
            "  let p = Pt { x: 3, y: 4 }\n"
            "  let mut s = 0\n"
            "  for i = 1; i <= p.x; i = i + 1 { s = s + i }\n"
            "  print(s + p.y)\n"
            "}\n",
            "10",
        ),
        (
            "fn main { print(\"MoonBit!\") }\n",
            "MoonBit!",
        ),
    ],
    "dale64003": [
        (
            "(import cstdio)\n"
            "(def main (fn extern-c int (void)\n"
            '  (let ((a \\ 19) (b \\ 23)) (printf "%d" (+ a b))) 0))\n',
            "42",
        ),
        (
            "(import cstdio)\n"
            "(def fact (fn extern-c int ((n int))\n"
            "  (if (<= n 1) 1 (* n (fact (- n 1))))))\n"
            "(def main (fn extern-c int (void)\n"
            '  (printf "%d\\n" (fact 5)) 0))\n',
            "120\n",
        ),
        (
            "(import cstdio)\n"
            "(def main (fn extern-c int (void)\n"
            "  (def s (var auto int 0))\n"
            "  (def i (var auto int 1))\n"
            "  (while (<= i 4) (setv s (+ s i)) (setv i (+ i 1)))\n"
            '  (printf "%d" s) 0))\n',
            "10",
        ),
    ],
}

bad = {
    "abc64003": [
        "WRITE 1 / 0\n",
        "IF 1 = 1:\n  PUT 1 IN x\n    PUT 2 IN y\n",
        "WRITE missing_var\n",
    ],
    "hobbes64003": [
        "match 9 with | 1 -> \"a\"",
        "1 / 0",
        "let x = 1 in y",
    ],
    "moonbit64003": [
        "fn helper() -> Int { 1 }\n",
        "fn main { print(1 / 0) }\n",
        "fn main { let x = unknown; }\n",
    ],
    "dale64003": [
        "(import cstdio)\n",
        "(def main (fn extern-c int (void) (printf \"%d\" (/ 1 0)) 0))\n",
        "(def main (fn extern-c int (void) (+ 1\n",
    ],
}

refs = {
    "abc64003": "homepages.cwi.nl/~steven/abc/",
    "hobbes64003": "github.com/Morgan-Stanley/hobbes",
    "moonbit64003": "pldb.io/concepts/moonbit.html",
    "dale64003": "github.com/tomhrr/dale",
}


def register(reg):
    for k in ("abc64003", "hobbes64003", "moonbit64003", "dale64003"):
        reg(k, "python", ["-B", "/tools/exp64003a.py", k], tests[k], refs[k])
