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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _make_source(code, raw, k):
    assert code.count(D) == 1
    assert code.isascii()
    s = Source(code)
    s.raw = raw
    s.k = k
    return s


def emit_cakeml(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'val _ = TextIO.output (TextIO.stdOut, {_q(a)} ^ "{D}" ^ {_q(b)});\n'
    return _make_source(code, raw, "cakeml64024")


def emit_catala(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write {_q(a)}, "{D}", {_q(b)};\n'
    return _make_source(code, raw, "catala64024")


def emit_c3(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "module relay;\nimport std::io;\nfn void main() {\n"
        f'  io::printf("%s%s%s", {_q(a)}, "{D}", {_q(b)});\n}}\n'
    )
    return _make_source(code, raw, "c364024")


def emit_c2(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "module relay;\nimport stdio as io;\npublic fn i32 main() {\n"
        f'  io.printf("%s%s%s", {_q(a)}, "{D}", {_q(b)});\n  return 0;\n}}\n'
    )
    return _make_source(code, raw, "c264024")


def emit_volt(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "module relay;\nimport core.stdc.stdio;\nfn main() i32 {\n"
        f'  printf("%s%s%s", {_q(a)}, "{D}", {_q(b)});\n  return 0;\n}}\n'
    )
    return _make_source(code, raw, "volt64024")


def emit_elena(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "import system;\npublic Program() {\n"
        f'  console.write({_q(a)});\n  console.write("{D}");\n  console.write({_q(b)});\n}}\n'
    )
    return _make_source(code, raw, "elena64024")


def emit_bython(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "import sys;\n"
        "def emit() {\n"
        f"  sys.stdout.write({_q(a)});\n"
        f'  sys.stdout.write("{D}");\n'
        f"  sys.stdout.write({_q(b)});\n"
        "}\n"
        "emit();\n"
    )
    return _make_source(code, raw, "bython64024")


def emit_pastforever(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write {_q(a)}, "{D}", {_q(b)}\n'
    return _make_source(code, raw, "pastforever64024")


wrap = {
    "cakeml64024": emit_cakeml,
    "catala64024": emit_catala,
    "c364024": emit_c3,
    "c264024": emit_c2,
    "volt64024": emit_volt,
    "elena64024": emit_elena,
    "bython64024": emit_bython,
    "pastforever64024": emit_pastforever,
}


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    return f"print({json.dumps(tpl)}.replace({json.dumps(m)}, {json.dumps(D)}), end='')\n"


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    m = next(f"@@T{i}@@" for i in range(1000) if f"@@T{i}@@" not in s)
    tpl = s.replace(D, m, 1)
    if tpl.endswith("\n"):
        return f"print({json.dumps(tpl[:-1])}.split({json.dumps(m)}).join({json.dumps(D)}));\n"
    return f"std.out.puts({json.dumps(tpl)}.split({json.dumps(m)}).join({json.dumps(D)}));\n"


labels = {
    "cakeml64024": [
        "CakeML",
        "Formally verified Standard ML subset with datatypes, pattern matching and TextIO / QuickJS",
    ],
    "catala64024": [
        "Catala",
        "Inria literate legislative DSL with scopes, default logic and exceptions / QuickJS",
    ],
    "c364024": [
        "C3",
        "Modern C evolution with modules, structs, LIFO defer and foreach slices / QuickJS",
    ],
    "c264024": [
        "C2",
        "Headerless systems C successor with type structs, struct functions and public exports / QuickJS",
    ],
    "volt64024": [
        "Volt",
        "D/C-inspired systems language with post-colon types, struct methods and UFCS / QuickJS",
    ],
    "elena64024": [
        "ELENA",
        "Message-oriented dynamic OOP language with properties and extension blocks / QuickJS",
    ],
    "bython64024": [
        "Bython",
        "Curly-brace Python preprocessor translating {} suites into Python AST / CPython 3.12",
    ],
    "pastforever64024": [
        "Past Forever",
        "10-adic esoteric language resolving infinite loops via fixed-point stabilization / QuickJS",
    ],
}

tests = {
    "cakeml64024": [
        (
            "datatype tree = Leaf of int | Node of tree * tree;\n"
            "fun sumtree (Leaf n) = n\n"
            "  | sumtree (Node (l, r)) = sumtree l + sumtree r;\n"
            "val t = Node (Leaf 15, Node (Leaf 27, Leaf 0));\n"
            'val _ = print (Int.toString (sumtree t) ^ "\\n");\n',
            "42\n",
        ),
        (
            "fun fact 0 = 1\n"
            "  | fact n = n * fact (n - 1);\n"
            'val _ = TextIO.output (TextIO.stdOut, Int.toString (fact 6) ^ "\\n");\n',
            "720\n",
        ),
        (
            "val xs = List.map (fn x => x * x) [1, 2, 3, 4];\n"
            "val total = List.foldl (fn (x, acc) => x + acc) 0 xs;\n"
            'val _ = print (Int.toString total ^ "\\n");\n',
            "30\n",
        ),
    ],
    "catala64024": [
        (
            "```catala\n"
            "declaration scope TaxCalc:\n"
            "  input income content money\n"
            "  input children content integer\n"
            "  internal rate content decimal\n"
            "  output tax content money\n"
            "scope TaxCalc:\n"
            "  label base\n"
            "  definition rate equals 20 %\n"
            "  label family_cut exception base\n"
            "  definition rate under condition children >= 2 consequence equals 10 %\n"
            "  definition tax equals income * rate\n"
            "  assertion tax >= 0\n"
            "```\n"
            "interpret TaxCalc(income = $1000, children = 3);\n",
            "tax=100\n",
        ),
        (
            "declaration scope TaxCalc:\n"
            "  input income content money\n"
            "  input children content integer\n"
            "  internal rate content decimal\n"
            "  output tax content money\n"
            "scope TaxCalc:\n"
            "  label base\n"
            "  definition rate equals 20 %\n"
            "  label family_cut exception base\n"
            "  definition rate under condition children >= 2 consequence equals 10 %\n"
            "  definition tax equals income * rate\n"
            "interpret TaxCalc(income = $500, children = 1);\n",
            "tax=100\n",
        ),
        (
            "declaration scope Bonus:\n"
            "  input years content integer\n"
            "  output amount content money\n"
            "scope Bonus:\n"
            "  definition amount equals if years >= 5 then $250 else $50\n"
            "interpret Bonus(years = 7);\n",
            "amount=250\n",
        ),
    ],
    "c364024": [
        (
            "module demo;\nimport std::io;\n"
            "struct Vec2 { int x; int y; fn int dot(self, Vec2 o) { return self.x * o.x + self.y * o.y; } }\n"
            "fn void main() {\n"
            "  Vec2 a = { 3, 4 };\n"
            "  Vec2 b = { 5, 6 };\n"
            '  io::printfn("%d", a.dot(b));\n'
            "}\n",
            "39\n",
        ),
        (
            "module defer_test;\nimport std::io;\n"
            "fn void main() {\n"
            '  defer io::printn("end");\n'
            '  defer io::printf("mid:");\n'
            '  io::printf("start:");\n'
            "}\n",
            "start:mid:end\n",
        ),
        (
            "module loop_test;\nimport std::io;\n"
            "fn void main() {\n"
            "  int[] nums = { 2, 4, 6 };\n"
            "  foreach (&n : nums) { *n *= 3; }\n"
            "  int s = 0;\n"
            "  foreach (i, v : nums) { s += i + v; }\n"
            '  io::printfn("%d", s);\n'
            "}\n",
            "39\n",
        ),
    ],
    "c264024": [
        (
            "module geom;\nimport stdio as io;\n"
            "public type Point struct @(packed) { i32 x; i32 y; }\n"
            "fn void Point.scale(Point* p, i32 k) { p.x *= k; p.y *= k; }\n"
            "public fn i32 main() {\n"
            "  Point p = { 3, 7 };\n"
            "  p.scale(4);\n"
            '  io.printf("%d,%d\\n", p.x, p.y);\n'
            "  return 0;\n"
            "}\n",
            "12,28\n",
        ),
        (
            "module math_demo;\nimport stdio as io;\n"
            "fn i32 fib(i32 n) { if (n <= 1) return n; return fib(n - 1) + fib(n - 2); }\n"
            "public fn i32 main() {\n"
            '  io.printf("%d\\n", fib(8));\n'
            "  return 0;\n"
            "}\n",
            "21\n",
        ),
        (
            "module loop_demo;\nimport stdio as io;\n"
            "public fn i32 main() {\n"
            "  i32 sum = 0;\n"
            "  for (i32 i = 1; i <= 5; i++) sum += i * i;\n"
            '  io.printf("%d\\n", sum);\n'
            "  return 0;\n"
            "}\n",
            "55\n",
        ),
    ],
    "volt64024": [
        (
            "module app;\nimport core.stdc.stdio;\n"
            "struct Box { w: i32; h: i32; fn area() i32 { return w * h; } }\n"
            "fn main() i32 {\n"
            "  b: Box;\n"
            "  b.w = 6; b.h = 7;\n"
            '  printf("%d\\n", b.area());\n'
            "  return 0;\n"
            "}\n",
            "42\n",
        ),
        (
            "module ufcs_demo;\nimport core.stdc.stdio;\n"
            "fn addScaled(a: i32, b: i32, k: i32) i32 { return a + b * k; }\n"
            "fn main() i32 {\n"
            '  printf("%d\\n", 10.addScaled(5, 3));\n'
            "  return 0;\n"
            "}\n",
            "25\n",
        ),
        (
            "module range_demo;\nimport core.stdc.stdio;\n"
            "fn main() i32 {\n"
            "  s: i32 = 0;\n"
            "  foreach (i; 1..6) { s += i; }\n"
            '  printf("%d\\n", s);\n'
            "  return 0;\n"
            "}\n",
            "15\n",
        ),
    ],
    "elena64024": [
        (
            "import extensions;\n"
            "class Counter {\n"
            "  int _value;\n"
            "  prop int Value { get() = _value; set(int v) { _value := v; } }\n"
            "  increment(int n) { _value := _value + n; }\n"
            "}\n"
            "public Program() {\n"
            "  var c := new Counter();\n"
            "  c.Value := 15;\n"
            "  c.increment(27);\n"
            "  console.printLine(c.Value);\n"
            "}\n",
            "42\n",
        ),
        (
            "import extensions;\n"
            "singleton MathExt {\n"
            "  extension triple(int x) = x * 3;\n"
            "}\n"
            "public Program() {\n"
            "  int v := 9;\n"
            "  console.printLine(v.triple());\n"
            "}\n",
            "27\n",
        ),
        (
            "import system;\n"
            "class Greeter {\n"
            "  string _who;\n"
            "  constructor(string w) { _who := w; }\n"
            '  greet() = "hello," + _who;\n'
            "}\n"
            "public Program() {\n"
            '  var g := new Greeter("elena");\n'
            "  console.printLine(g.greet());\n"
            "}\n",
            "hello,elena\n",
        ),
    ],
    "bython64024": [
        (
            "def sq_sum(nums) {\n"
            "  total = 0;\n"
            "  for x in nums {\n"
            "    if x % 2 == 0 {\n"
            "      total += x * x;\n"
            "    }\n"
            "  }\n"
            "  return total;\n"
            "}\n"
            "print(sq_sum([1, 2, 3, 4, 5]));\n",
            "20\n",
        ),
        (
            "class Acc {\n"
            "  def __init__(self, v) {\n"
            "    self.v = v;\n"
            "  }\n"
            "  def add(self, d) {\n"
            "    self.v += d;\n"
            "    return self.v;\n"
            "  }\n"
            "}\n"
            "a = Acc(10);\n"
            "print(a.add(32));\n",
            "42\n",
        ),
        (
            "d = dict(alpha=3, beta=4);\n"
            "print(d['alpha'] + d['beta']);\n",
            "7\n",
        ),
    ],
    "pastforever64024": [
        (
            "x = 5\n"
            "forever:\n"
            "    x = x * x\n"
            "show x\n",
            "...918212890625\n",
        ),
        (
            "x = 12345\n"
            "show digitsum(x)\n"
            "show backwards(x)\n",
            "15\n54321\n",
        ),
        (
            "n = 1221\n"
            "if n is a palindrome:\n"
            '    show "pal"\n'
            "else:\n"
            '    show "no"\n',
            "pal\n",
        ),
    ],
}

bad = {
    "cakeml64024": 'datatype Bad = Foo;\nval _ = print "x";\n',
    "catala64024": (
        "declaration scope Conflict:\n  output x content integer\n"
        "scope Conflict:\n  definition x equals 1\n  definition x equals 2\n"
        "interpret Conflict;\n"
    ),
    "c364024": 'module m;\nfn void main() { io::printn("no_import"); }\n',
    "c264024": 'import stdio as io;\npublic fn i32 main() { return 0; }\n',
    "volt64024": "fn main() i32 { return 0; }\n",
    "elena64024": "public Program() { var x := 1; x.missingMsg(); }\n",
    "bython64024": "def f():\n    return 1\nprint(f())\n",
    "pastforever64024": "x = 1\nforever:\n    x = x + 1\nshow x\n",
}

refs = {
    "cakeml64024": "cakeml.org/",
    "catala64024": "pldb.io/concepts/catala.html",
    "c364024": "pldb.io/concepts/c3.html",
    "c264024": "pldb.io/concepts/c2.html",
    "volt64024": "pldb.io/concepts/volt.html",
    "elena64024": "pldb.io/concepts/elena.html",
    "bython64024": "pldb.io/concepts/bython.html",
    "pastforever64024": "pldb.io/concepts/past-forever.html",
}


def register(reg):
    for k in labels:
        if k == "bython64024":
            reg(k, "python", ["-B", "/tools/exp64024a_bython64024.py"], tests[k], refs[k])
        else:
            reg(k, "qjs", ["--std", "--script", f"/tools/exp64024a_{k}.js"], tests[k], refs[k])
