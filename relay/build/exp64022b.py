import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s):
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
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def _tex_esc(s):
    out = []
    for ch in s:
        if ch in ("\\", "{", "}", "%", "#", "$", "&", "_"):
            out.append("\\" + ch)
        else:
            out.append(ch)
    return "".join(out)


def emit_assemblyscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('process.stdout.write("' + _c_esc(a) + '");\n')
    parts.append('process.stdout.write("' + D + '");\n')
    if b:
        parts.append('process.stdout.write("' + _c_esc(b) + '");\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_pact(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    if a:
        args.append('"' + _c_esc(a) + '"')
    args.append('"' + D + '"')
    if b:
        args.append('"' + _c_esc(b) + '"')
    t = Source("(print " + " ".join(args) + ")\n")
    t.raw = raw
    return t


def emit_veryl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["module Wrap {\n  initial {\n"]
    if a:
        parts.append('    $write("' + _c_esc(a) + '");\n')
    parts.append('    $write("' + D + '");\n')
    if b:
        parts.append('    $write("' + _c_esc(b) + '");\n')
    parts.append("  }\n}\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_tex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append("\\immediate\\write-1{" + _tex_esc(a) + "}")
    parts.append(
        "\\begingroup\\catcode`\\{=12\\catcode`\\}=12\\catcode`\\%=12\\catcode`\\#=12"
        "\\rawwrite " + D + "\\endraw\\endgroup"
    )
    if b:
        parts.append("\\immediate\\write-1{" + _tex_esc(b) + "}")
    parts.append("\\bye\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_carth(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = []
    if a:
        args.append('"' + _c_esc(a) + '"')
    args.append('"' + D + '"')
    if b:
        args.append('"' + _c_esc(b) + '"')
    t = Source("(print " + " ".join(args) + ")\n")
    t.raw = raw
    return t


def emit_avlbasic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["10 "]
    exprs = []
    if a:
        exprs.append('"' + _c_esc(a) + '"')
    exprs.append('"' + D + '"')
    if b:
        exprs.append('"' + _c_esc(b) + '"')
    parts.append("PRINT " + "; ".join(exprs) + ";\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "assemblyscript64022": [
        "AssemblyScript",
        "AssemblyScript fixed-width WASM-typed subset (i32/u32/i64 wrapping, sizeof<T>, changetype, process.stdout.write) / QuickJS WASI",
    ],
    "pact64022": [
        "Pact",
        "Kadena Pact smart-contract Lisp (module, defun, enforce, format, map/fold/filter) / QuickJS WASI",
    ],
    "veryl64022": [
        "Veryl",
        "Veryl modern SystemVerilog HDL (module, always_comb, always_ff, if_reset, assign, $reset/$tick, $display) / QuickJS WASI",
    ],
    "tex64022": [
        "TeX",
        "Knuth TeX macro-expansion & count-register engine (\\def, \\edef, \\newcount, \\loop..\\repeat, \\ifnum, \\write) / QuickJS WASI",
    ],
    "carth64022": [
        "carth",
        "Carth Scheme/ML functional S-expression language (defun, named-let, match ADTs, foldl/map) / QuickJS WASI",
    ],
    "avlbasic64022": [
        "AVL BASIC",
        "AVL BASIC modern numbered/labeled BASIC (PROC/ENDPROC, IIF, DEF FN, MAT MAP, DATA/READ, FOR/WHILE/REPEAT) / QuickJS WASI",
    ],
}

wrap = {
    "assemblyscript64022": emit_assemblyscript,
    "pact64022": emit_pact,
    "veryl64022": emit_veryl,
    "tex64022": emit_tex,
    "carth64022": emit_carth,
    "avlbasic64022": emit_avlbasic,
}

tests = {
    "assemblyscript64022": [
        (
            "export function wrapAdd(a: i32, b: i32): i32 {\n"
            "  return a + b;\n"
            "}\n"
            "let x: u32 = changetype<u32>(-1);\n"
            "let sz: i32 = sizeof<i64>();\n"
            "console.log(wrapAdd(2147483647, 2), x, sz);\n",
            "-2147483647 4294967295 8\n",
        ),
        (
            "function fib(n: i32): i32 {\n"
            "  if (n <= 1) return n;\n"
            "  return fib(n - 1) + fib(n - 2);\n"
            "}\n"
            "let sum: i32 = 0;\n"
            "for (let i: i32 = 1; i <= 6; i++) sum += fib(i);\n"
            "console.log(sum);\n",
            "20\n",
        ),
        (
            'process.stdout.write("as-ok");\n',
            "as-ok",
        ),
    ],
    "pact64022": [
        (
            "(module Ledger GOV\n"
            "  (defun add1:integer (x:integer) (+ x 1))\n"
            "  (defun sq:integer (x:integer) (* x x))\n"
            "  (defun check-and-sum:string (xs:[integer])\n"
            '    (enforce (> (length xs) 0) "empty")\n'
            '    (format "sum={}" [(fold (+) 0 (map sq (map add1 xs)))]))\n'
            ")\n"
            "(println (check-and-sum [1 2 3]))\n",
            "sum=29\n",
        ),
        (
            "(let ((a 7) (b 6)) (enforce (= (* a b) 42) \"bad\") (println (* a b)))\n",
            "42\n",
        ),
        (
            '(print "pact-ok")\n',
            "pact-ok",
        ),
    ],
    "veryl64022": [
        (
            "module Counter (\n"
            "  i_en: input logic,\n"
            "  o_val: output logic<8>\n"
            ") {\n"
            "  var r_cnt: logic<8>;\n"
            "  var w_nxt: logic<8>;\n"
            "  always_comb { w_nxt = r_cnt + 1; }\n"
            "  always_ff {\n"
            "    if_reset { r_cnt = 0; }\n"
            "    else if i_en { r_cnt = w_nxt; }\n"
            "  }\n"
            "  assign o_val = r_cnt;\n"
            "  initial {\n"
            "    $reset();\n"
            "    i_en = 1;\n"
            "    $tick(4);\n"
            '    $display("cnt=%d", o_val);\n'
            "  }\n"
            "}\n",
            "cnt=4\n",
        ),
        (
            "module BitSlice {\n"
            "  var x: logic<16>;\n"
            "  var hi: logic<4>;\n"
            "  assign hi = x[7:4];\n"
            "  initial {\n"
            "    x = 16'hA5;\n"
            '    $display("%x", hi);\n'
            "  }\n"
            "}\n",
            "a\n",
        ),
        (
            'module Direct { initial { $write("veryl-ok"); } }\n',
            "veryl-ok",
        ),
    ],
    "tex64022": [
        (
            "\\newcount\\n\n"
            "\\newcount\\s\n"
            "\\n=1 \\s=0\n"
            "\\loop\n"
            "  \\advance\\s by \\n\n"
            "  \\advance\\n by 1\n"
            "\\ifnum\\n<6\\repeat\n"
            "\\immediate\\write16{sum=\\number\\s}\\bye\n",
            "sum=15\n",
        ),
        (
            "\\def\\pair#1#2{[#1:#2]}\n"
            "\\edef\\res{\\pair{foo}{bar}}\n"
            "\\ifnum 3<5 \\immediate\\write16{\\res}\\else \\immediate\\write16{no}\\fi\\bye\n",
            "[foo:bar]\n",
        ),
        (
            "\\immediate\\write-1{tex-ok}\\bye\n",
            "tex-ok",
        ),
    ],
    "carth64022": [
        (
            "(defun (expt b n)\n"
            "  (let [[(iter acc p i)\n"
            "         (cond\n"
            "           ((= i 0) acc)\n"
            "           ((even? i) (iter acc (square p) (/ i 2)))\n"
            "           (else (iter (* acc p) p (- i 1))))]]\n"
            "    (iter 1 b n)))\n"
            "(println (expt 2 10))\n",
            "1024\n",
        ),
        (
            "(data Tree Leaf (Node l r))\n"
            "(defun (sumtree t)\n"
            "  (match t\n"
            "    ((Leaf v) v)\n"
            "    ((Node l r) (+ (sumtree l) (sumtree r)))))\n"
            "(println (sumtree (Node (Leaf 15) (Node (Leaf 20) (Leaf 7)))))\n",
            "42\n",
        ),
        (
            '(print "carth-ok")\n',
            "carth-ok",
        ),
    ],
    "avlbasic64022": [
        (
            "10 PROC AddMul(a, b)\n"
            "20   PRINT a * b + IIF(a > b, 10, 1)\n"
            "30 ENDPROC\n"
            "40 CALL AddMul(5, 3)\n",
            "25\n",
        ),
        (
            "10 DATA 4, 9, 16\n"
            "20 DIM A(2)\n"
            "30 FOR I = 0 TO 2\n"
            "40   READ V\n"
            "50   A(I) = V + 0.7\n"
            "60 NEXT I\n"
            "70 MAT B = MAP(INT, A)\n"
            "80 DEF FNdbl(x) = x * 2\n"
            "90 PRINT FNdbl(B(0)) + B(1) + B(2)\n",
            "33\n",
        ),
        (
            '10 PRINT "avl-ok";\n',
            "avl-ok",
        ),
    ],
}

bad = {
    "assemblyscript64022": [
        "let x: i32 = (1 + ;",
        "let x: i32 = unknownVar;",
        "let x: i32 = 10 / 0;",
    ],
    "pact64022": [
        '(enforce (= 1 2) "denied")',
        "(+ 1 2",
        "(/ 5 0)",
    ],
    "veryl64022": [
        "module Bad { var x: logic; initial { x = missing; } }",
        "module Bad { initial { $unknownTask(1); } }",
        "module Bad { var y: u32; initial { y = 1 / 0; } }",
    ],
    "tex64022": [
        "\\immediate\\write16{unclosed\\bye",
        "\\unknownMacro\\bye",
        "\\newcount\\a \\a=5 \\divide\\a by 0 \\bye",
    ],
    "carth64022": [
        "(defun (f x) (+ x 1)",
        "(match (Leaf 1) ((Node a b) a))",
        "(/ 10 0)",
    ],
    "avlbasic64022": [
        "10 PROC Bad\n20 PRINT 1\n",
        "10 GOTO MissingLabel\n",
        "10 PRINT 5 / 0\n",
    ],
}

refs = {
    "assemblyscript64022": "https://en.wikipedia.org/wiki/AssemblyScript",
    "pact64022": "https://pldb.io/concepts/pact.html",
    "veryl64022": "https://pldb.io/concepts/veryl.html",
    "tex64022": "https://en.wikipedia.org/wiki/TeX",
    "carth64022": "https://pldb.io/concepts/carth.html",
    "avlbasic64022": "https://pldb.io/concepts/avl-basic.html",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp64022b_{k}.js"], tests[k], ref)
