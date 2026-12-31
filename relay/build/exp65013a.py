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


def emit_gura(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    parts.append('print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'gura65013')


def emit_inko(raw):
    left, right = raw.split(D)
    parts = [
        'import std.stdio (Stdout)\n',
        'class async Main {\n',
        '  fn async main {\n',
        '    let out = Stdout.new\n',
    ]
    for ch in _chunk(left):
        parts.append("    out.write('" + _esc_sq(ch) + "')\n")
    parts.append("    out.write('" + D + "')\n")
    for ch in _chunk(right):
        parts.append("    out.write('" + _esc_sq(ch) + "')\n")
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'inko65013')


def emit_lisp2(raw):
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('  PRIN1("' + _esc_dq(ch) + '");')
    stmts.append('  PRIN1("' + D + '");')
    for ch in _chunk(right):
        stmts.append('  PRIN1("' + _esc_dq(ch) + '");')
    text = 'BEGIN\n' + '\n'.join(stmts) + '\nEND;\n'
    return _make_source(raw, text, 'lisp265013')


def emit_muon(raw):
    left, right = raw.split(D)
    parts = ['main() {\n']
    for ch in _chunk(left):
        parts.append('\tStdout.write("' + _esc_dq(ch) + '")\n')
    parts.append('\tStdout.write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('\tStdout.write("' + _esc_dq(ch) + '")\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'muon65013')


def _emit_pascals_half(text, out):
    n = len(text)
    i = 0
    while i < n:
        o = ord(text[i])
        if 32 <= o <= 126:
            j = i
            while j < n and 32 <= ord(text[j]) <= 126:
                j += 1
            for ch in _chunk(text[i:j], 32768):
                out.append("  write('" + ch.replace("'", "''") + "');\n")
            i = j
        else:
            j = i
            while j < n and not (32 <= ord(text[j]) <= 126):
                j += 1
            for ch in _chunk(text[i:j], 64):
                args = ','.join(f'chr({ord(c)})' for c in ch)
                out.append(f'  write({args});\n')
            i = j


def emit_pascals(raw):
    left, right = raw.split(D)
    parts = ['program emit(output);\nbegin\n']
    _emit_pascals_half(left, parts)
    parts.append("  write('" + D + "');\n")
    _emit_pascals_half(right, parts)
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'pascals65013')


def _emit_runbasic_half(text, out):
    n = len(text)
    i = 0
    while i < n:
        o = ord(text[i])
        if 32 <= o <= 126 and text[i] != '"':
            j = i
            while j < n and 32 <= ord(text[j]) <= 126 and text[j] != '"':
                j += 1
            for ch in _chunk(text[i:j], 32768):
                out.append('PRINT "' + ch + '";\n')
            i = j
        else:
            j = i
            while j < n and (not (32 <= ord(text[j]) <= 126) or text[j] == '"'):
                j += 1
            for ch in _chunk(text[i:j], 64):
                args = ';'.join(f'chr$({ord(c)})' for c in ch)
                out.append(f'PRINT {args};\n')
            i = j


def emit_runbasic(raw):
    left, right = raw.split(D)
    parts = []
    _emit_runbasic_half(left, parts)
    parts.append('PRINT "' + D + '";\n')
    _emit_runbasic_half(right, parts)
    parts.append('END\n')
    return _make_source(raw, ''.join(parts), 'runbasic65013')


