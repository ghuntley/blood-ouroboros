"""exp65024a: 9 distinct languages from part24.csv (Lustre, BETA, Agora, never, Hedy, Frank, lever, MAXScript, E)."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code, raw):
    assert code.count(D) == 1, f"Expected 1 {D}, got {code.count(D)}"
    assert code.isascii(), "Wrapped source must be pure ASCII"
    s = Source(code)
    s.raw = raw
    return s


_DQ_TRANS = str.maketrans(
    {
        "\\": "\\\\",
        '"': '\\"',
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
        "\0": "\\0",
        **{chr(i): f"\\x{i:02x}" for i in range(1, 32) if chr(i) not in "\n\r\t"},
        chr(127): "\\x7f",
    }
)

_SQ_TRANS = str.maketrans(
    {
        "\\": "\\\\",
        "'": "\\'",
        "\n": "\\n",
        "\r": "\\r",
        "\t": "\\t",
        "\0": "\\0",
        **{chr(i): f"\\x{i:02x}" for i in range(1, 32) if chr(i) not in "\n\r\t"},
        chr(127): "\\x7f",
    }
)


def _dq(s):
    return s.translate(_DQ_TRANS)


def _sq(s):
    return s.translate(_SQ_TRANS)


def _split_raw(raw):
    assert raw.isascii(), "raw must be ASCII"
    assert raw.count(D) == 1, f"raw must contain {D} exactly once"
    return raw.split(D)


def _lustre_wrap(raw):
    a, b = _split_raw(raw)
    expr_parts = []
    if a:
        expr_parts.append('"' + _dq(a) + '"')
    expr_parts.append('"' + D + '"')
    if b:
        expr_parts.append('"' + _dq(b) + '"')
    code = "node Main() returns (out: string);\nlet\n  out = " + " + ".join(expr_parts) + ";\ntel.\n"
    return _make_source(code, raw)


def _beta_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []
    if a:
        stmts.append("'" + _sq(a) + "'->puttext")
    stmts.append("'" + D + "'->puttext")
    if b:
        stmts.append("'" + _sq(b) + "'->puttext")
    return _make_source("(# do " + "; ".join(stmts) + " #)\n", raw)


def _agora_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []
    if a:
        stmts.append('display: "' + _dq(a) + '"')
    stmts.append('display: "' + D + '"')
    if b:
        stmts.append('display: "' + _dq(b) + '"')
    return _make_source("; ".join(stmts) + "\n", raw)


def _never_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []
    if a:
        stmts.append('prints("' + _dq(a) + '");')
    stmts.append('prints("' + D + '");')
    if b:
        stmts.append('prints("' + _dq(b) + '");')
    return _make_source("func main() -> int { " + " ".join(stmts) + " 0 }\n", raw)


def _hedy_wrap(raw):
    a, b = _split_raw(raw)
    lines = []
    if a:
        lines.append("print('" + _sq(a) + "', end='')")
    lines.append("print('" + D + "', end='')")
    if b:
        lines.append("print('" + _sq(b) + "', end='')")
    return _make_source("\n".join(lines) + "\n", raw)


def _frank_wrap(raw):
    a, b = _split_raw(raw)
    expr = 'putStr "' + D + '"'
    if b:
        expr = "let _ = " + expr + ' in putStr "' + _dq(b) + '"'
    if a:
        expr = 'let _ = putStr "' + _dq(a) + '" in ' + expr
    return _make_source(expr + "\n", raw)


def _lever_wrap(raw):
    a, b = _split_raw(raw)
    lines = []
    if a:
        lines.append('write("' + _dq(a) + '")')
    lines.append('write("' + D + '")')
    if b:
        lines.append('write("' + _dq(b) + '")')
    return _make_source("\n".join(lines) + "\n", raw)


def _maxscript_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []
    if a:
        stmts.append('format "%" "' + _dq(a) + '"')
    stmts.append('format "%" "' + D + '"')
    if b:
        stmts.append('format "%" "' + _dq(b) + '"')
    return _make_source("(" + "; ".join(stmts) + ")\n", raw)


def _elang_wrap(raw):
    a, b = _split_raw(raw)
    stmts = []
    if a:
        stmts.append('print("' + _dq(a) + '")')
    stmts.append('print("' + D + '")')
    if b:
        stmts.append('print("' + _dq(b) + '")')
    return _make_source("; ".join(stmts) + "\n", raw)


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    tag = "__TBL24__"
    while tag in t:
        tag += "_"
    body = t.replace(D, tag)
    code = (
        "std.out.puts("
        + json.dumps(body, ensure_ascii=True)
        + ".split("
        + json.dumps(tag, ensure_ascii=True)
        + ').join("'
        + D
        + '"));\n'
    )
    return _make_source(code, t)


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    tag = "__TBL24__"
    while tag in t:
        tag += "_"
    body = t.replace(D, tag)
    code = (
        "print("
        + json.dumps(body, ensure_ascii=True)
        + ".replace("
        + json.dumps(tag, ensure_ascii=True)
        + ', "'
        + D
        + '"), end="")\n'
    )
    return _make_source(code, t)


wrap = {
    "lustre65024": _lustre_wrap,
    "beta65024": _beta_wrap,
    "agora65024": _agora_wrap,
    "never65024": _never_wrap,
    "hedy65024": _hedy_wrap,
    "frank65024": _frank_wrap,
    "lever65024": _lever_wrap,
    "maxscript65024": _maxscript_wrap,
    "elang65024": _elang_wrap,
}

labels = {
    "lustre65024": ["Lustre", "Synchronous dataflow streams, pre, -> and clocked nodes / CPython WASI"],
    "beta65024": ["BETA", "Pattern-oriented OOP with enter/do/exit, inner and -> arrow / CPython WASI"],
    "agora65024": ["Agora", "Reflective prototype OOP with clone, mixin and message passing / CPython WASI"],
    "never65024": ["never", "Statically-typed functional language with closures and arrays / CPython WASI"],
    "hedy65024": ["Hedy", "Gradual educational language with is, repeat-times and functions / CPython WASI"],
    "frank65024": ["Frank", "Algebraic effect handlers with delimited continuation resumption / CPython WASI"],
    "lever65024": ["lever", "Dynamic indentation language with := binding, classes and multimethods / CPython WASI"],
    "maxscript65024": ["MAXScript", "Expression-oriented scripting with #() arrays, collect and structs / CPython WASI"],
    "elang65024": ["E", "Capability-secure OOP with immutable def, var and to-method objects / CPython WASI"],
}

refs = {
    "lustre65024": "en.wikipedia.org/wiki/Lustre_(programming_language)",
    "beta65024": "en.wikipedia.org/wiki/BETA_(programming_language)",
    "agora65024": "en.wikipedia.org/wiki/Agora_(programming_language)",
    "never65024": "github.com/never-lang/never",
    "hedy65024": "github.com/hedyorg/hedy",
    "frank65024": "github.com/frank-lang/frank",
    "lever65024": "github.com/cheery/lever",
    "maxscript65024": "pldb.io/concepts/maxscript.html",
    "elang65024": "en.wikipedia.org/wiki/E_(programming_language)",
}

tests = {
    "lustre65024": [
        (
            "node Integrator(a: int) returns (s: int);\nlet\n  s = a -> (pre(s) + a);\ntel.\nrun Integrator(a=[1, 2, 3, 4]);\n",
            "[1, 3, 6, 10]\n",
        ),
        (
            "node Edge(b: bool) returns (rising: bool);\nlet\n  rising = false -> (b and not pre(b));\ntel.\nrun Edge(b=[false, true, true, false, true]);\n",
            "[false, true, false, false, true]\n",
        ),
        (
            "node Clocked(x: int; c: bool) returns (y: int);\nlet\n  y = 0 -> current(x when c);\ntel.\nrun Clocked(x=[10, 20, 30, 40], c=[false, true, false, true]);\n",
            "[0, 20, 20, 40]\n",
        ),
    ],
    "beta65024": [
        (
            "(# Base: (# do 'A'->puttext; inner; 'C'->puttext #);\n   Sub: Base (# do 'B'->puttext #)\n   do &Sub #)\n",
            "ABC",
        ),
        (
            "(# Adder: (# a, b, res: @integer enter (a, b) do a + b -> res exit res #);\n   x: @integer\n   do (19, 23) -> Adder -> x; x -> putint #)\n",
            "42",
        ),
        (
            "(# s, i: @integer\n   do 0 -> s;\n   (for i: 5 repeat s + i -> s for);\n   s -> putint #)\n",
            "15",
        ),
    ],
    "agora65024": [
        (
            'var base := self mixin: [ var x := 10; method get [ x ] ];\nvar ext := base mixin: [ method get [ super get + 5 ] ];\ndisplay: (ext get)\n',
            "15",
        ),
        (
            'var acc := self mixin: [ var total := 0; method add: n [ total := total + n; total ] ];\nvar c := acc clone;\nc add: 4;\ndisplay: (c add: 8)\n',
            "12",
        ),
        (
            'var i := 1; var s := 0;\n[ i <= 4 ] whileTrue: [ s := s + i; i := i + 1 ];\ndisplay: s\n',
            "10",
        ),
    ],
    "never65024": [
        (
            'func make_adder(k: int) -> func(int) -> int {\n  func(x: int) -> int { x + k }\n}\nfunc main() -> int {\n  let add5 = make_adder(5);\n  print(add5(37));\n  0\n}\n',
            "42\n",
        ),
        (
            'func main() -> int {\n  let arr = [2, 4, 6, 8];\n  let s = 0;\n  let i = 0;\n  for (i = 0; i < length(arr); i = i + 1) { s = s + arr[i]; };\n  print(s);\n  0\n}\n',
            "20\n",
        ),
        (
            'func fib(n: int) -> int {\n  if (n <= 1) { n } else { fib(n - 1) + fib(n - 2) }\n}\nfunc main() -> int { print(fib(7)); 0 }\n',
            "13\n",
        ),
    ],
    "hedy65024": [
        (
            "name is 'Hedy'\nrepeat 3 times:\n  print 'Hi', name\n",
            "Hi Hedy\nHi Hedy\nHi Hedy\n",
        ),
        (
            "define square(n):\n  return n * n\ntotal is 0\nfor i in range(1, 5):\n  total is total + square(i)\nprint(total, end='')\n",
            "30",
        ),
        (
            "items is [10, 25, 40]\nif items at 1 > 20:\n  print('big', end='')\nelse:\n  print('small', end='')\n",
            "big",
        ),
    ],
    "frank65024": [
        (
            'interface Emit = emit : Int -> Unit;\nprog _ = let _ = emit! 10 in let _ = emit! 32 in 0;\nmain _ = handle prog () with { emit x -> k => x + k (); r -> r };\nmain ()\n',
            "42",
        ),
        (
            "data Nat = Z | S Nat;\nadd Z y = y;\nadd (S x) y = S (add x y);\ntoInt Z = 0;\ntoInt (S x) = 1 + toInt x;\ntoInt (add (S (S Z)) (S (S (S Z))))\n",
            "5",
        ),
        (
            'interface Ask = ask : Unit -> Int;\ncalc _ = let a = ask! () in let b = ask! () in a * b;\nhandle calc () with { ask _ -> k => k 7; r -> r }\n',
            "49",
        ),
    ],
    "lever65024": [
        (
            'mm := multimethod(1)\ndef int_fn(x):\n    return x * 2\ndef str_fn(x):\n    return x + "!"\nmm.impl(int, int_fn)\nmm.impl(str, str_fn)\nwrite(mm(21), ",", mm("ok"))\n',
            "42,ok!",
        ),
        (
            'class Box:\n    def init(self, v):\n        self.v := v\n    def add(self, d):\n        self.v += d\n        return self.v\nb := Box(10)\nwrite(b.add(5))\n',
            "15",
        ),
        (
            "s := 0\nfor i in range(1, 6):\n    if i % 2 == 1:\n        s += i\nwrite(s)\n",
            "9",
        ),
    ],
    "maxscript65024": [
        (
            'nums = #(1, 2, 3, 4)\nsq = for x in nums collect x * x\nformat "%" sq\n',
            "#(1, 4, 9, 16)",
        ),
        (
            'struct Point (x, y)\nfn dist2 p scale:1 = (p.x * p.x + p.y * p.y) * scale\npt = Point 3 4\nformat "%" (dist2 pt scale:2)\n',
            "50",
        ),
        (
            's = 0\nfor i = 1 to 4 do (s = s + case i of (1: 10; 2: 20; default: i))\nformat "%" s\n',
            "37",
        ),
    ],
    "elang65024": [
        (
            'var n := 0\ndef counter {\n  to inc(d) {\n    n := n + d\n    return n\n  }\n  to get() {\n    return n\n  }\n}\ncounter.inc(10)\ncounter.inc(32)\nprint(counter.get())\n',
            "42",
        ),
        (
            'def sumList(xs) {\n  var tot := 0\n  for x in xs {\n    tot := tot + x\n  }\n  return tot\n}\nprint(sumList([3, 5, 7, 9]))\n',
            "24",
        ),
        (
            'def fact(n) {\n  if (n <= 1) { 1 } else { n * fact(n - 1) }\n}\nprint(fact(6))\n',
            "720",
        ),
    ],
}

bad = {
    "lustre65024": "node Bad(a: int) returns (y: int); let y = pre(a); tel. run Bad(a=[1]);\n",
    "beta65024": "(# x: @integer do 1 -> UnknownPattern #)\n",
    "agora65024": "var x := 1; x missingMessage\n",
    "never65024": "func main() -> int { let a = [1, 2]; a[9] }\n",
    "hedy65024": "x is 1\n\tprint x\n",
    "frank65024": "f x = x; f x y = y; f 1\n",
    "lever65024": "x = 5\n",
    "maxscript65024": "a = #(1, 2); a[0]\n",
    "elang65024": "def x := 10\nx := 20\n",
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp65024a.py", k], tests[k], refs[k])
