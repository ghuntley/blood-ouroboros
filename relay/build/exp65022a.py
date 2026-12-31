import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(code, raw):
    t = Source(code)
    t.raw = raw
    assert t.count(D) == 1, "emit must contain __INSERT_TABLE__ exactly once"
    assert t.isascii(), "emit output must be pure ASCII"
    return t


_C_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\0": "\\0",
})


def _dq_str(s):
    return '"' + s.translate(_C_TRANS) + '"'


def emit_neut(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        "define main() -> unit {\n"
        f"  let _ = print({_dq_str(a)});\n"
        f'  let _ = print("{D}");\n'
        f"  print({_dq_str(b)})\n"
        "}\n"
    )
    return _make_source(code, raw)


def emit_hazel(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        f"let _ = print({_dq_str(a)}) in\n"
        f'let _ = print("{D}") in\n'
        f"print({_dq_str(b)})\n"
    )
    return _make_source(code, raw)


def emit_edh(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        f"console.print({_dq_str(a)})\n"
        f'console.print("{D}")\n'
        f"console.print({_dq_str(b)})\n"
    )
    return _make_source(code, raw)


def emit_tablam(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'prn({_dq_str(a)}, "{D}", {_dq_str(b)})\n'
    return _make_source(code, raw)


def emit_autolisp(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'(princ {_dq_str(a)})\n(princ "{D}")\n(princ {_dq_str(b)})\n'
    return _make_source(code, raw)


def emit_espol(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'BEGIN\n  WRITE({_dq_str(a)}, "{D}", {_dq_str(b)});\nEND\n'
    return _make_source(code, raw)


def emit_small(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'BEGIN\n  OUT({_dq_str(a)}, "{D}", {_dq_str(b)});\nEND\n'
    return _make_source(code, raw)


def emit_advpl(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        "User Function Emit()\n"
        f'  ConOut({_dq_str(a)}, "{D}", {_dq_str(b)})\n'
        "Return\n"
    )
    return _make_source(code, raw)


wrap = {
    "neut65022": emit_neut,
    "hazel65022": emit_hazel,
    "edh65022": emit_edh,
    "tablam65022": emit_tablam,
    "autolisp65022": emit_autolisp,
    "espol65022": emit_espol,
    "small65022": emit_small,
    "advpl65022": emit_advpl,
}


def js_wrap(t):
    assert t.count(D) == 1
    tag = "__SLOT__"
    while tag in t:
        tag += "_"
    a, b = t.split(D)
    return (
        f"const d='{D}';"
        f"std.out.puts(({json.dumps(a)}+{json.dumps(tag)}+{json.dumps(b)})"
        f".split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    tag = "__SLOT__"
    while tag in t:
        tag += "_"
    body = repr(t.replace(D, tag))
    return f"d='{D}'\nprint({body}.replace({repr(tag)},d),end='')\n"


labels = {
    "neut65022": ["Neut", "Static-memory functional language with ADTs and pattern matching / QuickJS-NG"],
    "hazel65022": ["Hazel", "Live functional programming language with typed holes / QuickJS-NG"],
    "edh65022": ["Đ", "Edh event-driven Haskell-inspired dynamic language with generators / QuickJS-NG"],
    "tablam65022": ["tablam", "TablaM relational table and pipeline query language / QuickJS-NG"],
    "autolisp65022": ["AutoLISP", "AutoCAD Lisp dialect with scoped locals and list/string ops / QuickJS-NG"],
    "espol65022": ["ESPOL", "Burroughs B5000/B6700 Executive Systems Problem Oriented Language / QuickJS-NG"],
    "small65022": ["SMALL", "Nevil Brownlee Small Machine Algol Like Language / QuickJS-NG"],
    "advpl65022": ["AdvPL", "TOTVS Advanced Protheus Language with User/Static functions / QuickJS-NG"],
}


tests = {
    "neut65022": [
        (
            "data Nat { Zero, Succ(Nat) }\n"
            "define to-int(n: Nat) -> int {\n"
            "  match n {\n"
            "    case Zero => 0,\n"
            "    case Succ(m) => 1 + to-int(m)\n"
            "  }\n"
            "}\n"
            "define main() -> unit {\n"
            "  let three = Succ(Succ(Succ(Zero)));\n"
            "  println(int-to-string(to-int(three) * 14))\n"
            "}\n",
            "42\n",
        ),
        (
            "define fact(n: int) -> int {\n"
            "  if n <= 1 { 1 } else { n * fact(n - 1) }\n"
            "}\n"
            "define main() -> unit {\n"
            "  print(int-to-string(fact(5)))\n"
            "}\n",
            "120",
        ),
        (
            "define main() -> unit {\n"
            "  let add = fn(a: int) { fn(b: int) { a + b } };\n"
            "  let (x, y) = (10, 21);\n"
            '  print("sum=" ++ int-to-string(add(x)(y)))\n'
            "}\n",
            "sum=31",
        ),
        (
            emit_neut('N1\n"__INSERT_TABLE__"\\N2\n').replace(D, "a9X"),
            'N1\n"a9X"\\N2\n',
        ),
    ],
    "hazel65022": [
        (
            "let incomplete = ? in\n"
            "let pair = (6 * 7, ?(10 + 5)) in\n"
            "pair\n",
            "(42, ?(15))",
        ),
        (
            "type Tree = Leaf(Int) | Node(Tree) in\n"
            "let rec = fun f x -> if x <= 1 then 1 else x * f f (x - 1) in\n"
            "rec rec 5\n",
            "120",
        ),
        (
            "let xs = 1 :: 2 :: [3] in\n"
            "case xs\n"
            "| [] => 0\n"
            "| h :: t => h + 10\n"
            "end\n",
            "11",
        ),
        (
            emit_hazel('H1\n"__INSERT_TABLE__"\\H2\n').replace(D, "f0X"),
            'H1\n"f0X"\\H2\n',
        ),
    ],
    "edh65022": [
        (
            "generator evens(n) {\n"
            "  i = 1\n"
            "  while i <= n do {\n"
            "    if i % 2 == 0 then yield i\n"
            "    i = i + 1\n"
            "  }\n"
            "}\n"
            "let acc = 0\n"
            "for x from evens(8) do {\n"
            "  acc = acc + x\n"
            "}\n"
            "console.println(acc)\n",
            "20\n",
        ),
        (
            "method greet(who, n) {\n"
            "  return \"hi \" ++ who ++ \"#\" ++ str(n)\n"
            "}\n"
            "console.print(greet(\"edh\", 42))\n",
            "hi edh#42",
        ),
        (
            "method fib(n) {\n"
            "  if n <= 1 then return n else return fib(n - 1) + fib(n - 2)\n"
            "}\n"
            "console.print(str(fib(7)))\n",
            "13",
        ),
        (
            emit_edh('D1\n"__INSERT_TABLE__"\\D2\n').replace(D, "cafeX"),
            'D1\n"cafeX"\\D2\n',
        ),
    ],
    "tablam65022": [
        (
            "let city = table[name:Str, country:Str, population:Int](\n"
            '  "Tokyo", "JP", 13_960_000,\n'
            '  "Smallville", "US", 45_000,\n'
            '  "Osaka", "JP", 2_750_000\n'
            ")\n"
            "let q = city ?where .population > 100_000 ?sort .population ?select .name, .country\n"
            "println(q)\n",
            "Osaka,JP\nTokyo,JP\n",
        ),
        (
            "let pts = table[x:Int, y:Int]((3, 9), (1, 4), (2, 7))\n"
            "let top = pts ?sort .x ?take 2 ?select .y\n"
            "prn(top)\n",
            "4\n7",
        ),
        (
            "fn sq(n) = n * n\n"
            "let t = table[v:Int](2, 3, 4)\n"
            "prn(t ?where sq(.v) > 5 ?count)\n",
            "2",
        ),
        (
            emit_tablam('T1\n"__INSERT_TABLE__"\\T2\n').replace(D, "b7X"),
            'T1\n"b7X"\\T2\n',
        ),
    ],
    "autolisp65022": [
        (
            "(defun sumsq (n / acc i)\n"
            "  (setq acc 0 i 1)\n"
            "  (repeat n\n"
            "    (setq acc (+ acc (* i i)) i (1+ i))\n"
            "  )\n"
            "  acc\n"
            ")\n"
            "(princ (itoa (sumsq 4)))\n"
            "(terpri)\n",
            "30\n",
        ),
        (
            '(setq xs \'(2 3 4))\n'
            "(princ (apply '+ (mapcar (lambda (x) (* x x)) xs)))\n",
            "29",
        ),
        (
            '(princ (strcat (substr "abcdef" 2 3) "-" (itoa (strlen "hello"))))\n',
            "bcd-5",
        ),
        (
            emit_autolisp('L1\n"__INSERT_TABLE__"\\L2\n').replace(D, "0dX"),
            'L1\n"0dX"\\L2\n',
        ),
    ],
    "espol65022": [
        (
            "DEFINE LIM = 4 #\n"
            "BEGIN\n"
            "  INTEGER I, SUM;\n"
            "  INTEGER ARRAY A[1:4];\n"
            "  SUM <- 0;\n"
            "  FOR I <- 1 STEP 1 UNTIL LIM DO\n"
            "  BEGIN\n"
            "    A[I] <- I * I;\n"
            "    SUM <- SUM + A[I];\n"
            "  END;\n"
            '  PRINT("sum=", SUM);\n'
            "END.\n",
            "sum=30\n",
        ),
        (
            "BEGIN\n"
            "  INTEGER PROCEDURE FACT(N);\n"
            "    INTEGER N;\n"
            "    IF N LEQ 1 THEN FACT <- 1 ELSE FACT <- N * FACT(N - 1);\n"
            "  WRITE(FACT(6));\n"
            "END.\n",
            "720",
        ),
        (
            "DEFINE SCALE = 7 #\n"
            "BEGIN\n"
            "  INTEGER X;\n"
            "  X <- 6;\n"
            "  WRITE(X * SCALE);\n"
            "END\n",
            "42",
        ),
        (
            emit_espol('E1\n"__INSERT_TABLE__"\\E2\n').replace(D, "e1X"),
            'E1\n"e1X"\\E2\n',
        ),
    ],
    "small65022": [
        (
            "BEGIN\n"
            "  INTEGER I, S;\n"
            "  S := 0;\n"
            "  FOR I := 1 TO 5 DO S := S + I;\n"
            "  OUT(\"S=\", S);\n"
            "  OUTNL;\n"
            "END\n",
            "S=15\n",
        ),
        (
            "BEGIN\n"
            "  INTEGER FUNCTION FIB(INTEGER N);\n"
            "  BEGIN\n"
            "    IF N <= 1 THEN RETURN N ELSE RETURN FIB(N - 1) + FIB(N - 2);\n"
            "  END;\n"
            "  OUT(FIB(8));\n"
            "END\n",
            "21",
        ),
        (
            "BEGIN\n"
            "  INTEGER N;\n"
            "  N := 3;\n"
            "  REPEAT\n"
            "    OUTCH(64 + N);\n"
            "    N := N - 1;\n"
            "  UNTIL N = 0;\n"
            "END\n",
            "CBA",
        ),
        (
            emit_small('S1\n"__INSERT_TABLE__"\\S2\n').replace(D, "5aX"),
            'S1\n"5aX"\\S2\n',
        ),
    ],
    "advpl65022": [
        (
            "User Function Main()\n"
            "  Local nSum := 0, nI := 0\n"
            "  For nI := 1 To 5 Step 2\n"
            "    nSum += nI\n"
            "  Next\n"
            '  ConOut("sum=" + cValToChar(nSum) + "\\n")\n'
            "Return\n",
            "sum=9\n",
        ),
        (
            "User Function Calc()\n"
            "  Local aVals := {10, 20, 12}\n"
            "  aAdd(aVals, 0)\n"
            "  ConOut(StrZero(Total(aVals), 4))\n"
            "Return\n"
            "Static Function Total(aArr)\n"
            "  Local nAcc := 0, nK := 1\n"
            "  While nK <= Len(aArr)\n"
            "    nAcc += aArr[nK]\n"
            "    nK += 1\n"
            "  EndDo\n"
            "Return nAcc\n",
            "0042",
        ),
        (
            "User Function Check()\n"
            "  Local lOk := .T.\n"
            '  If lOk .AND. ("PRO" $ Upper("protheus"))\n'
            '    ConOut(SubStr("AdvPL", 4, 2))\n'
            "  Else\n"
            '    ConOut("NO")\n'
            "  EndIf\n"
            "Return\n",
            "PL",
        ),
        (
            emit_advpl('A1\n"__INSERT_TABLE__"\\A2\n').replace(D, "adX"),
            'A1\n"adX"\\A2\n',
        ),
    ],
}

bad = {
    "neut65022": ["define main() -> unit { let x = 1 / 0; print(\"x\") }", "define broken("],
    "hazel65022": ["let x = 1 / 0 in x", "let x = 1"],
    "edh65022": ["yield 1", "if true then {"],
    "tablam65022": ["let t = table[a](1, 2)\nprn(t ?where .missing > 0)", "let x = ("],
    "autolisp65022": ["(/ 10 0)", "(princ \"unclosed"],
    "espol65022": ["BEGIN X <- 1; END", "DEFINE M = 1\nBEGIN END"],
    "small65022": ["BEGIN UNDECL := 1; END", "BEGIN IF 1 THEN END"],
    "advpl65022": ["User Function F()\n  If .T.\nReturn", "User Function G()\n  ConOut(missing)\nReturn"],
}

refs = {
    "neut65022": "pldb.io/concepts/neut.html",
    "hazel65022": "pldb.io/concepts/hazel.html",
    "edh65022": "pldb.io/concepts/edh.html",
    "tablam65022": "pldb.io/concepts/tablam.html",
    "autolisp65022": "en.wikipedia.org/wiki/AutoLISP",
    "espol65022": "en.wikipedia.org/wiki/Executive_Systems_Problem_Oriented_Language",
    "small65022": "en.wikipedia.org/wiki/SMALL",
    "advpl65022": "en.wikipedia.org/wiki/AdvPL",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", f"/tools/exp65022a_{k}.js"], tests[k], refs[k])
