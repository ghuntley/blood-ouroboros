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


def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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


def emit_flow9(raw):
    left, right = raw.split(D)
    parts = ['import runtime;\nmain() {\n']
    for ch in _chunk(left):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('  puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'flow965012')


def emit_mun(raw):
    left, right = raw.split(D)
    parts = ['pub fn main() {\n']
    for ch in _chunk(left):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('  print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  print("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'mun65012')


def emit_styx(raw):
    left, right = raw.split(D)
    parts = ['unit emit;\nfunction main(): s32 {\n']
    for ch in _chunk(left):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('  puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('  return 0;\n}\n')
    return _make_source(raw, ''.join(parts), 'styx65012')


def emit_topshell(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Console.write "' + _esc_dq(ch) + '"\n')
    parts.append('Console.write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('Console.write "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'topshell65012')


def emit_holyc(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('"%s", "' + _esc_dq(ch) + '";\n')
    parts.append('"%s", "' + D + '";\n')
    for ch in _chunk(right):
        parts.append('"%s", "' + _esc_dq(ch) + '";\n')
    return _make_source(raw, ''.join(parts), 'holyc65012')


def emit_beta(raw):
    left, right = raw.split(D)
    parts = ['(#\ndo\n']
    for ch in _chunk(left):
        parts.append("  '" + _esc_sq(ch) + "' -> putText;\n")
    parts.append("  '" + D + "' -> putText;\n")
    for ch in _chunk(right):
        parts.append("  '" + _esc_sq(ch) + "' -> putText;\n")
    parts.append('#)\n')
    return _make_source(raw, ''.join(parts), 'beta65012')


def emit_viennaf(raw):
    left, right = raw.split(D)
    parts = ['PROGRAM EMIT\nIMPLICIT NONE\n']
    for ch in _chunk(left):
        parts.append('WRITE(*, "(A)", ADVANCE="NO") "' + _esc_dq(ch) + '"\n')
    parts.append('WRITE(*, "(A)", ADVANCE="NO") "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('WRITE(*, "(A)", ADVANCE="NO") "' + _esc_dq(ch) + '"\n')
    parts.append('END PROGRAM EMIT\n')
    return _make_source(raw, ''.join(parts), 'viennaf65012')


def dyn(d, k=None):
    assert d.isascii()
    if k == 'beta65012':
        return _esc_sq(d)
    return _esc_dq(d)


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
    'flow965012': emit_flow9,
    'mun65012': emit_mun,
    'styx65012': emit_styx,
    'topshell65012': emit_topshell,
    'holyc65012': emit_holyc,
    'beta65012': emit_beta,
    'viennaf65012': emit_viennaf,
}

SPECS = {
    'flow965012': (
        'Flow9',
        'Area9 ML-family functional UI language (structs, union ::=, switch pattern match, fold/map, println) / CPython WASI',
        'github.com/area9innovation/flow9',
        [
            (
                "import runtime;\n"
                "struct Circle { radius : int; }\n"
                "struct Rect { w : int; h : int; }\n"
                "type Shape ::= Circle, Rect;\n"
                "area(s : Shape) -> int {\n"
                "  switch (s) {\n"
                "    Circle(r): r * r * 3;\n"
                "    Rect(w, h): w * h;\n"
                "  }\n"
                "}\n"
                "main() {\n"
                "  println(i2s(area(Circle(2))) + \":\" + i2s(area(Rect(4, 5))));\n"
                "}\n",
                "12:20\n",
            ),
            (
                "import runtime;\n"
                "main() {\n"
                "  xs = [1, 2, 3, 4, 5];\n"
                "  evens = filter(xs, \\x -> (x % 2) == 0);\n"
                "  doubled = map(evens, \\x -> x * 10);\n"
                "  tot = fold(doubled, 0, \\acc, x -> acc + x);\n"
                "  println(\"SUM=\" + i2s(tot));\n"
                "}\n",
                "SUM=60\n",
            ),
            (
                "import runtime;\n"
                "main() {\n"
                "  counter = ref 5;\n"
                "  counter := ^counter * 3;\n"
                "  println(^counter);\n"
                "}\n",
                "15\n",
            ),
            (
                emit_flow9('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "import runtime;\nmain() { println(missing_var); }\n",
            "import runtime;\nmain() { x = 1 / 0; }\n",
            "struct Bad(x : int\n",
        ],
    ),
    'mun65012': (
        'mun-lang',
        'Mun statically-typed Rust-inspired hot-reloading language (struct(gc/value), pub fn, let mut, loop) / CPython WASI',
        'github.com/mun-lang/mun',
        [
            (
                "struct(gc) Node { value: i32 }\n"
                "struct(value) Pair { a: i32, b: i32 }\n"
                "pub fn bump(n: Node, d: i32) {\n"
                "  n.value += d;\n"
                "}\n"
                "pub fn main() {\n"
                "  let n = Node { value: 10 };\n"
                "  bump(n, 5);\n"
                "  let p = Pair { a: n.value, b: 3 };\n"
                "  println(p.a + p.b);\n"
                "}\n",
                "18\n",
            ),
            (
                "pub fn fib(n: i32) -> i32 {\n"
                "  if n <= 1 { return n; }\n"
                "  let mut a = 0;\n"
                "  let mut b = 1;\n"
                "  let mut i = 2;\n"
                "  while i <= n {\n"
                "    let t = a + b;\n"
                "    a = b;\n"
                "    b = t;\n"
                "    i += 1;\n"
                "  }\n"
                "  b\n"
                "}\n"
                "pub fn main() {\n"
                "  println(fib(7));\n"
                "}\n",
                "13\n",
            ),
            (
                "pub fn main() {\n"
                "  let mut k = 0;\n"
                "  let res = loop {\n"
                "    k += 1;\n"
                "    if k == 4 { break k * 10; }\n"
                "  };\n"
                "  println(res);\n"
                "}\n",
                "40\n",
            ),
            (
                emit_mun('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "pub fn main() { let x = 5; x = 6; }\n",
            "pub fn main() { println(1 / 0); }\n",
            "pub fn main( { }\n",
        ],
    ),
    'styx65012': (
        'Styx',
        'Styx systems language (unit, var, struct, enum, function, foreach, switch, printf/puts) / CPython WASI',
        'gitlab.com/styx-lang/styx',
        [
            (
                "unit demo.app;\n"
                "enum Color { Red = 1, Green, Blue }\n"
                "struct Vec2 { s32 x; s32 y; }\n"
                "function dot(Vec2 a, Vec2 b): s32 {\n"
                "  return a.x * b.x + a.y * b.y;\n"
                "}\n"
                "function main(): s32 {\n"
                "  var Vec2 u = Vec2(3, 4);\n"
                "  var Vec2 v = Vec2(2, Color.Blue);\n"
                "  printf(\"DOT=%d\\n\", dot(u, v));\n"
                "  return 0;\n"
                "}\n",
                "DOT=18\n",
            ),
            (
                "unit demo.loops;\n"
                "function main(): s32 {\n"
                "  var s32 acc = 0;\n"
                "  foreach s32 i in 1..5 {\n"
                "    switch i {\n"
                "      case 2: acc += 20; break;\n"
                "      else { acc += i; }\n"
                "    }\n"
                "  }\n"
                "  printf(\"ACC=%d\\n\", acc);\n"
                "  return 0;\n"
                "}\n",
                "ACC=28\n",
            ),
            (
                "unit demo.glob;\n"
                "var s32 counter = 10;\n"
                "function bump(s32 k) { counter += k; }\n"
                "function main(): s32 {\n"
                "  bump(32);\n"
                "  printf(\"C=%d\\n\", counter);\n"
                "  return 0;\n"
                "}\n",
                "C=42\n",
            ),
            (
                emit_styx('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "function main(): s32 { return 0; }\n",
            "unit bad;\nfunction main(): s32 { undeclared = 1; return 0; }\n",
            "unit bad;\nfunction main(): s32 { return 1 / 0; }\n",
        ],
    ),
    'topshell65012': (
        'topshell',
        'TopShell purely functional reactive scripting (|>, ->, records, List/String ops, ? ;) / CPython WASI',
        'github.com/topshell-language/topshell',
        [
            (
                "nums = [1, 2, 3, 4, 5]\n"
                "res = nums |> List.filter (x -> x > 2) |> List.map (x -> x * 10) |> List.fold (a -> b -> a + b) 0\n"
                "Console.writeLine res\n",
                "120\n",
            ),
            (
                "txt = \"alpha\\n\\nbeta\\ngamma\"\n"
                "words = String.lines txt |> List.filter (s -> s != \"\") |> List.map (s -> \"[\" + s + \"]\")\n"
                "Console.writeLine (String.join \",\" words)\n",
                "[alpha],[beta],[gamma]\n",
            ),
            (
                "rec = {name: \"Top\", score: 85}\n"
                "grade = rec.score >= 80 ? \"PASS\" ; \"FAIL\"\n"
                "Console.writeLine (rec.name + \":\" + grade)\n",
                "Top:PASS\n",
            ),
            (
                emit_topshell('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "Console.writeLine missing_sym\n",
            "x = 10 / 0\n",
            "Console.write \"unclosed\n",
        ],
    ),
    'holyc65012': (
        'HolyC',
        'TempleOS HolyC (U0/I64, bare string auto-Print, switch case:/range/start:/end:, chained cmp) / CPython WASI',
        'en.wikipedia.org/wiki/TempleOS#HolyC',
        [
            (
                "U0 Check(I64 v) {\n"
                "  switch (v) {\n"
                "    case: \"Z\"; break;\n"
                "    case: \"O\"; break;\n"
                "    case 2...4: \"R\"; break;\n"
                "    start:\n"
                "      \"S:\";\n"
                "    case 5: \"5\"; break;\n"
                "    end:\n"
                "    default: \"D\"; break;\n"
                "  }\n"
                "}\n"
                "U0 Main() {\n"
                "  I64 i;\n"
                "  for (i = 0; i < 7; i++) Check(i);\n"
                "  \"\\n\";\n"
                "}\n"
                "Main;\n",
                "ZORRRS:5D\n",
            ),
            (
                "I64 InRange(I64 x, I64 k=2) {\n"
                "  if (10 <= x <= 20) return x * k;\n"
                "  return 0;\n"
                "}\n"
                "\"%d:%d\\n\", InRange(15), InRange(5);\n",
                "30:0\n",
            ),
            (
                "class Box { I64 w; I64 h; };\n"
                "Box b;\n"
                "b.w = 6; b.h = 7;\n"
                "\"AREA=%d\\n\", b.w * b.h;\n",
                "AREA=42\n",
            ),
            (
                emit_holyc('a"b%c\\d\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b%c\\d\nZ',
            ),
        ],
        [
            "\"%d\", missing_id;\n",
            "I64 x = 5 / 0;\n",
            "U0 Bad() { \"unclosed;\n",
        ],
    ),
    'beta65012': (
        'Beta',
        'Mjolner BETA object-oriented language (unified (# #) patterns, enter/do/exit, INNER, ->) / CPython WASI',
        'rosettacode.org/wiki/Category:BETA',
        [
            (
                "(#\n"
                "  Account: (#\n"
                "    balance: @integer;\n"
                "  enter balance\n"
                "  do 'A:' -> putText; INNER;\n"
                "  #);\n"
                "  Savings: Account (#\n"
                "    rate: @integer;\n"
                "  enter rate\n"
                "  do balance + rate -> putInt; newline;\n"
                "  #);\n"
                "  s: @Savings;\n"
                "do\n"
                "  (5, 100) -> s;\n"
                "#)\n",
                "A:105\n",
            ),
            (
                "(#\n"
                "  Calc: (#\n"
                "    a, b, r: @integer;\n"
                "  enter (a, b)\n"
                "  do a * b -> r;\n"
                "  exit r\n"
                "  #);\n"
                "  ans: @integer;\n"
                "do\n"
                "  (6, 7) -> Calc -> ans;\n"
                "  ans -> putInt; newline;\n"
                "#)\n",
                "42\n",
            ),
            (
                "(#\n"
                "  tot: @integer;\n"
                "do\n"
                "  0 -> tot;\n"
                "  (for i: 4 repeat tot + i -> tot; for);\n"
                "  tot -> putInt; newline;\n"
                "#)\n",
                "10\n",
            ),
            (
                emit_beta("a'b\\c\nd\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\\c\nd\nZ",
            ),
        ],
        [
            "(# do unknown_var -> putInt; #)\n",
            "(# do 5 div 0 -> putInt; #)\n",
            "(# do 'unclosed\n",
        ],
    ),
    'viennaf65012': (
        'Vienna Fortran',
        'Univ. of Vienna data-parallel Fortran (!VF$ PROCESSORS/DIST/ALIGN/INDEPENDENT, DO/IF/WRITE) / CPython WASI',
        'pldb.io/concepts/vienna-fortran.html',
        [
            (
                "PROGRAM VECADD\n"
                "IMPLICIT NONE\n"
                "INTEGER, PARAMETER :: N = 4\n"
                "INTEGER :: A(N), B(N), C(N)\n"
                "!VF$ PROCESSORS P(2)\n"
                "!VF$ DIST A(BLOCK) ONTO P\n"
                "!VF$ ALIGN B(i) WITH A(i)\n"
                "!VF$ ALIGN C(i) WITH A(i)\n"
                "INTEGER :: i, SUMV\n"
                "!VF$ INDEPENDENT\n"
                "DO i = 1, N\n"
                "  B(i) = i\n"
                "  C(i) = i * 2\n"
                "  A(i) = B(i) + C(i)\n"
                "END DO\n"
                "SUMV = 0\n"
                "DO i = 1, N\n"
                "  SUMV = SUMV + A(i)\n"
                "END DO\n"
                "PRINT *, SUMV\n"
                "END PROGRAM VECADD\n",
                "30\n",
            ),
            (
                "PROGRAM MAT\n"
                "IMPLICIT NONE\n"
                "INTEGER :: G(2, 2)\n"
                "!VF$ PROCESSORS P(2, 2)\n"
                "!VF$ DIST G(CYCLIC, CYCLIC) ONTO P\n"
                "INTEGER :: r, c\n"
                "DO r = 1, 2\n"
                "  DO c = 1, 2\n"
                "    G(r, c) = r * 10 + c\n"
                "  END DO\n"
                "END DO\n"
                "IF (G(2, 1) .EQ. 21) THEN\n"
                "  PRINT *, G(2, 1), G(2, 2)\n"
                "ELSE\n"
                "  PRINT *, 0\n"
                "END IF\n"
                "END PROGRAM MAT\n",
                "21 22\n",
            ),
            (
                "PROGRAM COND\n"
                "IMPLICIT NONE\n"
                "INTEGER :: x\n"
                "x = 7\n"
                "IF (MOD(x, 2) .EQ. 1) THEN\n"
                "  WRITE(*, \"(A)\", ADVANCE=\"NO\") \"ODD\"\n"
                "ELSE\n"
                "  WRITE(*, \"(A)\", ADVANCE=\"NO\") \"EVEN\"\n"
                "END IF\n"
                "END PROGRAM COND\n",
                "ODD",
            ),
            (
                emit_viennaf('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "PROGRAM BAD\nIMPLICIT NONE\n!VF$ DIST MISSING(BLOCK) ONTO P\nEND PROGRAM BAD\n",
            "PROGRAM BAD2\nIMPLICIT NONE\nPRINT *, UNDECLARED\nEND PROGRAM BAD2\n",
            "PROGRAM BAD3\nDO i = 1, 3\nEND PROGRAM BAD3\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65012a.py', k], tests, ref)
