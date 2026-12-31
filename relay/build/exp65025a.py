import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "frost65025": [
        "Frost",
        "Ethan Nicholas Frost: value classes, operators, def/var, ranges, string interpolation, try/fail / Python WASI",
    ]
}


def _esc_frost(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "{":
            out.append("\\{")
        elif ch == "}":
            out.append("\\}")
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
    code = f'method main() {{\n    Console.print("{_esc_frost(left)}{D}{_esc_frost(right)}")\n}}\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="frost65025"):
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


wrap = {"frost65025": emit}

tests = [
    (
        'class Complex : Value {\n  def re: Int\n  def im: Int\n  init(r: Int, i: Int) { self.re := r\n self.im := i }\n  function +(o: Complex): Complex { return Complex(re + o.re, im + o.im) }\n  function get_toString(): String { return "{re}+{im}i" }\n}\nmethod main() {\n  def a := Complex(2, 3)\n  def b := Complex(4, 5)\n  Console.printLine("{a + b}")\n}\n',
        "6+8i\n",
    ),
    (
        'method main() {\n  var s := 0\n  for i in 1...5 { s := s + i }\n  try { def x := s / 0\n Console.print(x) } fail (err) { Console.print("{s}:{err.message}") }\n}\n',
        "15:division by zero",
    ),
    (
        'method main() {\n  def items := [10, 20, 30, 40]\n  Console.print(items[1..3].count, ":", items[2])\n}\n',
        "2:30",
    ),
]

bad = {
    "frost65025": [
        "def x := 1\nx := 2\n",
        "method main() { Console.print(missing) }\n",
        "class A : Value { def x: Int\n init() { self.x := 1 }\n}\nmethod main() { def a := A()\n a.x := 2 }\n",
    ]
}


def register(reg):
    reg(
        "frost65025",
        "python",
        ["-B", "/tools/exp65025a.py", "frost65025"],
        tests,
        "pldb.io/concepts/frost.html",
    )