def emit_sugar(raw):
    left, right = raw.split(D)
    parts = ['@module emit\n']
    for ch in _chunk(left):
        parts.append('process stdout write ("' + _esc_dq(ch) + '")\n')
    parts.append('process stdout write ("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('process stdout write ("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'sugar65013')


def emit_visualjpp(raw):
    left, right = raw.split(D)
    parts = [
        'public class Emit {\n',
        '  public static void main(String[] args) {\n',
    ]
    for ch in _chunk(left):
        parts.append('    System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('    System.out.print("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('    System.out.print("' + _esc_dq(ch) + '");\n')
    parts.append('  }\n}\n')
    return _make_source(raw, ''.join(parts), 'visualjpp65013')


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
    'gura65013': emit_gura,
    'inko65013': emit_inko,
    'lisp265013': emit_lisp2,
    'muon65013': emit_muon,
    'pascals65013': emit_pascals,
    'runbasic65013': emit_runbasic,
    'sugar65013': emit_sugar,
    'visualjpp65013': emit_visualjpp,
}


SPECS = {
    'gura65013': (
        'gura',
        'Iterator-oriented multi-paradigm language with open/closed ranges (1..), implicit :map evaluation, and printf zipping / CPython WASI',
        'https://github.com/gura-lang/gura',
        [
            (
                '/* Implicit mapping across open range 1.. and list */\n'
                "printf('%d:%s\\n', 1.., ['alpha', 'beta', 'gamma'])\n",
                '1:alpha\n2:beta\n3:gamma\n',
            ),
            (
                '// Mapped functions and range arithmetic\n'
                'sq(x):map = x * x\n'
                'println(sq(1..4) + 10)\n',
                '11\n14\n19\n26\n',
            ),
            (
                'primes(limit) = {\n'
                '  out = []\n'
                '  for (n in 2..limit) {\n'
                '    ok = true\n'
                '    d = 2\n'
                '    while (d * d <= n) {\n'
                '      if (n % d == 0) { ok = false; break }\n'
                '      d += 1\n'
                '    }\n'
                '    if (ok) { out = out + [n] }\n'
                '  }\n'
                '  return out\n'
                '}\n'
                "printf('primes=%s\\n', str(primes(15)))\n",
                'primes=[2, 3, 5, 7, 11, 13]\n',
            ),
            (
                emit_gura('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'println(1..)\n',
    ),
    'inko65013': (
        'inko',
        'Concurrent object-oriented systems language with async Main, classes, match expressions, and deterministic stdio / CPython WASI',
        'https://github.com/YorickPeterse/inko',
        [
            (
                'import std.stdio (Stdout)\n'
                'class Counter {\n'
                '  let mut @val: Int\n'
                '  fn pub mut inc(step: Int) {\n'
                '    @val += step\n'
                '  }\n'
                '  fn pub get -> Int {\n'
                '    return @val\n'
                '  }\n'
                '}\n'
                'class async Main {\n'
                '  fn async main {\n'
                '    let c = Counter { @val = 10 }\n'
                '    c.inc(5)\n'
                '    c.inc(7)\n'
                "    Stdout.new.print('cnt=' + c.get.to_string)\n"
                '  }\n'
                '}\n',
                'cnt=22\n',
            ),
            (
                'import std.stdio (Stdout)\n'
                'fn fib(n: Int) -> Int {\n'
                '  if n <= 1 { return n }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'class async Main {\n'
                '  fn async main {\n'
                '    let mut i = 0\n'
                '    let out = Stdout.new\n'
                '    while i < 6 {\n'
                "      if i > 0 { out.write(',') }\n"
                '      out.write(fib(i).to_string)\n'
                '      i += 1\n'
                '    }\n'
                "    out.print('')\n"
                '  }\n'
                '}\n',
                '0,1,1,2,3,5\n',
            ),
            (
                'import std.stdio (Stdout)\n'
                'class async Main {\n'
                '  fn async main {\n'
                '    let mut code = 2\n'
                '    let tag = match code {\n'
                "      case 1 -> 'one'\n"
                "      case 2 -> 'two'\n"
                "      else -> 'other'\n"
                '    }\n'
                '    Stdout.new.print(tag)\n'
                '  }\n'
                '}\n',
                'two\n',
            ),
            (
                emit_inko('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'class Foo { fn bar {} }\n',
    ),
    'lisp265013': (
        'LISP 2',
        '1960s SDC/III ALGOL-syntax Lisp with SYMBOL/INTEGER declarations, FUNCTION/BEGIN/END, <- assignment, FOR ON, and GO labels / CPython WASI',
        'https://pldb.io/concepts/lisp-2.html',
        [
            (
                'SYMBOL SECTION DEMO;\n'
                'FUNCTION REV(L);\n'
                'SYMBOL L;\n'
                'BEGIN\n'
                '  SYMBOL ACC <- NIL, X;\n'
                '  FOR X IN L DO ACC <- CONS(X, ACC);\n'
                '  RETURN ACC;\n'
                'END;\n'
                'BEGIN\n'
                "  PRINT(REV('(A B C D)));\n"
                'END;\n',
                '(D C B A)\n',
            ),
            (
                '% Iterative tail scan with FOR ON and GO label\n'
                'FUNCTION COUNTGT(L, LIMIT);\n'
                'SYMBOL L;\n'
                'INTEGER LIMIT;\n'
                'BEGIN\n'
                '  SYMBOL P;\n'
                '  INTEGER CNT <- 0, H;\n'
                '  FOR P ON L WHILE NOT NULL(P) DO\n'
                '  BEGIN\n'
                '    H <- CAR(P);\n'
                '    IF H <= LIMIT THEN GO SKIP;\n'
                '    CNT <- CNT + 1;\n'
                '    SKIP: CNT <- CNT;\n'
                '  END;\n'
                '  RETURN CNT;\n'
                'END;\n'
                'BEGIN\n'
                '  PRIN1("gt=");\n'
                "  PRINT(COUNTGT('(3 9 2 7 10 4), 5));\n"
                'END;\n',
                'gt=3\n',
            ),
            (
                'FUNCTION FACT(N);\n'
                'INTEGER N;\n'
                'BEGIN\n'
                '  RETURN IF N = 0 THEN 1 ELSE N * FACT(N - 1);\n'
                'END;\n'
                'BEGIN\n'
                '  PRINT(FACT(6));\n'
                'END;\n',
                '720\n',
            ),
            (
                emit_lisp2('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'FUNCTION BAD(X; BEGIN RETURN X; END;\n',
    ),
    'muon65013': (
        'muon',
        'Static systems language with Name struct/enum blocks, := inference, 2-clause for loops, UFCS, and Stdout / CPython WASI',
        'https://github.com/nickmqb/muon',
        [
            (
                'Vector2 struct {\n'
                '\tx int\n'
                '\ty int\n'
                '\tdot(a Vector2, b Vector2) {\n'
                '\t\treturn a.x * b.x + a.y * b.y\n'
                '\t}\n'
                '}\n'
                'main() {\n'
                '\tv := Vector2 { x: 4, y: 3 }\n'
                '\tw := Vector2 { x: 2, y: -1 }\n'
                '\tStdout.writeLine(format("dot={}", v.dot(w)))\n'
                '}\n',
                'dot=5\n',
            ),
            (
                'main() {\n'
                '\tn := 7\n'
                '\ta := 1\n'
                '\tb := 1\n'
                '\tfor i := 1; i < n {\n'
                '\t\ttemp := a\n'
                '\t\ta += b\n'
                '\t\tb = temp\n'
                '\t}\n'
                '\tStdout.writeLine(format("fib7={}", a))\n'
                '}\n',
                'fib7=21\n',
            ),
            (
                'Color enum {\n'
                '\tred\n'
                '\tgreen\n'
                '\tblue = 10\n'
                '}\n'
                'main() {\n'
                '\tlist := List<string>{}\n'
                '\tlist.add("Biff")\n'
                '\tlist.add("Marty")\n'
                '\tc := cast(Color.blue, int)\n'
                '\tfor x, idx in list {\n'
                '\t\tStdout.writeLine(format("{}:{}:{}", idx, x, c))\n'
                '\t}\n'
                '}\n',
                '0:Biff:10\n1:Marty:10\n',
            ),
            (
                emit_muon('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'not_main() {\n\tStdout.writeLine("no main")\n}\n',
    ),
    'pascals65013': (
        'Pascal-S',
        'Niklaus Wirth 1975 Pascal-S subset (const/type/var, arrays, records, var-params, case/repeat, no sets/files/goto/pointers) / CPython WASI',
        'https://pldb.io/concepts/pascal-s.html',
        [
            (
                'program fibtest(output);\n'
                'const n = 7;\n'
                'var i: integer;\n'
                'function fib(k: integer): integer;\n'
                'begin\n'
                '  if k <= 1 then fib := k\n'
                '  else fib := fib(k - 1) + fib(k - 2)\n'
                'end;\n'
                'begin\n'
                '  for i := 0 to n do begin\n'
                "    if i > 0 then write(',');\n"
                '    write(fib(i))\n'
                '  end;\n'
                '  writeln\n'
                'end.\n',
                '0,1,1,2,3,5,8,13\n',
            ),
            (
                'program arrrec(output);\n'
                'type pair = record a, b: integer end;\n'
                'var p: pair;\n'
                '    arr: array[1..4] of integer;\n'
                '    i, total: integer;\n'
                'procedure swap(var x, y: integer);\n'
                'var t: integer;\n'
                'begin t := x; x := y; y := t end;\n'
                'begin\n'
                '  p.a := 10; p.b := 25;\n'
                '  swap(p.a, p.b);\n'
                '  total := 0;\n'
                '  for i := 1 to 4 do begin arr[i] := i * i; total := total + arr[i] end;\n'
                "  writeln(p.a, ':', p.b, ':', total)\n"
                'end.\n',
                '25:10:30\n',
            ),
            (
                'program caseloop(output);\n'
                'var x, acc: integer;\n'
                'begin\n'
                '  x := 1; acc := 0;\n'
                '  repeat\n'
                '    case x of\n'
                '      1, 3: acc := acc + 10;\n'
                '      2: acc := acc + 5;\n'
                '    end;\n'
                '    x := x + 1\n'
                '  until x > 3;\n'
                '  writeln(acc)\n'
                'end.\n',
                '25\n',
            ),
            (
                emit_pascals("a'b\"c\\d\ne\n__INSERT_TABLE__").replace(D, 'Z'),
                "a'b\"c\\d\ne\nZ",
            ),
        ],
        'program bad(output); label 10; begin goto 10; 10: writeln(1) end.\n',
    ),
    'runbasic65013': (
        'Run BASIC',
        'Liberty/Run BASIC dialect with PRINT ; suppression, SUB/CALL, FUNCTION return-by-name, SELECT CASE, DIM, and string$ funcs / CPython WASI',
        'https://rosettacode.org/wiki/Category:Run_BASIC',
        [
            (
                'FUNCTION gcd(a, b)\n'
                '  WHILE b <> 0\n'
                '    t = a mod b\n'
                '    a = b\n'
                '    b = t\n'
                '  WEND\n'
                '  gcd = a\n'
                'END FUNCTION\n'
                'SUB greet who$\n'
                '  PRINT "hi "; who$; " gcd="; gcd(84, 30)\n'
                'END SUB\n'
                'CALL greet "RB"\n',
                'hi RB gcd=6\n',
            ),
            (
                'DIM nums(4)\n'
                'total = 0\n'
                'FOR i = 0 TO 4\n'
                '  nums(i) = (i + 1) * 3\n'
                '  SELECT CASE nums(i)\n'
                '    CASE 3, 9\n'
                '      total = total + nums(i)\n'
                '    CASE ELSE\n'
                '      total = total + 1\n'
                '  END SELECT\n'
                'NEXT i\n'
                'PRINT "total="; total\n',
                'total=15\n',
            ),
            (
                's$ = "RunBASIC"\n'
                'PRINT left$(s$, 3); "-"; mid$(s$, 4, 5); ":"; len(s$)\n',
                'Run-BASIC:8\n',
            ),
            (
                emit_runbasic('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'PRINT "unterminated\n',
    ),
    'sugar65013': (
        'Sugar',
        'sebastien/sugar language with @module/@class/@function/@when/@pre/@post blocks, 0..N ::= / ::? comprehensions, implicit _ args / CPython WASI',
        'https://github.com/sebastien/sugar',
        [
            (
                '@module mathdemo\n'
                '@function sq n\n'
                '@pre n > 0\n'
                '  return n * n\n'
                '@end\n'
                'var evens = 1..7 ::? {_ % 2 == 0} ::= {sq(_)}\n'
                'console log (evens)\n',
                '[4, 16, 36]\n',
            ),
            (
                '@class Box\n'
                '  @property val = 0\n'
                '  @constructor v\n'
                '    self val = v\n'
                '  @end\n'
                '  @method add x\n'
                '    self val += x\n'
                '    return self val\n'
                '  @end\n'
                '@end\n'
                'var b = Box(10)\n'
                'var r = b add (15)\n'
                'var a, tail | rest = [1, 2, 3, 4]\n'
                'console log (r, a, tail, rest)\n',
                '25 1 2 [3, 4]\n',
            ),
            (
                '@module tag\n'
                '@function describe x\n'
                '  var lbl = (if x > 5 -> "big" | "small")\n'
                '  return __name__ + ":" + lbl\n'
                '@end\n'
                'console log (describe(9))\n',
                'describe:big\n',
            ),
            (
                emit_sugar('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        '@function f x\n  console log (x)\n',
    ),
    'visualjpp65013': (
        'Visual J++',
        'Microsoft Java 1.1 with delegate declarations, multicast Delegate.combine, classes, and System.out / CPython WASI',
        'https://en.wikipedia.org/wiki/Visual_J%2B%2B',
        [
            (
                'public delegate int IntOp(int x);\n'
                'public class Main {\n'
                '  public static int dbl(int x) { return x * 2; }\n'
                '  public static int inc(int x) { return x + 3; }\n'
                '  public static void main(String[] args) {\n'
                '    IntOp f = new IntOp(Main.dbl);\n'
                '    IntOp g = new IntOp(Main.inc);\n'
                '    System.out.println(f(10) + ":" + g(10));\n'
                '  }\n'
                '}\n',
                '20:13\n',
            ),
            (
                'public delegate void Logger(String s);\n'
                'public class Accum {\n'
                '  int total = 0;\n'
                '  public void logA(String s) { System.out.print("A:" + s + ";"); }\n'
                '  public void logB(String s) { System.out.print("B:" + s); }\n'
                '  public static void main(String[] args) {\n'
                '    Accum a = new Accum();\n'
                '    Logger cb = Delegate.combine(new Logger(a.logA), new Logger(a.logB));\n'
                '    cb.invoke("ok");\n'
                '    System.out.println();\n'
                '  }\n'
                '}\n',
                'A:ok;B:ok\n',
            ),
            (
                'public class Loops {\n'
                '  public static void main(String[] args) {\n'
                '    int[] xs = {2, 4, 6, 8};\n'
                '    int sum = 0;\n'
                '    for (int i = 0; i < xs.length; i++) {\n'
                '      sum += xs[i];\n'
                '    }\n'
                '    System.out.println("sum=" + sum);\n'
                '  }\n'
                '}\n',
                'sum=20\n',
            ),
            (
                emit_visualjpp('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        'public class Bad { public static void notMain() {} }\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65013a.py', k], tests, ref)
