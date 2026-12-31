import json
import re

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code: str, raw: str) -> Source:
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "must be pure ASCII"
    return t


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\0": "\\x00",
})


def _c_str(s: str) -> str:
    out = []
    for seg in re.findall(r"[^\x00-\x08\x0b\x0c\x0e-\x1f\x7f]+|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", s):
        o = ord(seg[0])
        if len(seg) == 1 and (o < 32 or o == 127) and seg not in "\n\r\t":
            out.append(f"\\x{o:02x}")
        else:
            out.append(seg.translate(_C_TRANS))
    return '"' + "".join(out) + '"'


def emit_elm(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'module Main exposing (main)\nmain = text ({_c_str(left)} ++ "{D}" ++ {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_asym(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'write({_c_str(left)}, "{D}", {_c_str(right)}, suffix=none);\n'
    return _make_source(code, raw)


def emit_qore(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'%new-style\nprint({_c_str(left)} + "{D}" + {_c_str(right)});\n'
    return _make_source(code, raw)


def emit_frege(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'module Main where\nmain _ = putStr ({_c_str(left)} ++ "{D}" ++ {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_yara(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        'import "console"\n'
        "private rule Emit {\n"
        f'  condition: console.log({_c_str(left)} + "{D}" + {_c_str(right)})\n'
        "}\n"
    )
    return _make_source(code, raw)


def emit_chrysalisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(prin {_c_str(left)} "{D}" {_c_str(right)})\n'
    return _make_source(code, raw)


def emit_erg(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'stdout.write! {_c_str(left)} + "{D}" + {_c_str(right)}\n'
    return _make_source(code, raw)


def emit_abcassem(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        ".start MAIN\n"
        "MAIN:\n"
        f"  print_str {_c_str(left)}\n"
        f'  print_str "{D}"\n'
        f"  print_str {_c_str(right)}\n"
        "  halt\n"
    )
    return _make_source(code, raw)


def dyn(d: str, k: str = "") -> str:
    return d


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "let s = " + json.dumps(a + mark + b) + ";\n"
        + "const p = s.indexOf(" + json.dumps(mark) + ");\n"
        + "std.out.puts(s.slice(0, p) + d + s.slice(p + " + str(len(mark)) + "));\n"
    )


SPECS = {
    "elm64029": (
        "Elm",
        "Pure functional ML-family language (module, type, case..of, let..in, |>, List.map/filter/foldl, records) / QuickJS WASI",
        "https://en.wikipedia.org/wiki/Elm_(programming_language)",
        emit_elm,
        [
            (
                "module Main exposing (main)\n"
                "type Msg = Inc Int | Reset\n"
                "step m acc =\n"
                "  case m of\n"
                "    Inc n -> acc + n\n"
                "    Reset -> 0\n"
                "total =\n"
                "  List.range 1 5\n"
                "    |> List.filter (\\x -> x > 1)\n"
                "    |> List.map (\\x -> x * 2)\n"
                "    |> List.foldl (+) 0\n"
                "main = text (String.fromInt (step (Inc 10) total) ++ \"\\n\")\n",
                "38\n",
            ),
            (
                "module Main exposing (main)\n"
                "rec = { x = 3, y = 4 }\n"
                "rec2 = { rec | x = 10 }\n"
                "main = text (String.fromInt (rec2.x * rec2.y) ++ \"\\n\")\n",
                "40\n",
            ),
            (
                "module Main exposing (main)\n"
                "sumList xs =\n"
                "  case xs of\n"
                "    [] -> 0\n"
                "    h :: t -> h + sumList t\n"
                "main = text (String.fromInt (sumList [4, 5, 6]))\n",
                "15",
            ),
        ],
        [
            "module Main exposing (main)\nmain = text missingVar\n",
            "module Main exposing (main)\nx = 1\n",
        ],
    ),
    "asym64029": (
        "Asymptote",
        "C++-syntax 2D/3D vector graphics descriptive language (pair, path, --, cycle, length, write) / QuickJS WASI",
        "https://rosettacode.org/wiki/Category:Asymptote",
        emit_asym,
        [
            (
                "pair a = (0, 0);\n"
                "pair b = (3, 0);\n"
                "pair c = (3, 4);\n"
                "path tri = a--b--c--cycle;\n"
                "write(\"PERIM=\", round(length(tri)));\n",
                "PERIM=12\n",
            ),
            (
                "int fact(int n) {\n"
                "  if (n <= 1) return 1;\n"
                "  return n * fact(n - 1);\n"
                "}\n"
                "int[] xs = {1, 2, 3};\n"
                "xs.push(4);\n"
                "write(fact(xs.length));\n",
                "24\n",
            ),
            (
                "real acc = 0;\n"
                "for (int i = 1; i <= 5; i++) acc += i;\n"
                "write(acc, suffix=none);\n",
                "15",
            ),
        ],
        [
            "write(unknownVar);\n",
            "int x = 1 / 0;\n",
        ],
    ),
    "qore64029": (
        "Qore",
        "Dynamically-typed procedural/OO scripting language (%new-style, our, my, sub, class, hash, list, on_exit, printf) / QuickJS WASI",
        "https://pldb.io/concepts/qore.html",
        emit_qore,
        [
            (
                "%new-style\n"
                "class Box {\n"
                "  int val;\n"
                "  constructor(int v) { val = v; }\n"
                "  int get() { return val * 2; }\n"
                "}\n"
                "Box b = new Box(21);\n"
                "hash h = (\"k\": b.get(), \"tag\": \"ok\");\n"
                "printf(\"%s=%d\\n\", h.tag, h.k);\n",
                "ok=42\n",
            ),
            (
                "%new-style\n"
                "list xs = (10, 20);\n"
                "push xs, 30;\n"
                "int s = 0;\n"
                "foreach my int x in (xs) s += x;\n"
                "on_exit printf(\"DONE=%d\\n\", s);\n",
                "DONE=60\n",
            ),
            (
                "%new-style\n"
                "sub add2(int a, int b) { return a + b; }\n"
                "print(sprintf(\"%d\", add2(19, 23)));\n",
                "42",
            ),
        ],
        [
            "%new-style\nprint(missingVar);\n",
            "%new-style\nsub f(int a) { return a; }\nprint(f(1, 2));\n",
        ],
    ),
    "frege64029": (
        "Frege",
        "Pure lazy functional JVM Haskell-dialect (module..where, data, pattern equations, guards, list comprehensions) / QuickJS WASI",
        "https://github.com/frege/frege",
        emit_frege,
        [
            (
                "module Main where\n"
                "fib 0 = 0\n"
                "fib 1 = 1\n"
                "fib n | n > 1 = fib (n - 1) + fib (n - 2)\n"
                "      | otherwise = 0\n"
                "main _ = println (fib 7)\n",
                "13\n",
            ),
            (
                "module Main where\n"
                "evens = [x * 2 | x <- [1..5], x > 2]\n"
                "main _ = println (sum evens)\n",
                "24\n",
            ),
            (
                "module Main where\n"
                "data Tree = Leaf Int | Node Tree Tree\n"
                "tsum (Leaf n) = n\n"
                "tsum (Node l r) = tsum l + tsum r\n"
                "main _ = putStr (show (tsum (Node (Leaf 15) (Leaf 27))))\n",
                "42",
            ),
        ],
        [
            "module Main where\nmain _ = println missingName\n",
            "module Main where\nx = 42\n",
        ],
    ),
    "yara64029": (
        "YARA",
        "Declarative pattern-matching & rule language (import console, rule, strings hex/regex/nocase, condition) / QuickJS WASI",
        "https://github.com/VirusTotal/yara",
        emit_yara,
        [
            (
                'scan "MZ_hello_KEY42_KEY99"\n'
                "rule SuspiciousHeader {\n"
                "  strings:\n"
                '    $mz = { 4D 5A }\n'
                '    $lit = "HELLO" nocase\n'
                "    $re = /KEY\\d+/\n"
                "  condition:\n"
                "    $mz and $lit and #re == 2 and @mz == 0\n"
                "}\n"
                "rule UnmatchedRule {\n"
                "  strings:\n"
                '    $x = "ABSENT"\n'
                "  condition:\n"
                "    $x\n"
                "}\n",
                "SuspiciousHeader\n",
            ),
            (
                'import "console"\n'
                'scan "ABCD1234"\n'
                "private rule Report {\n"
                "  strings:\n"
                '    $n = /\\d+/\n'
                "  condition:\n"
                '    $n and console.log("LEN=", filesize, " OFF=", @n[1], "\n")\n'
                "}\n",
                "LEN=8 OFF=4\n",
            ),
            (
                'scan "alpha beta"\n'
                "rule BothWords {\n"
                "  strings:\n"
                '    $a = "alpha"\n'
                '    $b = "beta"\n'
                "  condition:\n"
                "    all of them\n"
                "}\n",
                "BothWords\n",
            ),
        ],
        [
            "rule Bad {\n  strings:\n    $a = \"x\"\n  condition:\n    $missing\n}\n",
            "rule BadSyntax {\n  strings:\n    $a = { 4D Z }\n  condition:\n    $a\n}\n",
        ],
    ),
    "chrysalisp64029": (
        "chrysaLisp",
        "Chris Hinsley 64-bit vector Lisp (defq, bind, defun, each, times, cat, slice, {brace strings}, prin/print) / QuickJS WASI",
        "https://github.com/vygr/ChrysaLisp",
        emit_chrysalisp,
        [
            (
                "(defq acc 0 items (list 3 5 7 9))\n"
                "(each (lambda (x idx) (setq acc (+ acc (* x (+ idx 1))))) items)\n"
                "(print {SUM=} acc)\n",
                "SUM=70\n",
            ),
            (
                "(defun fact (n)\n"
                "  (if (<= n 1) 1 (* n (fact (- n 1)))))\n"
                "(bind '(a b) (list (fact 5) (cat \"ok\" \"!\")))\n"
                "(print a \":\" b)\n",
                "120:ok!\n",
            ),
            (
                "(defq s \"abcdef\")\n"
                "(prin (slice s 2 5))\n",
                "cde",
            ),
        ],
        [
            "(print unknownSym)",
            "(/ 10 0)",
        ],
    ),
    "erg64029": (
        "erg",
        "Statically-typed Python-compatible language (immutable =, mutable :=, ranges ../..<, for!, match ->, print!) / QuickJS WASI",
        "https://github.com/erg-lang/erg",
        emit_erg,
        [
            (
                "total := 0\n"
                "for! 1..5, i =>\n"
                "    total := total + i * 2\n"
                "print! total\n",
                "30\n",
            ),
            (
                "classify(x) = match x:\n"
                "    0 -> \"zero\"\n"
                "    _: 1..9 -> \"single\"\n"
                "    _ -> \"multi\"\n"
                "print! classify(5), classify(42)\n",
                "single multi\n",
            ),
            (
                "xs = (1..<5).map(x => x * 10)\n"
                "stdout.write! str(xs[2])\n",
                "30",
            ),
        ],
        [
            "x = 1\nx = 2\n",
            "print! undefinedVar\n",
        ],
    ),
    "abcassem64029": (
        "ABC-assembler",
        "Concurrent Clean 3-stack (A/B/C) graph-rewriting bytecode (pushI, buildI, pushI_a, addI, jsr, rtn, print_str) / QuickJS WASI",
        "https://tio.run/#abc-assembler",
        emit_abcassem,
        [
            (
                ".comp 920 00011101\n"
                ".start MAIN\n"
                "SQUARE:\n"
                ".d 0 1 i\n"
                "  push_b 0\n"
                "  mulI\n"
                "  rtn\n"
                "MAIN:\n"
                "  pushI 7\n"
                "  jsr SQUARE\n"
                "  print_str \"SQ=\"\n"
                "  print_int\n"
                "  print_str \"\\n\"\n"
                "  halt\n",
                "SQ=49\n",
            ),
            (
                "  buildI 12\n"
                "  buildI 30\n"
                "  pushI_a 1\n"
                "  pushI_a 0\n"
                "  pop_a 2\n"
                "  addI\n"
                "  print_int\n"
                "  print_str \"\\n\"\n"
                "  halt\n",
                "42\n",
            ),
            (
                "  pushI 10\n"
                "  pushI 10\n"
                "  eqI\n"
                "  jmp_false NO\n"
                "  print_str \"EQ\"\n"
                "  halt\n"
                "NO:\n"
                "  print_str \"NEQ\"\n"
                "  halt\n",
                "EQ",
            ),
        ],
        [
            "  BOGUS 1\n  halt\n",
            "  jsr MISSING\n  halt\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp64029a_{k}.js"], tests, ref)
