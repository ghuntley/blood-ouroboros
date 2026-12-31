"""Wave 640 Lane 31 language definitions and Ouroboros wrappers (exp64031)."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c(s):
    s = (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return s


def _esc_fantom(s):
    return _esc_c(s).replace("$", "\\$")


def emit_fantom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "class Main {\n"
        "  static Void main() {\n"
        f'    Env.cur.out.print("{_esc_fantom(left)}" + Str<|{D}|> + "{_esc_fantom(right)}")\n'
        "  }\n"
        "}\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_beanshell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'System.out.print("{_esc_c(left)}" + "{D}" + "{_esc_c(right)}");\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_hare(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "use fmt;\n"
        "export fn main() void = {\n"
        f'\tfmt::print("{{}}{{}}{{}}", "{_esc_c(left)}", `{D}`, "{_esc_c(right)}")!;\n'
        "};\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_codeql(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'select "{_esc_c(left)}" + "{D}" + "{_esc_c(right)}"\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_wolfram(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'WriteString["stdout", "{_esc_c(left)}" <> "{D}" <> "{_esc_c(right)}"]\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_ucpp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "#include <iostream>\n"
        "_Task Main {\n"
        "public:\n"
        "  void main() {\n"
        f'    std::cout << "{_esc_c(left)}" << R"LIT({D})LIT" << "{_esc_c(right)}";\n'
        "  }\n"
        "};\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def emit_bio(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(write-raw (str-concat "{_esc_c(left)}" "{D}" "{_esc_c(right)}"))\n'
    res = Source(code)
    res.raw = raw
    return res


def emit_clash(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "module Main where\n"
        "import Clash.Prelude\n"
        "main :: IO ()\n"
        f'main = putStr ("{_esc_c(left)}" ++ "{D}" ++ "{_esc_c(right)}")\n'
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "fantom64031": emit_fantom,
    "beanshell64031": emit_beanshell,
    "hare64031": emit_hare,
    "codeql64031": emit_codeql,
    "wolfram64031": emit_wolfram,
    "ucpp64031": emit_ucpp,
    "bio64031": emit_bio,
    "clash64031": emit_clash,
}


def dyn(d, k):
    return d


def _split_marker(t):
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    tok = "__EXP64031_SLOT__"
    while tok in a or tok in b:
        tok = "_" + tok + "_"
    return a, b, tok


def py_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        "import sys\n"
        f'd = "{D}"\n'
        f"sys.stdout.write({json.dumps(a + tok + b)}.replace({json.dumps(tok)}, d))\n"
    )


def js_wrap(t):
    a, b, tok = _split_marker(t)
    return (
        f'var d = "{D}";\n'
        f"std.out.puts({json.dumps(a + tok + b)}.split({json.dumps(tok)}).join(d));\n"
    )


labels = {
    "fantom64031": [
        "Fantom",
        "Fantom JVM/JS OOP language: Str<|...|> DSL, $ interpolation, safe nav ?., Elvis ?:, closures / CPython WASI",
    ],
    "beanshell64031": [
        "BeanShell",
        "BeanShell dynamic Java scripting: scripted `this` objects, loose/Java types, eval(), loops / CPython WASI",
    ],
    "hare64031": [
        "Hare",
        "Hare systems language: tagged unions, match, !/? propagation, raw `` strings, fmt::print / CPython WASI",
    ],
    "codeql64031": [
        "CodeQL",
        "CodeQL object-oriented Datalog: class extends, predicates, from..where..select, aggregates / CPython WASI",
    ],
    "wolfram64031": [
        "Wolfram Language (Mathematica)",
        "Wolfram symbolic term-rewriting language: := patterns, /. rules, #/& pure fns, Map/Fold / CPython WASI",
    ],
    "ucpp64031": [
        "\u039cC++",
        "uC++ concurrent C++ extension: _Coroutine suspend/resume, _Task, _Accept, R\"LIT(...)LIT\" / CPython WASI",
    ],
    "bio64031": [
        "Bio",
        "Bio Lisp dialect (cryptocode/bio): lexical closures, type/accessors, higher-order list ops / CPython WASI",
    ],
    "clash64031": [
        "clash",
        "Clash functional HDL in Haskell: Signal, mealy, register, simulate, pattern equations / CPython WASI",
    ],
}

refs = {
    "fantom64031": "https://en.wikipedia.org/wiki/Fantom_(programming_language)",
    "beanshell64031": "https://en.wikipedia.org/wiki/BeanShell",
    "hare64031": "https://harelang.org/documentation/",
    "codeql64031": "https://codeql.github.com/docs/ql-language-reference/",
    "wolfram64031": "https://en.wikipedia.org/wiki/Wolfram_Language",
    "ucpp64031": "https://pldb.io/concepts/micro-cpp.html",
    "bio64031": "https://github.com/cryptocode/bio",
    "clash64031": "https://clash-lang.org/",
}

tests = {
    "fantom64031": [
        (
            "class Acc {\n"
            "  Int sum := 0\n"
            "  Void addAll(Int[] xs) { xs.each |x| { sum += x } }\n"
            "}\n"
            "class Main {\n"
            "  static Void main() {\n"
            "    a := Acc { sum = 10 }\n"
            "    a.addAll((1..4).findAll |x| { return x % 2 == 0 })\n"
            "    Str? s := null\n"
            '    Env.cur.out.print("${s?.size ?: a.sum}")\n'
            "  }\n"
            "}\n",
            "16",
        ),
        (
            "class Main {\n"
            "  static Void main() {\n"
            "    xs := [2, 3, 5].map |x| { return x * x }\n"
            '    Env.cur.out.print(xs.join("-"))\n'
            "  }\n"
            "}\n",
            "4-9-25",
        ),
        (
            "class Main {\n"
            "  static Void main() {\n"
            "    total := [10, 20, 30].reduce(0) |acc, v| { return acc + v }\n"
            '    Env.cur.out.print("sum=$total\\n")\n'
            "  }\n"
            "}\n",
            "sum=60\n",
        ),
    ],
    "beanshell64031": [
        (
            "makeCounter(int start) {\n"
            "  int c = start;\n"
            "  int next() { c += 2; return c; }\n"
            "  return this;\n"
            "}\n"
            "cnt = makeCounter(10);\n"
            'System.out.print(cnt.next() + ":" + cnt.next());\n',
            "12:14",
        ),
        (
            "int sum = 0;\n"
            "for (int i = 1; i <= 5; i++) { sum += i; }\n"
            'eval("sum = sum * 3;");\n'
            "System.out.print(sum);\n",
            "45",
        ),
        (
            "xs = new ArrayList();\n"
            "xs.add(4); xs.add(7); xs.add(9);\n"
            "int total = 0;\n"
            "for (x : xs) { total += (x > 5 ? x : 0); }\n"
            'System.out.print("total=" + total);\n',
            "total=16",
        ),
    ],
    "hare64031": [
        (
            "use fmt;\n"
            "type Value = (int | str);\n"
            "export fn main() void = {\n"
            "\tlet v: Value = 21;\n"
            "\tmatch (v) {\n"
            "\tcase let n: int =>\n"
            '\t\tfmt::print("int:{}", n * 2)!;\n'
            "\tcase let s: str =>\n"
            '\t\tfmt::print("str:{}", s)!;\n'
            "\t};\n"
            "};\n",
            "int:42",
        ),
        (
            "use fmt;\n"
            "fn step(x: int) (int | !void) = {\n"
            "\tif (x < 0) { return err!; };\n"
            "\treturn x + 10;\n"
            "};\n"
            "export fn main() void = {\n"
            "\tlet a: int = step(5)!;\n"
            '\tfmt::print("{}", a)!;\n'
            "};\n",
            "15",
        ),
        (
            "use fmt;\n"
            "export fn main() void = {\n"
            "\tlet arr: []int = [3, 5, 7];\n"
            "\tlet acc: int = 0;\n"
            "\tfor (let i = 0z; i < len(arr); i += 1z) {\n"
            "\t\tacc += arr[i];\n"
            "\t};\n"
            '\tfmt::print("sum={}", acc)!;\n'
            "};\n",
            "sum=15",
        ),
    ],
    "codeql64031": [
        (
            "class SmallInt extends int {\n"
            "  SmallInt() { this in [1..6] }\n"
            "  int sq() { result = this * this }\n"
            "}\n"
            "from SmallInt x\n"
            "where x % 2 = 0\n"
            "select x, x.sq()\n"
            "order by x asc\n",
            "2, 4\n4, 16\n6, 36",
        ),
        (
            "predicate isDiv3(int n) { n % 3 = 0 }\n"
            'select concat(int x | x in [1..9] and isDiv3(x) | x.toString(), "-")\n',
            "3-6-9",
        ),
        (
            "select sum(int x | x in [1..5] and x >= 3 | x * 10)\n",
            "120",
        ),
    ],
    "wolfram64031": [
        (
            "fib[0] := 0;\n"
            "fib[1] := 1;\n"
            "fib[n_] := fib[n - 1] + fib[n - 2];\n"
            'WriteString["stdout", ToString[fib[7]]]\n',
            "13",
        ),
        (
            "vals = Map[#^2 &, Select[Range[6], EvenQ]];\n"
            'WriteString["stdout", StringRiffle[vals, ","]]\n',
            "4,16,36",
        ),
        (
            "res = Fold[#1 * #2 &, 1, Range[5]] /. {120 -> 999};\n"
            'WriteString["stdout", "v=" <> ToString[res]]\n',
            "v=999",
        ),
    ],
    "ucpp64031": [
        (
            "#include <iostream>\n"
            "_Coroutine Fib {\n"
            "  int a;\n"
            "  int b;\n"
            "  int cur;\n"
            "  void main() {\n"
            "    a = 0; b = 1;\n"
            "    while (true) {\n"
            "      cur = a;\n"
            "      suspend;\n"
            "      int nxt = a + b; a = b; b = nxt;\n"
            "    }\n"
            "  }\n"
            "public:\n"
            "  int next() { resume(); return cur; }\n"
            "};\n"
            "_Task Main {\n"
            "public:\n"
            "  void main() {\n"
            "    Fib f();\n"
            "    int s = 0;\n"
            "    for (int i = 0; i < 6; i++) { s += f.next(); }\n"
            '    std::cout << "fib6=" << s;\n'
            "  }\n"
            "};\n",
            "fib6=12",
        ),
        (
            "#include <iostream>\n"
            "_Coroutine Counter {\n"
            "  int v;\n"
            "  void main() {\n"
            "    while (true) { v += 3; suspend; }\n"
            "  }\n"
            "public:\n"
            "  Counter(int init) : v(init) {}\n"
            "  int step() { resume(); return v; }\n"
            "};\n"
            "_Task Main {\n"
            "public:\n"
            "  void main() {\n"
            "    Counter c(10);\n"
            '    std::cout << c.step() << ":" << c.step();\n'
            "  }\n"
            "};\n",
            "13:16",
        ),
        (
            "#include <iostream>\n"
            "_Task Main {\n"
            "  int compute(int n) {\n"
            "    int r = 1;\n"
            "    for (int i = 2; i <= n; i++) { r = r * i; }\n"
            "    return r;\n"
            "  }\n"
            "public:\n"
            "  void main() {\n"
            "    _Accept(compute);\n"
            '    std::cout << R"LIT(5!=)LIT" << compute(5);\n'
            "  }\n"
            "};\n",
            "5!=120",
        ),
    ],
    "bio64031": [
        (
            "(define (fact n)\n"
            "  (if (<= n 1) 1 (* n (fact (- n 1)))))\n"
            "(write-raw (str-concat (fact 5) \":\" (fact 3)))\n",
            "120:6",
        ),
        (
            "(type Point (x y))\n"
            "(define p (Point 3 4))\n"
            "(define sq (lambda (z) (* z z)))\n"
            "(write-raw (+ (sq (Point-x p)) (sq (Point-y p))))\n",
            "25",
        ),
        (
            "(define xs (filter (lambda (x) (= (mod x 2) 0)) (list 1 2 3 4 5 6)))\n"
            "(write-raw (fold (lambda (a b) (+ a b)) 0 (map (lambda (x) (* x 10)) xs)))\n",
            "120",
        ),
    ],
    "clash64031": [
        (
            "module Main where\n"
            "import Clash.Prelude\n"
            "step acc x = (acc + x, acc + x)\n"
            "topEntity = mealy step 0\n"
            "main :: IO ()\n"
            "main = putStr (show (simulate @System topEntity [1, 2, 3, 4]))\n",
            "[1,3,6,10]",
        ),
        (
            "module Main where\n"
            "import Clash.Prelude\n"
            "fact 0 = 1\n"
            "fact n = n * fact (n - 1)\n"
            "main :: IO ()\n"
            'main = putStr ("6!=" ++ show (fact 6))\n',
            "6!=720",
        ),
        (
            "module Main where\n"
            "import Clash.Prelude\n"
            "topEntity xs = register 99 xs\n"
            "main :: IO ()\n"
            "main = putStr (show (simulate @System topEntity [10, 20, 30]))\n",
            "[99,10,20]",
        ),
    ],
}

bad = {
    "fantom64031": 'class Main { static Void main() { Env.cur.out.print("unterminated',
    "beanshell64031": "int x = 1 + ; System.out.print(x);",
    "hare64031": 'use fmt; export fn main() void = { let x: int = missing_id; fmt::print("{}", x)!; };',
    "codeql64031": "from int x where x > 0 select",
    "wolfram64031": 'WriteString["stdout", 1 + * 2]',
    "ucpp64031": "#include <iostream>\n_Task Main { public: void main() { std::cout << missing_sym; } };\n",
    "bio64031": "(define (broken x) (+ x",
    "clash64031": 'module Main where\nmain = putStr (1 ++ "bad")\n',
}


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp64031a.py", k], tests[k], refs[k])
