"""Build module for exp650/a05: 9 verified languages from part05.csv."""

from __future__ import annotations

D = '__INSERT_TABLE__'


class Source(str):
    raw: str


def _esc_dq(s: str) -> str:
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _chunk(s: str, n: int = 65536) -> list[str]:
    return [s[i:i + n] for i in range(0, len(s), n)] if s else []


def _split_raw(raw: str) -> tuple[str, str]:
    if not isinstance(raw, str) or not raw.isascii():
        raise ValueError('raw must be an ASCII str')
    if raw.count(D) != 1:
        raise ValueError(f'raw must contain {D} exactly once')
    return raw.split(D, 1)


def _make_source(code: str, raw: str) -> Source:
    if not code.isascii():
        raise ValueError('Generated source is not ASCII')
    if code.count(D) != 1:
        raise ValueError(f'Expected 1 {D} marker, got {code.count(D)}')
    src = Source(code)
    src.raw = raw
    return src


def emit_franzlisp(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'(patom "{_esc_dq(c)}")' for c in _chunk(left)]
    lines.append(f'(patom "{D}")')
    lines.extend(f'(patom "{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_hylo(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['public fun main() {']
    lines.extend(f'  print("{_esc_dq(c)}", terminator: "")' for c in _chunk(left))
    lines.append(f'  print("{D}", terminator: "")')
    lines.extend(f'  print("{_esc_dq(c)}", terminator: "")' for c in _chunk(right))
    lines.append('}')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_lone(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['(import (lone write))']
    lines.extend(f'(write "{_esc_dq(c)}")' for c in _chunk(left))
    lines.append(f'(write "{D}")')
    lines.extend(f'(write "{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_modula2p(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['MODULE Emit;', 'IMPORT Stdio, Wr;', 'BEGIN']
    lines.extend(f'  Wr.PutText(Stdio.stdout, "{_esc_dq(c)}");' for c in _chunk(left))
    lines.append(f'  Wr.PutText(Stdio.stdout, "{D}");')
    lines.extend(f'  Wr.PutText(Stdio.stdout, "{_esc_dq(c)}");' for c in _chunk(right))
    lines.append('END Emit.')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_noulith(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'write("{_esc_dq(c)}");' for c in _chunk(left)]
    lines.append(f'write("{D}");')
    lines.extend(f'write("{_esc_dq(c)}");' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_pprolog(raw: str) -> Source:
    left, right = _split_raw(raw)
    calls = [f'write("{_esc_dq(c)}")' for c in _chunk(left)]
    calls.append(f'write("{D}")')
    calls.extend(f'write("{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('?- ' + ', '.join(calls) + '.\n', raw)


def emit_qa4(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'(PRIN1 "{_esc_dq(c)}")' for c in _chunk(left)]
    lines.append(f'(PRIN1 "{D}")')
    lines.extend(f'(PRIN1 "{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_telos(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'(prin "{_esc_dq(c)}")' for c in _chunk(left)]
    lines.append(f'(prin "{D}")')
    lines.extend(f'(prin "{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_titan(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['local io = import "io"']
    lines.extend(f'io.write("{_esc_dq(c)}")' for c in _chunk(left))
    lines.append(f'io.write("{D}")')
    lines.extend(f'io.write("{_esc_dq(c)}")' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def dyn(d: str, k: str | None = None) -> str:
    return d


def _wrap_common(t: Source):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s: str) -> str:
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, ctrl


def js_wrap(t: Source) -> str:
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t: Source) -> str:
    enc, marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'franzlisp64005': {
        'label': ('Franz Lisp', 'UC Berkeley Lisp'),
        'ref': 'https://en.wikipedia.org/wiki/Franz_Lisp',
        'emit': emit_franzlisp,
        'tests': [
            (
                '(defun fact (n) (cond ((zerop n) 1) (t (times n (fact (sub1 n))))))\n'
                '(msg "FACT5=" (fact 5) (terpr))\n',
                'FACT5=120\n',
            ),
            (
                '(prog (i acc)\n'
                '  (setq i 1 acc 0)\n'
                '  loop\n'
                '  (cond ((greaterp i 5) (return acc)))\n'
                '  (setq acc (plus acc i) i (add1 i))\n'
                '  (go loop))\n'
                '(defun show () (let ((tbl (quote ((a 10) (b 25))))) '
                '(msg (car (cdr (assoc (quote b) tbl))) N)))\n'
                '(show)\n',
                '25\n',
            ),
            (
                '(patom "FRANZ")\n(patom ":")\n(print (quote (1 2 3)))\n',
                'FRANZ:(1 2 3)\n',
            ),
            (
                '(def sq (lambda (x) (times x x)))\n'
                '(msg (sq 9) B (add1 40) N)\n',
                '81 41\n',
            ),
        ],
        'bad': [
            '(msg unbound_sym)\n',
            '(defun broken (x)\n',
        ],
    },
    'hylo64005': {
        'label': ('Hylo', 'Mutable Value Semantics / Systems'),
        'ref': 'https://pldb.io/concepts/hylo.html',
        'emit': emit_hylo,
        'tests': [
            (
                'public fun add_to(score: inout Int, delta: Int) {\n'
                '  &score += delta\n'
                '}\n'
                'public fun main() {\n'
                '  let bonus = 7\n'
                '  var total = 35\n'
                '  add_to(score: &total, delta: bonus)\n'
                '  print(total)\n'
                '}\n',
                '42\n',
            ),
            (
                'type Box {\n'
                '  var v: Int\n'
                '  fun show(self) {\n'
                '    print(self.v)\n'
                '  }\n'
                '}\n'
                'fun consume(b: sink Box) {\n'
                '  b.show()\n'
                '}\n'
                'public fun main() {\n'
                '  let item = Box(v: 99)\n'
                '  consume(b: item)\n'
                '}\n',
                '99\n',
            ),
            (
                'fun fib(n: Int) -> Int {\n'
                '  if n <= 1 { return n }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'public fun main() {\n'
                '  var i = 1\n'
                '  while i <= 6 {\n'
                '    print(fib(i), terminator: " ")\n'
                '    &i += 1\n'
                '  }\n'
                '  print("")\n'
                '}\n',
                '1 1 2 3 5 8 \n',
            ),
            (
                'public fun main() {\n'
                '  print("HYLO", terminator: "-")\n'
                '  print(3 * 4)\n'
                '}\n',
                'HYLO-12\n',
            ),
        ],
        'bad': [
            # Cannot mutate immutable let binding
            'public fun main() { let x = 1\n &x = 2 }\n',
            # Use after sink consumption of struct
            'type T { var a: Int }\nfun eat(x: sink T) {}\npublic fun main() { let t = T(a: 1)\neat(x: t)\nprint(t.a) }\n',
        ],
    },
    'lone64005': {
        'label': ('Lone', 'Freestanding Modular Lisp'),
        'ref': 'https://pldb.io/concepts/lone.html',
        'emit': emit_lone,
        'tests': [
            (
                '(import (lone print set + *))\n'
                '(set a 6)\n'
                '(set b 7)\n'
                '(print "PROD" (* a (+ b 1)))\n',
                'PROD 48\n',
            ),
            (
                '(import (lone print define if - *))\n'
                '(define (fact n) (if (< n 2) 1 (* n (fact (- n 1)))))\n'
                '(import (lone <))\n'
                '(print (fact 6))\n',
                '720\n',
            ),
            (
                '(import (lone write set while < +))\n'
                '(set i 1)\n'
                '(set s 0)\n'
                '(while (< i 5) (set s (+ s i)) (set i (+ i 1)))\n'
                '(write "SUM=" s "\\n")\n',
                'SUM=10\n',
            ),
            (
                '(import (lone print list first rest cons length))\n'
                '(print (length (cons 1 (list 2 3 4))) (first (rest (list 10 20 30))))\n',
                '4 20\n',
            ),
        ],
        'bad': [
            # Unimported print symbol must fail
            '(print "NO_IMPORT")\n',
            '(import (unknown_mod foo))\n',
        ],
    },
    'modula2p64005': {
        'label': ('Modula-2+', 'DEC SRC Systems / Concurrent'),
        'ref': 'https://pldb.io/concepts/modula-2p.html',
        'emit': emit_modula2p,
        'tests': [
            (
                'MODULE ExcTest;\n'
                'IMPORT Stdio, Wr;\n'
                'EXCEPTION Boom(INTEGER);\n'
                'VAR x: INTEGER;\n'
                'BEGIN\n'
                '  x := 0;\n'
                '  TRY\n'
                '    RAISE Boom(77);\n'
                '  EXCEPT\n'
                '    Boom(v): x := v;\n'
                '  FINALLY\n'
                '    Wr.PutText(Stdio.stdout, "FIN:");\n'
                '  END;\n'
                '  WriteInt(x, 0); WriteLn;\n'
                'END ExcTest.\n',
                'FIN:77\n',
            ),
            (
                'MODULE LockTest;\n'
                'IMPORT Threads;\n'
                'VAR m: Mutex;\n'
                '    acc, i: INTEGER;\n'
                'BEGIN\n'
                '  acc := 0;\n'
                '  LOCK m DO\n'
                '    FOR i := 1 TO 5 DO\n'
                '      acc := acc + i;\n'
                '    END;\n'
                '  END;\n'
                '  WriteString("ACC="); WriteInt(acc, 0); WriteLn;\n'
                'END LockTest.\n',
                'ACC=15\n',
            ),
            (
                'MODULE TypeTest;\n'
                'TYPE RefAny = REFANY;\n'
                'VAR r: RefAny;\n'
                'BEGIN\n'
                '  r := BoxInt(42);\n'
                '  TYPECASE r OF\n'
                '    TEXT(s): WriteString(s);\n'
                '  | INTEGER(n): WriteInt(n * 2, 0);\n'
                '  END;\n'
                '  WriteLn;\n'
                'END TypeTest.\n',
                '84\n',
            ),
            (
                'MODULE ProcTest;\n'
                'PROCEDURE Gcd(a, b: INTEGER): INTEGER;\n'
                'BEGIN\n'
                '  WHILE b # 0 DO\n'
                '    RETURN Gcd(b, a MOD b);\n'
                '  END;\n'
                '  RETURN a;\n'
                'END Gcd;\n'
                'BEGIN\n'
                '  WriteInt(Gcd(48, 18), 0); WriteLn;\n'
                'END ProcTest.\n',
                '6\n',
            ),
        ],
        'bad': [
            'MODULE Uncaught;\nEXCEPTION Err;\nBEGIN\n  RAISE Err;\nEND Uncaught.\n',
            'MODULE BadEnd;\nBEGIN\n  WriteLn;\nEND WrongName.\n',
        ],
    },
    'noulith64005': {
        'label': ('noulith', 'Functional-Imperative / AoC'),
        'ref': 'https://pldb.io/concepts/noulith.html',
        'emit': emit_noulith,
        'tests': [
            (
                'xs := for (x <- 1 to 6; if x % 2 == 0) yield x ^ 2;\n'
                'xs.sum.print;\n',
                '56\n',
            ),
            (
                'add1 := x -> x + 1;\n'
                'f := (a, b) -> a * 10 + b;\n'
                'print! f(add1(3), 5), [1, 2, 3] + [4, 5, 6];\n',
                '45 [5, 7, 9]\n',
            ),
            (
                'acc := 0;\n'
                'for (i, v <<- ["a", "b", "c"]) {\n'
                '  acc += i;\n'
                '  echo(v);\n'
                '};\n'
                'print("", acc);\n',
                'abc 3\n',
            ),
            (
                'best := 3;\n'
                'best max= 11;\n'
                'best min= 8;\n'
                'write("BEST=", best, "\\n");\n',
                'BEST=8\n',
            ),
        ],
        'bad': [
            'missing_var = 10;\n',
            'print(unknown_name);\n',
        ],
    },
    'pprolog64005': {
        'label': ('P-Prolog', 'Guarded Parallel Logic'),
        'ref': 'https://pldb.io/concepts/p-prolog.html',
        'emit': emit_pprolog,
        'tests': [
            # Exclusive relation with guarded clauses
            (
                ':- exclusive(classify/2).\n'
                'classify(X, neg) :- X < 0 | true.\n'
                'classify(X, zero) :- X =:= 0 | true.\n'
                'classify(X, pos) :- X > 0 | true.\n'
                '?- classify(-3, A), classify(0, B), classify(9, C), write(A), write(":"), write(B), write(":"), write(C), nl.\n',
                'neg:zero:pos\n',
            ),
            # Guarded recursive factorial
            (
                ':- exclusive(fact/2).\n'
                'fact(0, 1) :- true | true.\n'
                'fact(N, F) :- N > 0 | N1 is N - 1, fact(N1, F1), F is N * F1.\n'
                '?- fact(5, R), write(R), nl.\n',
                '120\n',
            ),
            # OR-relation backtracking search
            (
                'edge(a, b).\nedge(b, c).\nedge(c, d).\n'
                'path(X, Y) :- edge(X, Y).\n'
                'path(X, Y) :- edge(X, Z), path(Z, Y).\n'
                '?- path(a, d), write("REACHED"), nl.\n',
                'REACHED\n',
            ),
            # List append
            (
                'app([], L, L).\n'
                'app([H|T], L, [H|R]) :- app(T, L, R).\n'
                '?- app([1, 2], [3, 4], Res), write(Res), nl.\n',
                '[1,2,3,4]\n',
            ),
        ],
        'bad': [
            'a(1).\n?- a(2).\n',
            '?- missing_pred(1).\n',
        ],
    },
    'qa464005': {
        'label': ('QA4', 'SRI AI Goal / Pattern Logic'),
        'ref': 'https://pldb.io/concepts/qa4.html',
        'emit': emit_qa4,
        'tests': [
            # Canonical set {b a} == {a b} and pattern match
            (
                '(ASSERT (ON BLOCK1 TABLE))\n'
                '(ASSERT (COLOR BLOCK1 RED))\n'
                '(GOAL (ON $X TABLE))\n'
                '(GOAL (COLOR $X $C))\n'
                '(PRIN1 $X ":" $C)\n(TERPRI)\n',
                'BLOCK1:RED\n',
            ),
            # Bag [2 1 2] multiset pattern matching
            (
                '(ASSERT (ITEMS [2 1 2]))\n'
                '(GOAL (ITEMS [1 2 $Z]))\n'
                '(PRINT (+ $Z 10))\n',
                '12\n',
            ),
            # PLAN + ATTEMPT backtracking restoring DB state on FAIL
            (
                '(ASSERT (STATE INIT))\n'
                '(ATTEMPT\n'
                '  (PLAN (ASSERT (STATE TEMP)) (FAIL))\n'
                '  (PLAN (GOAL (STATE $S)) (PRINT $S)))\n',
                'INIT\n',
            ),
            # Canonical sets + UNION / INTERSECT
            (
                '(SETQ A {3 1 2})\n'
                '(SETQ B {2 3 4})\n'
                '(PRINT (INTERSECT A B))\n',
                '{2 3}\n',
            ),
        ],
        'bad': [
            '(GOAL (MISSING $X))\n',
            '(PRIN1 $UNBOUND)\n',
        ],
    },
    'telos64005': {
        'label': ('TELOS', 'EuLisp Object System / MOP'),
        'ref': 'https://pldb.io/concepts/telos.html',
        'emit': emit_telos,
        'tests': [
            # defclass, reader/accessor, initarg, make
            (
                '(defclass <point> (<object>)\n'
                '  ((x initarg: x: reader: pt-x)\n'
                '   (y initarg: y: accessor: pt-y)))\n'
                '(let ((p (make <point> x: 3 y: 4)))\n'
                '  (pt-y p (+ (pt-y p) 6))\n'
                '  (sformat stdout "~a,~a~%" (pt-x p) (pt-y p)))\n',
                '3,10\n',
            ),
            # defgeneric + inheritance specialization + call-next-method
            (
                '(defclass <animal> (<object>) ((name initarg: name: reader: animal-name)))\n'
                '(defclass <dog> (<animal>) ())\n'
                '(defgeneric speak (a))\n'
                '(defmethod speak ((a <animal>)) (sformat stdout "~a:" (animal-name a)))\n'
                '(defmethod speak ((d <dog>)) (call-next-method) (prin "WOOF\\n"))\n'
                '(speak (make <dog> name: "Rex"))\n',
                'Rex:WOOF\n',
            ),
            # Lisp-1 function + built-in <integer> dispatch
            (
                '(defgeneric tag (v))\n'
                '(defmethod tag ((n <integer>)) (sformat stdout "INT:~a~%" (* n n)))\n'
                '(defmethod tag ((s <string>)) (sformat stdout "STR:~a~%" s))\n'
                '(tag 7)\n(tag "ok")\n',
                'INT:49\nSTR:ok\n',
            ),
            # Lisp-1 higher-order defun + cond
            (
                '(defun apply2 (f x) (f (f x)))\n'
                '(defun inc3 (n) (+ n 3))\n'
                '(print (apply2 inc3 10))\n',
                '16\n',
            ),
        ],
        'bad': [
            '(defgeneric g (x))\n(g 123)\n',
            '(print missing_var)\n',
        ],
    },
    'titan64005': {
        'label': ('titan', 'Statically Typed Lua'),
        'ref': 'https://pldb.io/concepts/titan.html',
        'emit': emit_titan,
        'tests': [
            (
                'local io = import "io"\n'
                'local function fib(n: integer): integer\n'
                '  if n <= 1 then return n end\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                'end\n'
                'io.write("FIB7=" .. tostring(fib(7)) .. "\\n")\n',
                'FIB7=13\n',
            ),
            (
                'local io = import "io"\n'
                'record Vec\n'
                '  x: integer\n'
                '  y: integer\n'
                'end\n'
                'local v = Vec(3, 4)\n'
                'io.write(tostring(v.x * v.x + v.y * v.y) .. "\\n")\n',
                '25\n',
            ),
            (
                'local io = import "io"\n'
                'local s: integer = 0\n'
                'for i = 1, 5 do\n'
                '  s = s + i\n'
                'end\n'
                'io.write(tostring(s) .. "\\n")\n',
                '15\n',
            ),
            (
                'local io = import "io"\n'
                'local xs = {10, 20, 30}\n'
                'io.write(tostring(#xs) .. ":" .. tostring(xs[2]) .. "\\n")\n',
                '3:20\n',
            ),
        ],
        'bad': [
            # Static type mismatch: assigning string to integer
            'local x: integer = "oops"\n',
            'local m = import "missing_mod"\n',
        ],
    },
}

labels = {k: v['label'] for k, v in SPECS.items()}
wrap = {k: v['emit'] for k, v in SPECS.items()}
bad = {k: v['bad'] for k, v in SPECS.items()}


def register(reg):
    for k, spec in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65005a.py', k], spec['tests'], spec['ref'])

