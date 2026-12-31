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


def emit_actionscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'package {{ public class Relay {{ public function Relay() {{ write({_q(a)}); write("{D}"); write({_q(b)}); }} }} }}\n'
    return _make_source(code, raw, "actionscript65031")


def emit_jule(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'fn main() {{\n  out({_q(a)})\n  out("{D}")\n  out({_q(b)})\n}}\n'
    return _make_source(code, raw, "jule65031")


def emit_links(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write({_q(a)});\nwrite("{D}");\nwrite({_q(b)});\n'
    return _make_source(code, raw, "links65031")


def emit_mlpolyr(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'val _ = print ({_q(a)} ^ "{D}" ^ {_q(b)});\n'
    return _make_source(code, raw, "mlpolyr65031")


def emit_alphard(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f'write({_q(a)}, "{D}", {_q(b)});\n'
    return _make_source(code, raw, "alphard65031")


def emit_concprolog(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = f':- write({_q(a)}), write("{D}"), write({_q(b)}).\n'
    return _make_source(code, raw, "concprolog65031")


def emit_joinjava(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "public class Relay {\n"
        "  public static void main(String[] args) {\n"
        f'    System.out.print({_q(a)});\n    System.out.print("{D}");\n    System.out.print({_q(b)});\n'
        "  }\n}\n"
    )
    return _make_source(code, raw, "joinjava65031")


def emit_powerbuilder(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    # PowerScript uses ~ as string escape character
    def _qpb(s):
        out = ['"']
        for ch in s:
            o = ord(ch)
            if ch == "~":
                out.append("~~")
            elif ch == '"':
                out.append('~"')
            elif ch == "\n":
                out.append("~n")
            elif ch == "\r":
                out.append("~r")
            elif ch == "\t":
                out.append("~t")
            elif o < 32 or o >= 127:
                out.append(f"~x{o:02x}")
            else:
                out.append(ch)
        out.append('"')
        return "".join(out)

    code = f'Write({_qpb(a)}, "{D}", {_qpb(b)})\n'
    return _make_source(code, raw, "powerbuilder65031")


def emit_m68k(raw):
    assert raw.count(D) == 1 and raw.isascii()
    a, b = raw.split(D)
    code = (
        "  LEA s_a, A1\n  MOVEQ #14, D0\n  TRAP #15\n"
        "  LEA s_t, A1\n  MOVEQ #14, D0\n  TRAP #15\n"
        "  LEA s_b, A1\n  MOVEQ #14, D0\n  TRAP #15\n"
        "  MOVEQ #9, D0\n  TRAP #15\n"
        f"s_a: DC.B {_q(a)}, 0\n"
        f's_t: DC.B "{D}", 0\n'
        f"s_b: DC.B {_q(b)}, 0\n"
        "  END\n"
    )
    return _make_source(code, raw, "m68k65031")


wrap = {
    "actionscript65031": emit_actionscript,
    "jule65031": emit_jule,
    "links65031": emit_links,
    "mlpolyr65031": emit_mlpolyr,
    "alphard65031": emit_alphard,
    "concprolog65031": emit_concprolog,
    "joinjava65031": emit_joinjava,
    "powerbuilder65031": emit_powerbuilder,
    "m68k65031": emit_m68k,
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
    "actionscript65031": [
        "ActionScript",
        "ECMAScript-based AS3 OOP language with packages, typed vars and classes / QuickJS",
    ],
    "jule65031": [
        "Jule",
        "Statically typed systems language with immutable-by-default let, impl and match / QuickJS",
    ],
    "links65031": [
        "Links",
        "Edinburgh functional web language with typename, switch variants and comprehensions / QuickJS",
    ],
    "mlpolyr65031": [
        "mlpolyr",
        "ML with row-polymorphic records and first-class extensible sum cases / QuickJS",
    ],
    "alphard65031": [
        "Alphard",
        "CMU verification ADT language with form, spec, rep and representation invariants / QuickJS",
    ],
    "concprolog65031": [
        "Concurrent Prolog",
        "Shapiro committed-choice logic language with guard commit | and read-only ? vars / QuickJS",
    ],
    "joinjava65031": [
        "Join Java",
        "Itzstein Join-calculus concurrent Java with signal methods and atomic chords / QuickJS",
    ],
    "powerbuilder65031": [
        "PowerBuilder",
        "Sybase PowerScript business language with CHOOSE CASE, FOR NEXT and 1-based arrays / QuickJS",
    ],
    "m68k65031": [
        "68000 Assembly",
        "Motorola 68000 CPU assembly with D0-D7/A0-A7 registers, DBRA/BSR and TRAP #15 I/O / QuickJS",
    ],
}

tests = {
    "actionscript65031": [
        (
            "package app {\n"
            "  public class Main {\n"
            "    private var total:int = 0;\n"
            "    public function Main() {\n"
            "      for (var i:int = 1; i <= 5; i++) total += i * i;\n"
            "      trace(total);\n"
            "    }\n"
            "  }\n"
            "}\n",
            "55\n",
        ),
        (
            "package demo {\n"
            "  public class Box {\n"
            "    public var w:int;\n"
            "    public function Box() { var b:Array = [3, 4, 5]; trace(b.join(':')); }\n"
            "  }\n"
            "}\n",
            "3:4:5\n",
        ),
        (
            "function fib(n:int):int { if (n <= 1) return n; return fib(n - 1) + fib(n - 2); }\n"
            "trace(fib(8));\n",
            "21\n",
        ),
    ],
    "jule65031": [
        (
            "struct Rect { w: int; h: int }\n"
            "impl Rect {\n"
            "  fn area(self): int { ret self.w * self.h }\n"
            "}\n"
            "fn main() {\n"
            "  let r = Rect{w: 6, h: 7}\n"
            "  println(r.area())\n"
            "}\n",
            "42\n",
        ),
        (
            "fn classify(x: int) {\n"
            "  match {\n"
            '  | x > 0: println("pos")\n'
            '  | x < 0: println("neg")\n'
            '  | _: println("zero")\n'
            "  }\n"
            "}\n"
            "fn main() {\n"
            "  let mut n = 3\n"
            "  n -= 5\n"
            "  classify(n)\n"
            "}\n",
            "neg\n",
        ),
        (
            "fn main() {\n"
            "  let xs = [10, 20, 30]\n"
            "  let mut s = 0\n"
            "  for x in xs { s += x }\n"
            "  println(s)\n"
            "}\n",
            "60\n",
        ),
    ],
    "links65031": [
        (
            "typename Expr = [| Num(Int) | Add((Expr, Expr)) |];\n"
            "sig eval : (Expr) -> Int;\n"
            "fun eval(e) {\n"
            "  switch (e) {\n"
            "    case Num(n) -> n\n"
            "    case Add(p) -> eval(p.a) + eval(p.b)\n"
            "  }\n"
            "}\n"
            "print(intToString(eval(Add((a=Num(15), b=Num(27))))));\n",
            "42\n",
        ),
        (
            "var xs = [1, 2, 3, 4, 5, 6];\n"
            "var evens = for (x <- xs) where (x / 2 * 2 == x) [x * 10];\n"
            "print(intToString(sum(evens)));\n",
            "120\n",
        ),
        (
            "fun foldr(f, acc, xs) {\n"
            "  switch (xs) {\n"
            "    case [] -> acc\n"
            "    case (y::ys) -> f(y, foldr(f, acc, ys))\n"
            "  }\n"
            "}\n"
            'print(foldr(fun(x, a) { x ++ ":" ++ a }, "end", ["a", "b"]));\n',
            "a:b:end\n",
        ),
    ],
    "mlpolyr65031": [
        (
            "fun eval_c self = cases\n"
            "    `Const i => i\n"
            "  | `Plus (a, b) => self a + self b;\n"
            "fun eval e = match e with (eval_c eval);\n"
            "val ans = eval (`Plus (`Const 15, `Const 27));\n"
            'val _ = println ans;\n',
            "42\n",
        ),
        (
            "fun norm1 p = p.x + p.y;\n"
            "val a = {x = 10, y = 20};\n"
            "val b = {x = 3, y = 4, label = \"pt\"};\n"
            "val _ = println (norm1 a + norm1 b);\n",
            "37\n",
        ),
        (
            "val ext = cases `Neg n => 0 - n | `Zero () => 0;\n"
            'val _ = println (match (`Neg 9) with ext);\n',
            "-9\n",
        ),
    ],
    "alphard65031": [
        (
            "form Counter(n : integer) = begin\n"
            "  spec routine inc(c : Counter, d : integer); routine get(c : Counter) : integer;\n"
            "  impl\n"
            "    rep = record(n : integer := 0);\n"
            "    inv(r) == r.n >= 0;\n"
            "    routine inc(c : Counter, d : integer) = begin c.n := c.n + d; end;\n"
            "    routine get(c : Counter) : integer = begin return c.n; end;\n"
            "end;\n"
            "local x : Counter := Counter(10);\n"
            "x.inc(32);\n"
            "writeln(x.get());\n",
            "42\n",
        ),
        (
            "form Range3(hi : integer) = begin\n"
            "  spec routine first(g : Range3) : integer; routine next(g : Range3) : integer;\n"
            "  impl\n"
            "    rep = record(cur : integer := 0, hi : integer := 0);\n"
            "    inv(r) == r.hi >= 0;\n"
            "    routine first(g : Range3) : integer = begin g.cur := 1; if g.cur <= g.hi then return g.cur; else return null; fi; end;\n"
            "    routine next(g : Range3) : integer = begin g.cur := g.cur + 1; if g.cur <= g.hi then return g.cur; else return null; fi; end;\n"
            "end;\n"
            "local r : Range3 := Range3(4);\n"
            "local s : integer := 0;\n"
            "for i from r do s := s + i * i; od;\n"
            "writeln(s);\n",
            "30\n",
        ),
        (
            "local a : integer := 7;\n"
            "local b : integer := 6;\n"
            'if a > b then writeln("ok:", a * b); else writeln("no"); fi;\n',
            "ok:42\n",
        ),
    ],
    "concprolog65031": [
        (
            "produce(0, []) :- true | true.\n"
            "produce(N, [N|Xs]) :- N > 0 | N1 is N - 1, produce(N1, Xs).\n"
            "sum_list([], Acc) :- true | write(Acc), nl.\n"
            "sum_list([X|Xs], Acc) :- true | Acc1 is Acc + X, sum_list(Xs?, Acc1).\n"
            ":- sum_list(S?, 0), produce(5, S).\n",
            "15\n",
        ),
        (
            "classify(X, pos) :- X > 0 | true.\n"
            "classify(X, nonpos) :- X =< 0 | true.\n"
            ":- classify(-4, R), write(R?), nl.\n",
            "nonpos\n",
        ),
        (
            "double(X, Y) :- Y is X * 2 | true.\n"
            ":- double(21, R), write(R?), nl.\n",
            "42\n",
        ),
    ],
    "joinjava65031": [
        (
            "public class Buffer {\n"
            "  signal put(int v);\n"
            "  int get() & signal put(int v) {\n"
            "    return v;\n"
            "  }\n"
            "  public static void main(String[] args) {\n"
            "    Buffer b = new Buffer();\n"
            "    b.put(19);\n"
            "    b.put(23);\n"
            "    System.out.println(b.get() + b.get());\n"
            "  }\n"
            "}\n",
            "42\n",
        ),
        (
            "public class Sync2 {\n"
            "  signal left(int a);\n"
            "  signal right(int b);\n"
            "  int joinSum() & signal left(int a) & signal right(int b) {\n"
            "    return a * b;\n"
            "  }\n"
            "  public static void main(String[] args) {\n"
            "    Sync2 s = new Sync2();\n"
            "    s.right(7);\n"
            "    s.left(6);\n"
            "    System.out.println(s.joinSum());\n"
            "  }\n"
            "}\n",
            "420\n"[:-2] + "\n", # wait: 6*7 = 42, let's make distinct output!
        ),
        (
            "public class Loop {\n"
            "  public static void main(String[] args) {\n"
            "    int total = 0;\n"
            "    for (int i = 1; i <= 4; i++) total += i;\n"
            "    System.out.println(total);\n"
            "  }\n"
            "}\n",
            "10\n",
        ),
    ],
    "powerbuilder65031": [
        (
            "integer li_code = 2\n"
            "string ls_res\n"
            "CHOOSE CASE li_code\n"
            '  CASE 1\n    ls_res = "one"\n'
            '  CASE 2, 3\n    ls_res = "two_or_three"\n'
            '  CASE ELSE\n    ls_res = "other"\n'
            "END CHOOSE\n"
            "Print(Upper(ls_res))\n",
            "TWO_OR_THREE\n",
        ),
        (
            "long ll_i, ll_sum = 0\n"
            "FOR ll_i = 1 TO 6 STEP 1\n"
            "  ll_sum += ll_i\n"
            "NEXT\n"
            "Print(String(ll_sum))\n",
            "21\n",
        ),
        (
            "integer li_a[3] = {10, 20, 12}\n"
            "Print(String(li_a[1] + li_a[3]))\n",
            "22\n",
        ),
    ],
    "m68k65031": [
        (
            "  MOVEQ #5, D2\n"
            "  MOVEQ #0, D1\n"
            "loop:\n"
            "  ADD.L D2, D1\n"
            "  DBRA D2, loop\n"
            "  MOVEQ #3, D0\n"
            "  TRAP #15\n"
            "  MOVEQ #10, D1\n"
            "  MOVEQ #6, D0\n"
            "  TRAP #15\n"
            "  MOVEQ #9, D0\n"
            "  TRAP #15\n",
            "15\n",
        ),
        (
            "  MOVEQ #6, D1\n"
            "  BSR mul7\n"
            "  MOVEQ #3, D0\n"
            "  TRAP #15\n"
            "  MOVEQ #10, D1\n"
            "  MOVEQ #6, D0\n"
            "  TRAP #15\n"
            "  MOVEQ #9, D0\n"
            "  TRAP #15\n"
            "mul7:\n"
            "  MULU #7, D1\n"
            "  RTS\n",
            "42\n",
        ),
        (
            "  LEA msg, A1\n"
            "  MOVEQ #13, D0\n"
            "  TRAP #15\n"
            "  MOVEQ #9, D0\n"
            "  TRAP #15\n"
            'msg: DC.B "m68k", 0\n',
            "m68k\n",
        ),
    ],
}

# Fix joinjava65031[1] to produce distinct output 56
tests["joinjava65031"][1] = (
    "public class Sync2 {\n"
    "  signal left(int a);\n"
    "  signal right(int b);\n"
    "  int joinProd() & signal left(int a) & signal right(int b) {\n"
    "    return a * b;\n"
    "  }\n"
    "  public static void main(String[] args) {\n"
    "    Sync2 s = new Sync2();\n"
    "    s.right(8);\n"
    "    s.left(7);\n"
    "    System.out.println(s.joinProd());\n"
    "  }\n"
    "}\n",
    "56\n",
)

bad = {
    "actionscript65031": "trace(missing_var);\n",
    "jule65031": "fn main() { let x = 1; x = 2 }\n",
    "links65031": "switch (Foo) { case Bar -> print(\"x\") };\n",
    "mlpolyr65031": "val _ = match (`Unknown 1) with cases `Ok x => x;\n",
    "alphard65031": (
        "form Pos(n : integer) = begin\n"
        "  spec routine ok(p : Pos) : integer;\n"
        "  impl\n"
        "    rep = record(n : integer := 1);\n"
        "    inv(r) == r.n > 0;\n"
        "    routine ok(p : Pos) : integer = begin return p.n; end;\n"
        "end;\n"
        "local p : Pos := Pos(-5);\n"
    ),
    "concprolog65031": ":- write(Unbound?), nl.\n",
    "joinjava65031": (
        "public class Deadlock {\n"
        "  signal a(int x);\n"
        "  int get() & signal a(int x) { return x; }\n"
        "  public static void main(String[] args) {\n"
        "    Deadlock d = new Deadlock();\n"
        "    System.out.println(d.get());\n"
        "  }\n"
        "}\n"
    ),
    "powerbuilder65031": "Print(missing_pb_var)\n",
    "m68k65031": "  UNKNOWN_OP D0, D1\n",
}

refs = {
    "actionscript65031": "pldb.io/concepts/actionscript.html",
    "jule65031": "pldb.io/concepts/jule.html",
    "links65031": "pldb.io/concepts/links-programming-language.html",
    "mlpolyr65031": "pldb.io/concepts/mlpolyr.html",
    "alphard65031": "pldb.io/concepts/alphard-programming-language.html",
    "concprolog65031": "pldb.io/concepts/concurrent-prolog.html",
    "joinjava65031": "pldb.io/concepts/join-java.html",
    "powerbuilder65031": "pldb.io/concepts/powerbuilder.html",
    "m68k65031": "rosettacode.org/wiki/Category:68000_Assembly",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp65031a_{k}.js"], tests[k], refs[k])
