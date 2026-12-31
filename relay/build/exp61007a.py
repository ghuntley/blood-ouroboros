D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_f1(raw):
    left, right = raw.split(D)
    parts = ['proc Main() iff\n']
    for ch in _chunk(left):
        parts.append('Write("' + _esc_dq(ch) + '");\n')
    parts.append('Write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('Write("' + _esc_dq(ch) + '");\n')
    parts.append('end\n')
    return _make_source(raw, ''.join(parts), 'f161007')


def emit_cipl(raw):
    left, right = raw.split(D)
    parts = ['proc main() =\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('result 0;\n')
    return _make_source(raw, ''.join(parts), 'cipl61007')


def emit_col(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '").\n')
    parts.append('write("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), 'col61007')


def emit_dpc(raw):
    left, right = raw.split(D)
    parts = ['int main() {\n']
    for ch in _chunk(left):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('printf("%s", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('printf("%s", "' + _esc_dq(ch) + '");\n')
    parts.append('return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'dpc61007')


def emit_filetab(raw):
    left, right = raw.split(D)
    parts = ['*DETAB EMIT\nC IF 1 = 1 | Y\n']
    for ch in _chunk(left):
        parts.append('A DISPLAY "' + _esc_dq(ch) + '" | X\n')
    parts.append('A DISPLAY "' + D + '" | X\n')
    for ch in _chunk(right):
        parts.append('A DISPLAY "' + _esc_dq(ch) + '" | X\n')
    parts.append('EXIT | X\n')
    return _make_source(raw, ''.join(parts), 'filetab61007')


def emit_gluenail(raw):
    left, right = raw.split(D)
    parts = ['procedure main() {\n']
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'gluenail61007')


def emit_hiq(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'hiq61007')


def emit_kali(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('(display "' + _esc_dq(ch) + '")\n')
    parts.append('(display "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('(display "' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'kali61007')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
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
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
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
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'f161007': emit_f1,
    'cipl61007': emit_cipl,
    'col61007': emit_col,
    'dpc61007': emit_dpc,
    'filetab61007': emit_filetab,
    'gluenail61007': emit_gluenail,
    'hiq61007': emit_hiq,
    'kali61007': emit_kali,
}

SPECS = {
    'f161007': (
        'FormulaOne',
        'Multi-paradigm logic constraint solver, predicates and procedures / CPython WASI',
        'rosettacode.org/wiki/Category:FormulaOne',
        [
            (
                'Colour = Red | Green | Blue\n'
                'pred ValidMap(a, b, c) iff a != b and b != c and a != c;\n'
                'proc Main() iff\n'
                '  solve [x in Colour, y in Colour, z in Colour]\n'
                '  where x == Red and ValidMap(x, y, z)\n'
                '  then\n'
                '    Print(x, ",", y, ",", z);\n'
                '  end\n'
                'end\n',
                'Red,Green,Blue\n',
            ),
            (
                'pred AllEven(a, b) iff all x in 1..2 : (x * 2) % 2 == 0 and a + b == 10;\n'
                'proc Main() iff\n'
                '  solve [a in 1..5, b in 6..8] where AllEven(a, b) and a == 3 then\n'
                '    Print(a * b);\n'
                '  end\n'
                'end\n',
                '21\n',
            ),
            (
                'proc EmitPair(x, y) iff Write(x, ":", y, "\\n"); end\n'
                'proc Main() iff EmitPair("F1", 42); end\n',
                'F1:42\n',
            ),
            (
                emit_f1('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'proc Main() iff solve [x in 1..2] where x == 9 then Print(x); end end\n',
    ),
    'cipl61007': (
        'CIP-L',
        'Munich CIP wide-spectrum algebraic function equations and imperative procedures / CPython WASI',
        'hopl.info/showlanguage.prx?exp=652',
        [
            (
                'func length: List -> Nat;\n'
                'length(nil) = zero;\n'
                'length(cons(x, l)) = succ(length(l));\n'
                'proc main() =\n'
                '  var xs: List := cons(10, cons(20, cons(30, nil)));\n'
                '  writeln("len=", length(xs));\n'
                '  result 0;\n',
                'len=3\n',
            ),
            (
                'proc fact(n: int) =\n'
                '  var acc: int := 1;\n'
                '  while n > 1 do\n'
                '    acc := acc * n;\n'
                '    n := n - 1;\n'
                '  od;\n'
                '  result acc;\n'
                'proc main() =\n'
                '  writeln(fact(5));\n'
                '  result 0;\n',
                '120\n',
            ),
            (
                'proc main() =\n'
                '  var x: int := if 3 < 5 then 42 else 0 fi;\n'
                '  writeln(x);\n'
                '  result 0;\n',
                '42\n',
            ),
            (
                emit_cipl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'undecl(0) = 1;\nproc main() = result 0;\n',
    ),
    'col61007': (
        'COL',
        'Complex Object Language with tuples, sets, data-functions and fixpoint Datalog / CPython WASI',
        'pldb.io/concepts/col.html',
        [
            (
                'class(math, jeremie).\n'
                'class(math, charlotte).\n'
                'class(physics, alice).\n'
                'F(X) :> Y <- class(X, Y).\n'
                'grouped(X, F[X]) <- class(X, Y).\n'
                '?- grouped(X, S).\n',
                'grouped(math, {charlotte, jeremie})\n'
                'grouped(physics, {alice})\n',
            ),
            (
                'edge(a, b).\n'
                'edge(b, c).\n'
                'reach(X, Y) <- edge(X, Y).\n'
                'reach(X, Z) <- edge(X, Y), reach(Y, Z).\n'
                '?- reach(a, Z).\n',
                'reach(a, b)\n'
                'reach(a, c)\n',
            ),
            (
                'pair([1, {a, b}]).\n'
                '?- pair(P).\n',
                'pair([1, {a, b}])\n',
            ),
            (
                emit_col('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '?- undefined_rel(X).\n',
    ),
    'dpc61007': (
        'Dataparallel-C',
        'Hatcher & Quinn SIMD domain declarations, poly variables and parallel reductions / CPython WASI',
        'en.wikipedia.org/wiki/Dataparallel_C',
        [
            (
                'domain [4] vec;\n'
                'int main() {\n'
                '  int [vec] a, b, c;\n'
                '  int total = 0;\n'
                '  domain vec {\n'
                '    a = self + 1;\n'
                '    b = a * 2;\n'
                '    c = a + b;\n'
                '    total += c;\n'
                '  }\n'
                '  printf("sum=%d\\n", total);\n'
                '  return 0;\n'
                '}\n',
                'sum=30\n',
            ),
            (
                'domain [5] grid;\n'
                'int main() {\n'
                '  int [grid] v;\n'
                '  domain grid {\n'
                '    if (self % 2 == 0) {\n'
                '      v = self * 10;\n'
                '    } else {\n'
                '      v = -1;\n'
                '    }\n'
                '  }\n'
                '  printf("%d,%d\\n", v[2], v[3]);\n'
                '  return 0;\n'
                '}\n',
                '20,-1\n',
            ),
            (
                'int main() {\n'
                '  int i, s = 0;\n'
                '  for (i = 1; i <= 4; i++) {\n'
                '    s += i * i;\n'
                '  }\n'
                '  printf("%d\\n", s);\n'
                '  return 0;\n'
                '}\n',
                '30\n',
            ),
            (
                emit_dpc('a"b\\c\nd%s\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd%s\nZ',
            ),
        ],
        'int main() { int [missing_dom] x; return 0; }\n',
    ),
    'filetab61007': (
        'filetab-d',
        'NCC Filetab decision-table conditions, rule columns and actions / CPython WASI',
        'en.wikipedia.org/wiki/Filetab',
        [
            (
                'LET VIP = 0\n'
                'LET AMT = 1500\n'
                '*DETAB OrderDiscount\n'
                'C IF VIP = 1    | Y | N | N\n'
                'C IF AMT > 1000 | - | Y | N\n'
                'A PRINT "HIGH"  | X | . | .\n'
                'A PRINT "STD"   | . | X | .\n'
                'A PRINT "NONE"  | . | . | X\n'
                'EXIT            | X | X | X\n',
                'STD\n',
            ),
            (
                'LET I = 1\n'
                'LET SUM = 0\n'
                '*DETAB LoopSum\n'
                'C IF I <= 4     | Y | N\n'
                'A ADD I TO SUM  | X | .\n'
                'A ADD 1 TO I    | X | .\n'
                'REPEAT          | X | .\n'
                'A PRINT SUM     | . | X\n'
                'EXIT            | . | X\n',
                '10\n',
            ),
            (
                'LET FLAG = 1\n'
                '*DETAB Caller\n'
                'C IF FLAG = 1   | Y\n'
                'A CALL SubTab   | X\n'
                'EXIT            | X\n'
                '*DETAB SubTab\n'
                'C IF FLAG = 1   | Y\n'
                'A PRINT "SUBOK" | X\n'
                'EXIT            | X\n',
                'SUBOK\n',
            ),
            (
                emit_filetab('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '*DETAB Unmatched\nC IF 1 = 0 | Y\nA PRINT "NO" | X\nEXIT | X\n',
    ),
    'gluenail61007': (
        'Glue-Nail',
        'Stanford NAIL! stratified Datalog rules and Glue procedural loops / CPython WASI',
        'pldb.io/concepts/glue-nail.html',
        [
            (
                'parent(ann, bob).\n'
                'parent(bob, cal).\n'
                'ancestor(X, Y) :- parent(X, Y).\n'
                'ancestor(X, Z) :- parent(X, Y), ancestor(Y, Z).\n'
                'procedure main() {\n'
                '  foreach t in ancestor(ann, X) do\n'
                '    writeln(t);\n'
                '  od;\n'
                '}\n',
                '(ann, bob)\n'
                '(ann, cal)\n',
            ),
            (
                'node(a).\n'
                'node(b).\n'
                'node(c).\n'
                'blocked(b).\n'
                'active(X) :- node(X), not blocked(X).\n'
                'procedure main() {\n'
                '  foreach t in active(X) do\n'
                '    writeln(t);\n'
                '  od;\n'
                '}\n',
                '(a)\n'
                '(c)\n',
            ),
            (
                'procedure helper(n) {\n'
                '  if n > 5 then writeln(n * 2); else writeln(n); fi;\n'
                '}\n'
                'procedure main() {\n'
                '  helper(7);\n'
                '}\n',
                '14\n',
            ),
            (
                emit_gluenail('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'bad(X) :- base(X), not missing(Y).\nprocedure main() { write("x"); }\n',
    ),
    'hiq61007': (
        'HiQ',
        'National Instruments HiQ-Script matrix algebra, 1-based indexing and solvers / CPython WASI',
        'pldb.io/concepts/hiq.html',
        [
            (
                'A = [1, 2; 3, 4];\n'
                'B = [5, 6; 7, 8];\n'
                'C = A * B;\n'
                'writeln(C);\n'
                'writeln(det(A));\n',
                '[19, 22; 43, 50]\n'
                '-2\n',
            ),
            (
                'M = [1, 2, 3; 4, 5, 6];\n'
                'T = transpose(M);\n'
                'T[2, 1] = 99;\n'
                'writeln(T[2, 1], ",", T[3, 2]);\n',
                '99,6\n',
            ),
            (
                'I = [2, 0; 0, 3];\n'
                'S = 2 * I;\n'
                'writeln(trace(S));\n',
                '10\n',
            ),
            (
                emit_hiq('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'A = [1, 2]; B = [1, 2; 3, 4]; C = A + B;\n',
    ),
    'kali61007': (
        'Kali',
        'Distributed Scheme with first-class address spaces, proxies and remote-apply / CPython WASI',
        'c2.com/cgi/wiki?KaliScheme',
        [
            (
                '(define worker (make-aspace "node1"))\n'
                '(define factor 6)\n'
                '(display (remote-apply worker (lambda (x) (* x factor)) 7))\n'
                '(newline)\n',
                '42\n',
            ),
            (
                '(define a1 (make-aspace "alpha"))\n'
                '(define p (make-proxy 99))\n'
                '(display (proxy-creator p))\n'
                '(display ":")\n'
                '(display (remote-apply a1 (lambda (px) (+ (proxy-local-ref px) 1)) p))\n'
                '(newline)\n',
                'root:100\n',
            ),
            (
                '(define (fact n)\n'
                '  (if (= n 0) 1 (* n (fact (- n 1)))))\n'
                '(display (fact 5))\n'
                '(newline)\n',
                '120\n',
            ),
            (
                emit_kali('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '(remote-apply 123 (lambda (x) x) 1)\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp61007a.py', k], tests, ref)
