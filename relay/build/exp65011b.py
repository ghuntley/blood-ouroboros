"""Wave 650 Lane 11 Batch B — 7 languages on CPython WASI."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw: str, prog: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    assert prog.isascii() and prog.count(D) == 1
    t = Source(prog)
    t.raw = raw
    return t


def py_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"


def js_wrap(t: str) -> str:
    m = "@@TBL@@"
    while m in t:
        m = "@" + m + "@"
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"


_DQ_TRANS = str.maketrans({
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
})


def emit_floscript(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    lines = [
        "house wrap",
        "  framer main",
        "    be active first",
        "    frame emit",
    ]
    if a:
        lines.append(f'      do write "{a.translate(_DQ_TRANS)}"')
    lines.append(f'      do write "{D}"')
    if b:
        lines.append(f'      do write "{b.translate(_DQ_TRANS)}"')
    lines.append("      bid stop main")
    return _make_source(raw, "\n".join(lines) + "\n")


def emit_val(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(f'"{a.translate(_DQ_TRANS)}"')
    parts.append(f'"{D}"')
    if b:
        parts.append(f'"{b.translate(_DQ_TRANS)}"')
    prog = (
        "function main(returns string)\n"
        f"  {' || '.join(parts)}\n"
        "endfun\n"
    )
    return _make_source(raw, prog)


def emit_muldis(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(f'"{a.translate(_DQ_TRANS)}"')
    parts.append(f'"{D}"')
    if b:
        parts.append(f'"{b.translate(_DQ_TRANS)}"')
    prog = (
        "package Wrap {\n"
        "  proc main() {\n"
        f"    write({' ~ '.join(parts)});\n"
        "  }\n"
        "}\n"
    )
    return _make_source(raw, prog)


def emit_lelisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    parts = []
    if a:
        parts.append(f'"{a.translate(_DQ_TRANS)}"')
    parts.append(f'"{D}"')
    if b:
        parts.append(f'"{b.translate(_DQ_TRANS)}"')
    return _make_source(raw, f"(prin {' '.join(parts)})\n")


def emit_acornlisp(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    forms = []
    if a:
        forms.append(f'(PRIN1 "{a.translate(_DQ_TRANS)}")')
    forms.append(f'(PRIN1 "{D}")')
    if b:
        forms.append(f'(PRIN1 "{b.translate(_DQ_TRANS)}")')
    return _make_source(raw, "(PROG () " + " ".join(forms) + ")\n")


def emit_gerbil(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    forms = ["(import :std/sugar)"]
    if a:
        forms.append(f'(display "{a.translate(_DQ_TRANS)}")')
    forms.append(f'(display "{D}")')
    if b:
        forms.append(f'(display "{b.translate(_DQ_TRANS)}")')
    return _make_source(raw, "\n".join(forms) + "\n")


def emit_prescheme(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D, 1)
    calls = []
    if a:
        calls.append(f'  (write-string "{a.translate(_DQ_TRANS)}" out)')
    calls.append(f'  (write-string "{D}" out)')
    if b:
        calls.append(f'  (write-string "{b.translate(_DQ_TRANS)}" out)')
    prog = (
        "(define (main)\n"
        "  (let ((out (current-output-port)))\n"
        + "\n".join(calls)
        + "))\n"
    )
    return _make_source(raw, prog)


labels = {
    "floscript65011": ["FloScript", "IoFlo behavioral flow state-machine DSL / CPython WASI"],
    "val65011": ["VAL", "MIT Value-Oriented Algorithmic Language (single-assignment dataflow) / CPython WASI"],
    "muldis65011": ["Muldis", "Muldis Data Language relational algebra & package DSL / CPython WASI"],
    "lelisp65011": ["Le-Lisp", "INRIA Le-Lisp 15.2 (de/df fexpr/selectq/tag/exit/prin) / CPython WASI"],
    "acornlisp65011": ["Acornsoft Lisp", "1982 BBC Micro uppercase Acornsoft Lisp (DEFUN/PROG/GO/PRIN1) / CPython WASI"],
    "gerbil65011": ["Gerbil", "Gerbil Scheme (def/defstruct/match/hash/displayln) / CPython WASI"],
    "prescheme65011": ["Pre-Scheme", "Scheme 48 static systems dialect (define/goto/receive/write-string) / CPython WASI"],
}

wrap = {
    "floscript65011": emit_floscript,
    "val65011": emit_val,
    "muldis65011": emit_muldis,
    "lelisp65011": emit_lelisp,
    "acornlisp65011": emit_acornlisp,
    "gerbil65011": emit_gerbil,
    "prescheme65011": emit_prescheme,
}

bad = {
    "floscript65011": [
        "",
        "house h\n  framer f\n    be active first\n    frame s\n      do write \"unclosed\n",
        "house h\n  framer f\n    be active first\n    frame s\n      go nonexistent\n",
        "house h\n  framer f\n    be active first\n    frame s\n      do write missingShare\n",
    ],
    "val65011": [
        "",
        "function main(returns int)\n  10 / 0\nendfun\n",
        "function foo(x: int returns int)\n  x + 1\nendfun\n",
        "function main(returns string)\n  \"unclosed\nendfun\n",
    ],
    "muldis65011": [
        "",
        "package Bad {\n  proc main() { write(undefinedVar); }\n}\n",
        "package Bad {\n  proc main() { write(1 / 0); }\n}\n",
        "package Bad {\n  proc main() { write(\"unclosed); }\n}\n",
    ],
    "lelisp65011": [
        "",
        "(prin \"unclosed)",
        "(de f (x) (+ x 1)) (f 1 2)",
        "(prin (/ 10 0))",
    ],
    "acornlisp65011": [
        "",
        "(defun foo (x) x)",
        "(PROG () (GO MISSING))",
        "(PRINT (QUOTIENT 5 0))",
    ],
    "gerbil65011": [
        "",
        "(match 99 (1 'one))",
        "(displayln (/ 10 0))",
        "(def (f a b) (+ a b)) (f 1)",
    ],
    "prescheme65011": [
        "",
        "(define (main) (error-string \"boom\"))",
        "(define (main) (quotient 9 0))",
        "(define (main) (write-string \"unclosed))",
    ],
}

_TESTS = {
    "floscript65011": (
        [
            (
                "house mission\n"
                "  framer worker\n"
                "    be active\n"
                "    frame init\n"
                "      let count with 0\n"
                "      go step\n"
                "    frame step\n"
                "      inc count with 2\n"
                "      do log count\n"
                "      go done if count >= 6\n"
                "    frame done\n"
                "      bid stop worker\n",
                "2\n4\n6\n",
            ),
            (
                "house nav\n"
                "  framer sim\n"
                "    be active first\n"
                "    frame leg\n"
                "      do print \"tick\"\n"
                "      go stopframe if elapsed >= 1\n"
                "    frame stopframe\n"
                "      bid stop sim\n",
                "tick\ntick\n",
            ),
            (
                "house coord\n"
                "  framer alpha\n"
                "    be active\n"
                "    frame run\n"
                "      let msg with \"ok\"\n"
                "      do print msg\n"
                "      bid stop alpha\n"
                "      bid start beta\n"
                "  framer beta\n"
                "    be inactive\n"
                "    frame go\n"
                "      do print \"beta\"\n"
                "      bid stop beta\n",
                "ok\nbeta\n",
            ),
            (
                emit_floscript("F0\n__INSERT_TABLE__\nF1\n"),
                "F0\n__INSERT_TABLE__\nF1\n",
            ),
        ],
        "github.com/ioflo/ioflo",
    ),
    "val65011": (
        [
            (
                "function sum_n(n: int returns int)\n"
                "  for i: int := 1; s: int := 0 do\n"
                "    if i > n then s else iter i := i + 1; s := s + i endif\n"
                "  enditer\n"
                "endfun\n"
                "function main(returns int)\n"
                "  sum_n(10)\n"
                "endfun\n",
                "55\n",
            ),
            (
                "function main(returns int)\n"
                "  let\n"
                "    a: int := forall k in [1, 5] eval plus k * k endall;\n"
                "    b: int := forall k in [1, 4] eval times k endall;\n"
                "    arr: array[int] := forall k in [1, 3] construct k * 10 endall\n"
                "  in\n"
                "    a + b + arr[1]\n"
                "  endlet\n"
                "endfun\n",
                "99\n",
            ),
            (
                "function classify(x: int returns string)\n"
                "  if x < 0 then \"neg\" elseif x = 0 then \"zero\" else \"pos\" endif\n"
                "endfun\n"
                "function main(returns string)\n"
                "  classify(-3) || \":\" || classify(0) || \":\" || classify(9)\n"
                "endfun\n",
                "neg:zero:pos",
            ),
            (
                emit_val("V0\n__INSERT_TABLE__\nV1\n"),
                "V0\n__INSERT_TABLE__\nV1\n",
            ),
        ],
        "pldb.io/concepts/val.html",
    ),
    "muldis65011": (
        [
            (
                "package Shop {\n"
                "  var items := relation {\n"
                "    heading { id: Int, dept: Text, price: Int },\n"
                "    body { { id => 1, dept => 'books', price => 15 }, { id => 2, dept => 'tea', price => 8 }, { id => 3, dept => 'books', price => 25 } }\n"
                "  };\n"
                "  proc main() {\n"
                "    var books := items.restrict({ dept == 'books' and price >= 10 });\n"
                "    writeln(books.count() ~ ':' ~ books.sum('price'));\n"
                "  }\n"
                "}\n",
                "2:40\n",
            ),
            (
                "package JoinDemo {\n"
                "  var r1 := relation { heading { k: Int, a: Text }, body { { k => 1, a => 'x' }, { k => 2, a => 'y' } } };\n"
                "  var r2 := relation { heading { k: Int, b: Int }, body { { k => 2, b => 20 }, { k => 3, b => 30 } } };\n"
                "  proc main() {\n"
                "    var j := r1.join(r2).project({ a, b });\n"
                "    writeln(j);\n"
                "  }\n"
                "}\n",
                "a=y,b=20\n",
            ),
            (
                "package SortDemo {\n"
                "  var nums := relation { heading { v: Int, s: Text }, body { { v => 3, s => 'c' }, { v => 1, s => 'a' }, { v => 2, s => 'b' } } };\n"
                "  proc main() {\n"
                "    writeln(nums.order('v').format('s'));\n"
                "  }\n"
                "}\n",
                "a,b,c\n",
            ),
            (
                emit_muldis("M0\n__INSERT_TABLE__\nM1\n"),
                "M0\n__INSERT_TABLE__\nM1\n",
            ),
        ],
        "muldis.com/Muldis_Data_Language.html",
    ),
    "lelisp65011": (
        [
            (
                "(df capture-head (form) (car form))\n"
                "(de run () (prin (capture-head (+ 10 20)) \" \") (print (car '(a b c))))\n"
                "(run)\n",
                "+ a\n",
            ),
            (
                "(de classify (k) (selectq k ((a b) \"ab\") (42 \"forty-two\") (t \"other\")))\n"
                "(print (catenate (classify 'b) \":\" (classify 42) \":\" (classify 'z)))\n",
                "ab:forty-two:other\n",
            ),
            (
                "(de find-pos (lst)\n"
                "  (tag done\n"
                "    (while lst (when (> (car lst) 10) (exit done (car lst))) (setq lst (cdr lst)))\n"
                "    0))\n"
                "(print (find-pos '(3 7 19 2)))\n",
                "19\n",
            ),
            (
                emit_lelisp("L0\n__INSERT_TABLE__\nL1\n"),
                "L0\n__INSERT_TABLE__\nL1\n",
            ),
        ],
        "pldb.io/concepts/le-lisp.html",
    ),
    "acornlisp65011": (
        [
            (
                "(DEFUN FACT (N)\n"
                "  (PROG (I ACC)\n"
                "    (SETQ I N)\n"
                "    (SETQ ACC 1)\n"
                "    LOOP\n"
                "    (COND ((< I 2) (RETURN ACC)))\n"
                "    (SETQ ACC (TIMES ACC I))\n"
                "    (SETQ I (DIFFERENCE I 1))\n"
                "    (GO LOOP)))\n"
                "(PRINT (FACT 6))\n",
                "720\n",
            ),
            (
                "(DEFUN LEN (L) (COND ((NULL L) 0) (T (PLUS 1 (LEN (CDR L))))))\n"
                "(PRINT (LEN '(A B C D E)))\n",
                "5\n",
            ),
            (
                "(DEFUN SQ (X) (TIMES X X))\n"
                "(PRINT (MAPCAR 'SQ '(2 3 4)))\n",
                "(4 9 16)\n",
            ),
            (
                emit_acornlisp("A0\n__INSERT_TABLE__\nA1\n"),
                "A0\n__INSERT_TABLE__\nA1\n",
            ),
        ],
        "rosettacode.org/wiki/Category:Acornsoft_Lisp",
    ),
    "gerbil65011": (
        [
            (
                "(import :std/sugar)\n"
                "(defstruct pt (x y))\n"
                "(def p (make-pt 3 4))\n"
                "(def (inspect v)\n"
                "  (match v\n"
                "    ((cons a b) (string-append (number->string a) \":\" (number->string (car b))))\n"
                "    (_ \"other\")))\n"
                "(displayln (+ (pt-x p) (pt-y p)) \"/\" (inspect [10 20]))\n",
                "7/10:20\n",
            ),
            (
                "(def h (hash (alpha 10) (beta 25)))\n"
                "(displayln (+ (hash-get h 'alpha) (hash-get h 'beta)))\n",
                "35\n",
            ),
            (
                "(def xs (filter (lambda (n) (= (modulo n 2) 0)) '(1 2 3 4 5 6)))\n"
                "(displayln (foldl + 0 (map (lambda (n) (* n n)) xs)))\n",
                "56\n",
            ),
            (
                emit_gerbil("G0\n__INSERT_TABLE__\nG1\n"),
                "G0\n__INSERT_TABLE__\nG1\n",
            ),
        ],
        "cons.io",
    ),
    "prescheme65011": (
        [
            (
                "(define (divmod a b) (values (quotient a b) (remainder a b)))\n"
                "(define (main)\n"
                "  (let ((out (current-output-port)))\n"
                "    (receive (q r) (divmod 23 5)\n"
                "      (write-integer q out) (write-char #\\: out) (write-integer r out) (newline out))))\n",
                "4:3\n",
            ),
            (
                "(define (sum-loop i acc)\n"
                "  (if (= i 0) acc (goto sum-loop (- i 1) (+ acc i))))\n"
                "(define (main)\n"
                "  (write-integer (sum-loop 2000 0) (current-output-port))\n"
                "  (newline (current-output-port)))\n",
                "2001000\n",
            ),
            (
                "(define (main)\n"
                "  (let ((v (bitwise-ior (shift-left 3 4) (bitwise-and 255 15))))\n"
                "    (write-integer v (current-output-port)) (newline)))\n",
                "63\n",
            ),
            (
                emit_prescheme("P0\n__INSERT_TABLE__\nP1\n"),
                "P0\n__INSERT_TABLE__\nP1\n",
            ),
        ],
        "prescheme.org",
    ),
}


def register(reg):
    for k, (tests, ref) in _TESTS.items():
        reg(k, "python", ["-B", "/tools/exp65011b.py", k], tests, ref)
