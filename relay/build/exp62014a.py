"""Build module for exp620/a14: 8 verified languages from part14.csv."""

from __future__ import annotations

import json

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


def _make_source(code: str, raw: str) -> Source:
    if not code.isascii():
        raise ValueError('Generated source is not ASCII')
    if code.count(D) != 1:
        raise ValueError(f'Expected 1 {D} marker, got {code.count(D)}')
    src = Source(code)
    src.raw = raw
    return src


def _split_raw(raw: str) -> tuple[str, str]:
    if not isinstance(raw, str) or not raw.isascii():
        raise ValueError('raw must be an ASCII str')
    if raw.count(D) != 1:
        raise ValueError(f'raw must contain {D} exactly once')
    return raw.split(D, 1)


def emit_laning(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'PRINT "{_esc_dq(c)}"' for c in _chunk(left)]
    lines.append(f'PRINT "{D}"')
    lines.extend(f'PRINT "{_esc_dq(c)}"' for c in _chunk(right))
    lines.append('STOP')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_linoleum(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['programme']
    lines.extend(f'  print "{_esc_dq(c)}";' for c in _chunk(left))
    lines.append(f'  print "{D}";')
    lines.extend(f'  print "{_esc_dq(c)}";' for c in _chunk(right))
    lines.append('  end;')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_minopt(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'printf("{_esc_dq(c)}");' for c in _chunk(left)]
    lines.append(f'printf("{D}");')
    lines.extend(f'printf("{_esc_dq(c)}");' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_opp(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['int main() {']
    lines.extend(f'  printf("%s", "{_esc_dq(c)}");' for c in _chunk(left))
    lines.append(f'  printf("%s", "{D}");')
    lines.extend(f'  printf("%s", "{_esc_dq(c)}");' for c in _chunk(right))
    lines.append('  return 0;\n}')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_p3l(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = ['pipe main in() out()', '  seq emit_stage in() out()']
    lines.extend(f'    printf("%s", "{_esc_dq(c)}");' for c in _chunk(left))
    lines.append(f'    printf("%s", "{D}");')
    lines.extend(f'    printf("%s", "{_esc_dq(c)}");' for c in _chunk(right))
    lines.append('  end seq\nend pipe')
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_parulel(raw: str) -> Source:
    left, right = _split_raw(raw)
    args = [f'"{_esc_dq(c)}"' for c in _chunk(left)]
    args.append(f'"{D}"')
    args.extend(f'"{_esc_dq(c)}"' for c in _chunk(right))
    code = f'RULE emit: IF (TRUE) THEN (PRINT({", ".join(args)}));\n'
    return _make_source(code, raw)


def emit_refine(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'write("{_esc_dq(c)}");' for c in _chunk(left)]
    lines.append(f'write("{D}");')
    lines.extend(f'write("{_esc_dq(c)}");' for c in _chunk(right))
    return _make_source('\n'.join(lines) + '\n', raw)


def emit_robotic(raw: str) -> Source:
    left, right = _split_raw(raw)
    lines = [f'set "fwrite" "{_esc_dq(c)}"' for c in _chunk(left)]
    lines.append(f'set "fwrite" "{D}"')
    lines.extend(f'set "fwrite" "{_esc_dq(c)}"' for c in _chunk(right))
    lines.append('end')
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
    'laning62014': {
        'label': ('Laning and Zierler system', 'Interpreted / Algebraic'),
        'ref': 'https://en.wikipedia.org/wiki/Laning_and_Zierler_system',
        'emit': emit_laning,
        'tests': [
            # Test 1: juxtaposition multiplication + multiplication binds tighter than division
            (
                'x = 2\ny = 3\nz = 2x + y^2\nw = x^4 / 2 * 2 * 2\nPRINT z, w\nSTOP\n',
                '13.0000 2.0000\n',
            ),
            # Test 2: CP conditional branch (loop summing 1..5 using negative check)
            (
                's = 0\nn = 1\n1 s = s + n\nn = n + 1\nt = n - 6\nCP 1\nPRINT s\nSTOP\n',
                '15.0000\n',
            ),
            # Test 3: built-in Whirlwind functions F1..F6 (cos(0), sqrt(9), abs(-7))
            (
                'a = F2(0)\nb = F4(9)\nc = F6(-7)\nPRINT a, b, c\nSTOP\n',
                '1.0000 3.0000 7.0000\n',
            ),
            # Test 4: subscripted array a|i and string output
            (
                'i = 1\na|i = 42\na|2 = a|1 + 8\nPRINT a|2\nPRINT "DONE\\n"\nSTOP\n',
                '50.0000\nDONE\n',
            ),
        ],
        'bad': [
            'PRINT u\nSTOP\n',
            'CP 99\nSTOP\n',
            'x = \nSTOP\n',
        ],
    },
    'linoleum62014': {
        'label': ('Linoleum (L.in.oleum)', 'Low-level / Assembler'),
        'ref': 'https://pldb.io/concepts/linoleum.html',
        'emit': emit_linoleum,
        'tests': [
            # Test 1: constants, registers A/B, ALU & comments
            (
                'constants\n  ten = 10;\n  five = 5;\n'
                'programme\n  ( compute ten * 3 + five )\n'
                '  A = ten;\n  A * 3;\n  A + five;\n  println A;\n  end;\n',
                '35\n',
            ),
            # Test 2: variables, memory indirect [ptr], and loop via ? cond -> label
            (
                'variables\n  sum = 0;\n  i = 1;\n'
                'programme\n'
                '  "loop"\n'
                '    A = [sum];\n    A + [i];\n    [sum] = A;\n'
                '    [i] + 1;\n'
                '    ? [i] <= 5 -> "loop";\n'
                '  println [sum];\n  end;\n',
                '15\n',
            ),
            # Test 3: subroutine call => and return end;
            (
                'programme\n  B = 7;\n  => "sq";\n  println B;\n  end;\n'
                '  "sq"\n    B * B;\n    end;\n',
                '49\n',
            ),
            # Test 4: bitwise shift / mask ops
            (
                'programme\n  A = 3;\n  A << 4;\n  A | 5;\n  println A;\n  end;\n',
                '53\n',
            ),
        ],
        'bad': [
            'programme\n  -> "missing";\n  end;\n',
            'programme\n  (unclosed comment\n  end;\n',
        ],
    },
    'minopt62014': {
        'label': ('MINOPT', 'Optimization / Modeling'),
        'ref': 'https://pldb.io/concepts/minopt.html',
        'emit': emit_minopt,
        'tests': [
            # Test 1: Two-phase LP maximization: max 3x + 5y s.t. x<=4, 2y<=12, 3x+2y<=18
            (
                'declarations\n  positive variables x, y;\n  variables obj;\n'
                'equations\n  def, c1, c2, c3;\n'
                'model lp1\n'
                '  def.. obj =e= 3*x + 5*y;\n'
                '  c1.. x <= 4;\n'
                '  c2.. 2*y <= 12;\n'
                '  c3.. 3*x + 2*y <= 18;\n'
                'solve lp1 maximizing obj using lp;\n',
                'SOLVE lp1 (LP)\nx = 2.0000\ny = 6.0000\nobj = 36.0000\nObjective: 36.0000\n',
            ),
            # Test 2: MILP 0-1 knapsack with binary variables
            (
                'declarations\n  binary variables b1, b2, b3;\n  variables obj;\n'
                'equations\n  def, cap;\n'
                'model knap\n'
                '  def.. obj =e= 6*b1 + 5*b2 + 4*b3;\n'
                '  cap.. 4*b1 + 3*b2 + 2*b3 <= 5;\n'
                'solve knap maximizing obj using milp;\n',
                'SOLVE knap (MILP)\nb1 = 0.0000\nb2 = 1.0000\nb3 = 1.0000\nobj = 9.0000\nObjective: 9.0000\n',
            ),
            # Test 3: LP minimization with >= constraints
            (
                'declarations\n  positive variables x, y;\n  variables obj;\n'
                'equations\n  def, c1;\n'
                'model lpmin\n'
                '  def.. obj =e= 2*x + 3*y;\n'
                '  c1.. x + y >= 4;\n'
                'solve lpmin minimizing obj using lp;\n',
                'SOLVE lpmin (LP)\nx = 4.0000\ny = 0.0000\nobj = 8.0000\nObjective: 8.0000\n',
            ),
            # Test 4: parameters + MINLP integer nonlinear optimization
            (
                'declarations\n  parameters target = 5;\n'
                '  integer variables k;\n  variables obj;\n'
                'equations\n  def, bnd;\n'
                'model nl1\n'
                '  def.. obj =e= (k - target)^2 + 1;\n'
                '  bnd.. k >= 0;\n'
                'solve nl1 minimizing obj using minlp;\n',
                'SOLVE nl1 (MINLP)\nk = 5.0000\nobj = 1.0000\nObjective: 1.0000\n',
            ),
        ],
        'bad': [
            'declarations\n  positive variables x;\n  variables obj;\n'
            'equations\n  def, c1, c2;\n'
            'model inf\n'
            '  def.. obj =e= x;\n  c1.. x <= 1;\n  c2.. x >= 5;\n'
            'solve inf minimizing obj using lp;\n',
            'model broken\n  bad_eq.. x <= 1;\n',
        ],
    },
    'opp62014': {
        'label': ('O++', 'Persistent / Object-Oriented'),
        'ref': 'https://pldb.io/concepts/opp.html',
        'emit': emit_opp,
        'tests': [
            # Test 1: create, persistent cluster, pnew, for (p in Cluster) suchthat (cond)
            (
                'class Item {\npublic:\n  int id;\n  int qty;\n};\n'
                'int main() {\n'
                '  create(Item);\n'
                '  persistent Item *a = pnew Item(1, 4);\n'
                '  persistent Item *b = pnew Item(2, 12);\n'
                '  persistent Item *c = pnew Item(3, 9);\n'
                '  for (p in Item) suchthat (p->qty >= 9) {\n'
                '    printf("%d:%d ", p->id, p->qty);\n'
                '  }\n'
                '  printf("\\n");\n  return 0;\n}\n',
                '2:12 3:9 \n',
            ),
            # Test 2: methods + constructor + mutation across persistence
            (
                'class Acc {\npublic:\n  int val;\n'
                '  Acc(int v) { val = v; }\n'
                '  int add(int d) { val = val + d; return val; }\n'
                '};\n'
                'int main() {\n'
                '  create(Acc);\n'
                '  persistent Acc *x = pnew Acc(10);\n'
                '  x->add(7);\n'
                '  for (a in Acc) printf("%d\\n", a->val);\n'
                '  return 0;\n}\n',
                '17\n',
            ),
            # Test 3: destroy cluster and recreate
            (
                'class Node {\npublic:\n  int k;\n};\n'
                'int main() {\n'
                '  create(Node);\n'
                '  pnew Node(100);\n'
                '  destroy(Node);\n'
                '  create(Node);\n'
                '  pnew Node(42);\n'
                '  for (n in Node) printf("%d\\n", n->k);\n'
                '  return 0;\n}\n',
                '42\n',
            ),
            # Test 4: recursive helper function + C for-loop
            (
                'int fact(int n) {\n'
                '  if (n <= 1) return 1;\n'
                '  return n * fact(n - 1);\n'
                '}\n'
                'int main() {\n'
                '  int s = 0;\n'
                '  for (int i = 1; i <= 4; i++) s = s + fact(i);\n'
                '  printf("%d\\n", s);\n  return 0;\n}\n',
                '33\n',
            ),
        ],
        'bad': [
            'class A { public: int x; };\nint main() { pnew A(1); return 0; }\n',
            'int helper() { return 1; }\n',
        ],
    },
    'p3l62014': {
        'label': ('P3L', 'Parallel / Skeleton'),
        'ref': 'https://pldb.io/concepts/p3l.html',
        'emit': emit_p3l,
        'tests': [
            # Test 1: pipe -> map -> reduce skeleton pipeline
            (
                'stream s = [[1, 2, 3, 4]];\n'
                'pipe main in(s) out(res)\n'
                '  map dbl in(x) out(y)\n'
                '    seq w in(x) out(y)\n'
                '      emit(x * x);\n'
                '    end seq\n'
                '  end map\n'
                '  reduce sum_r in(a, b) out(c)\n'
                '    seq r in(a, b) out(c)\n'
                '      emit(a + b);\n'
                '    end seq\n'
                '  end reduce\n'
                '  seq sink in(v) out()\n'
                '    printf("%d\\n", v);\n'
                '  end seq\n'
                'end pipe\n',
                '30\n',
            ),
            # Test 2: farm skeleton processing stream elements across 2 workers
            (
                'stream nums = [2, 3, 5];\n'
                'pipe main in(nums) out()\n'
                '  farm f in(x) out(y)\n'
                '    worker w in(x) out(y)\n'
                '      emit(x * 10 + 1);\n'
                '    end worker\n'
                '  end farm\n'
                '  seq out_s in(v) out()\n'
                '    printf("%d ", v);\n'
                '  end seq\n'
                'end pipe\n',
                '21 31 51 ',
            ),
            # Test 3: conditional filtering inside seq stage (odd numbers only)
            (
                'stream xs = [1, 2, 3, 4, 5, 6];\n'
                'pipe main in(xs) out()\n'
                '  seq filt in(x) out(y)\n'
                '    if (x % 2 == 1) {\n'
                '      emit(x);\n'
                '    }\n'
                '  end seq\n'
                '  seq pr in(v) out()\n'
                '    printf("%d,", v);\n'
                '  end seq\n'
                'end pipe\n',
                '1,3,5,',
            ),
            # Test 4: standalone zero-input seq stage producing output
            (
                'pipe main in() out()\n'
                '  seq gen in() out()\n'
                '    printf("%s:%d\\n", "P3L", 7 * 6);\n'
                '  end seq\n'
                'end pipe\n',
                'P3L:42\n',
            ),
        ],
        'bad': [
            'stream s = [1, 2];\n',
            'pipe main in(s) out() seq a in(x) out() emit(missing_var); end seq end pipe\n',
        ],
    },
    'parulel62014': {
        'label': ('PARULEL', 'Parallel / Rule-Based'),
        'ref': 'https://doi.org/10.1016/0743-7315(91)90112-M',
        'emit': emit_parulel,
        'tests': [
            # Test 1: transitive closure via parallel rule firing
            (
                'edge(1, 2);\nedge(2, 3);\nedge(3, 4);\n'
                'RULE base: IF (edge(?X, ?Y)) THEN (INSERT(path(?X, ?Y)));\n'
                'RULE trans: IF (path(?X, ?Z), edge(?Z, ?Y)) THEN (INSERT(path(?X, ?Y)));\n'
                'RULE done: IF (path(1, 4)) THEN (PRINT("REACH_1_4\\n"));\n',
                'REACH_1_4\n',
            ),
            # Test 2: SEQUENTIAL metarule priority ordering + RETRACT
            (
                'METARULE order: PRIORITY FIRE SEQUENTIAL;\n'
                'task("low");\ntask("high");\n'
                'RULE r_hi (10): IF (task("high")) THEN (RETRACT(task("high")), PRINT("H "));\n'
                'RULE r_lo (1): IF (task("low"), NOT(task("high"))) THEN (RETRACT(task("low")), PRINT("L\\n"));\n',
                'H L\n',
            ),
            # Test 3: arithmetic comparisons in IF + variable binding
            (
                'item("a", 3);\nitem("b", 8);\nitem("c", 12);\n'
                'RULE big: IF (item(?N, ?V), ?V >= 8) THEN (PRINT(?N, "=", ?V, ";"));\n',
                'b=8;c=12;',
            ),
            # Test 4: PARALLEL synchronous firing of multiple non-conflicting matches
            (
                'METARULE sync: PARALLEL FIRE PARALLEL;\n'
                'node(1);\nnode(2);\n'
                'RULE mark: IF (node(?X)) THEN (INSERT(done(?X)), PRINT(?X));\n',
                '12',
            ),
        ],
        'bad': [
            'edge(1, 2);\n',
            'RULE broken: IF (x(?A) THEN (PRINT(?A));\n',
        ],
    },
    'refine62014': {
        'label': ('Refine', 'Specification / Transformation'),
        'ref': 'https://en.wikipedia.org/wiki/Knowledge_Based_Software_Assistant',
        'emit': emit_refine,
        'tests': [
            # Test 1: sets, set comprehensions, and universal quantifier fa
            (
                'var S := {1, 2, 3, 4, 5, 6};\n'
                'var evens := { x * x | x in S & x mod 2 = 0 };\n'
                'var ok := fa(y in evens) y mod 4 = 0;\n'
                'writeln(evens, " ", ok);\n',
                '{4, 16, 36} true\n',
            ),
            # Test 2: finite maps, domain, range, and map application
            (
                'var m := {"a" -> 10, "b" -> 25};\n'
                'writeln(m("a") + m("b"), " ", size(domain(m)));\n',
                '35 2\n',
            ),
            # Test 3: transform rules + let + recursion in defop
            (
                'transform simplify(x) = if x < 0 then 0 | if x > 10 then 10 | x;\n'
                'defop fact(n) = if n <= 1 then 1 else n * fact(n - 1);\n'
                'let (a = simplify(-3), b = simplify(5), c = simplify(99)) '
                'writeln(a, ":", b, ":", c, ":", fact(b));\n',
                '0:5:10:120\n',
            ),
            # Test 4: sequences, ranges, ex quantifier, and set union/intersect
            (
                'var xs := [1..5];\n'
                'var A := {1, 2, 3};\nvar B := {2, 3, 4};\n'
                'writeln(head(xs), ":", size(tail(xs)), ":", (A intersect B), ":", ex(z in B) z = 4);\n',
                '1:4:{2, 3}:true\n',
            ),
        ],
        'bad': [
            'writeln(undefined_sym);\n',
            'var s := "unterminated;\n',
        ],
    },
    'robotic62014': {
        'label': ('Robotic', 'Game Scripting / Imperative'),
        'ref': 'https://rosettacode.org/wiki/Category:Robotic',
        'emit': emit_robotic,
        'tests': [
            # Test 1: counters, inc, multiply, if/goto loop, &counter& interpolation
            (
                'set "sum" 0\n'
                'set "i" 1\n'
                ': "top"\n'
                'inc "sum" "i"\n'
                'inc "i" 1\n'
                'if "i" <= 5 then "top"\n'
                '* "SUM=&sum&"\n'
                'end\n',
                'SUM=15\n',
            ),
            # Test 2: loop start .. loop for N with &loopcount& and (\'expr\') evaluation
            (
                'loop start\n'
                'set "fwrite" "(&loopcount&)"\n'
                'loop for 3\n'
                '* ""\n'
                'end\n',
                '(0)(1)(2)(3)\n',
            ),
            # Test 3: arithmetic commands divide, modulo, dec and comment dot lines
            (
                '. "Arithmetic test"\n'
                'set "x" 23\n'
                'multiply "x" 2\n'
                'dec "x" 5\n'
                'divide "x" 4\n'
                '* "x=&x&"\n'
                'end\n',
                'x=10\n',
            ),
            # Test 4: string variable + string conditional
            (
                'set "$tag" "OK"\n'
                'if string "&$tag&" = "OK" then "good"\n'
                '* "BAD"\n'
                'end\n'
                ': "good"\n'
                '* "GOOD:&$tag&"\n'
                'end\n',
                'GOOD:OK\n',
            ),
        ],
        'bad': [
            'goto "missing_label"\nend\n',
            'unknown_cmd 123\nend\n',
        ],
    },
}

labels = {k: v['label'] for k, v in SPECS.items()}
wrap = {k: v['emit'] for k, v in SPECS.items()}
bad = {k: v['bad'] for k, v in SPECS.items()}


def register(reg):
    for k, spec in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp62014a.py', k], spec['tests'], spec['ref'])
