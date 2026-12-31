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


def _esc_pascal_sq(s):
    out = []
    in_sq = False
    for ch in s:
        o = ord(ch)
        if o < 32 or o >= 127:
            if in_sq:
                out.append("'")
                in_sq = False
            out.append(f'#{o}')
        else:
            if not in_sq:
                out.append("'")
                in_sq = True
            out.append("''" if ch == "'" else ch)
    if in_sq:
        out.append("'")
    return ''.join(out) if out else "''"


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


def emit_batari(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('  write "' + _esc_dq(ch) + '"\n')
    parts.append('  write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  write "' + _esc_dq(ch) + '"\n')
    parts.append('  end\n')
    return _make_source(raw, ''.join(parts), 'batari65010')


def emit_genie(raw):
    left, right = raw.split(D)
    parts = ['init\n']
    for ch in _chunk(left):
        parts.append('    write "' + _esc_dq(ch) + '"\n')
    parts.append('    write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('    write "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'genie65010')


def emit_gren(raw):
    left, right = raw.split(D)
    items = []
    for ch in _chunk(left):
        items.append('"' + _esc_dq(ch) + '"')
    items.append('"' + D + '"')
    for ch in _chunk(right):
        items.append('"' + _esc_dq(ch) + '"')
    return _make_source(raw, 'main = String.join "" [\n  ' + ',\n  '.join(items) + '\n]\n', 'gren65010')


def emit_ldpl(raw):
    left, right = raw.split(D)
    parts = ['DATA:\nPROCEDURE:\n']
    for ch in _chunk(left):
        parts.append('  DISPLAY "' + _esc_dq(ch) + '"\n')
    parts.append('  DISPLAY "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  DISPLAY "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'ldpl65010')


def emit_monte(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    parts.append('write("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'monte65010')


def emit_pascalscript(raw):
    left, right = raw.split(D)
    parts = ['program Emit;\nbegin\n']
    for ch in _chunk(left):
        parts.append('  Write(' + _esc_pascal_sq(ch) + ');\n')
    parts.append("  Write('" + D + "');\n")
    for ch in _chunk(right):
        parts.append('  Write(' + _esc_pascal_sq(ch) + ');\n')
    parts.append('end.\n')
    return _make_source(raw, ''.join(parts), 'pascalscript65010')


def emit_reduce(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('write("' + _esc_dq(ch) + '");\n')
    parts.append('end;\n')
    return _make_source(raw, ''.join(parts), 'reduce65010')


def emit_tscheme(raw):
    left, right = raw.split(D)
    parts = ['(begin\n']
    for ch in _chunk(left):
        parts.append('  (write-string "' + _esc_dq(ch) + '")\n')
    parts.append('  (write-string "' + D + '")\n')
    for ch in _chunk(right):
        parts.append('  (write-string "' + _esc_dq(ch) + '")\n')
    parts.append(')\n')
    return _make_source(raw, ''.join(parts), 'tscheme65010')


def emit_turingplus(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('put "' + _esc_dq(ch) + '" ..\n')
    parts.append('put "' + D + '" ..\n')
    for ch in _chunk(right):
        parts.append('put "' + _esc_dq(ch) + '" ..\n')
    return _make_source(raw, ''.join(parts), 'turingplus65010')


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
    'batari65010': emit_batari,
    'genie65010': emit_genie,
    'gren65010': emit_gren,
    'ldpl65010': emit_ldpl,
    'monte65010': emit_monte,
    'pascalscript65010': emit_pascalscript,
    'reduce65010': emit_reduce,
    'tscheme65010': emit_tscheme,
    'turingplus65010': emit_turingplus,
}

SPECS = {
    'batari65010': (
        'Batari Basic',
        'Fred Quimby Atari 2600 Batari Basic with dim aliases, 8-bit a..z / score registers, bitwise ops and gosub / CPython WASI',
        'en.wikipedia.org/wiki/Batari_Basic',
        [
            (
                '  dim lives = a\n'
                '  const BONUS = 10\n'
                '  lives = 3\n'
                '  score = 100\n'
                '  gosub add_bonus\n'
                '  print score; ":"; lives\n'
                '  end\n'
                'add_bonus:\n'
                '  score = score + lives * BONUS\n'
                '  return\n',
                '130:3\n',
            ),
            (
                '  a = %00001111 & $05\n'
                '  b = a | $10\n'
                '  print b ^ 1\n',
                '20\n',
            ),
            (
                '  b = 0\n'
                '  for a = 1 to 5\n'
                '    b = b + a\n'
                '  next\n'
                '  if b = 15 then print "ok" else print "no"\n',
                'ok\n',
            ),
            (emit_batari('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '  const X = 5\n  X = 6\n',
    ),
    'genie65010': (
        'Genie',
        'GNOME Genie indentation-based language with class, init, typed def methods and @"..." string interpolation / CPython WASI',
        'en.wikipedia.org/wiki/Genie_(programming_language)',
        [
            (
                'class Greeter : Object\n'
                '    message:string\n'
                '    init(msg: string)\n'
                '        self.message = msg\n'
                '    def say()\n'
                '        var tag = message\n'
                '        print @">> $tag"\n'
                'init\n'
                '    var g = new Greeter("Genie")\n'
                '    g.say()\n',
                '>> Genie\n',
            ),
            (
                'def fact(n: int) -> int\n'
                '    if n <= 1\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                'init\n'
                '    var res = fact(5)\n'
                '    print @"5!=$res"\n',
                '5!=120\n',
            ),
            (
                'init\n'
                '    var acc = 0\n'
                '    for i in 1 to 4\n'
                '        acc = acc + i * i\n'
                '    print acc\n',
                '30\n',
            ),
            (emit_genie('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'def broken()\n    print "no init"\n',
    ),
    'gren65010': (
        'Gren',
        'Gren purely functional language with algebraic types, case..of pattern matching, |> pipes and Array/String ops / CPython WASI',
        'gren-lang.org/',
        [
            (
                'type Expr = Val Int | Add Expr Expr\n'
                'eval e =\n'
                '  case e of\n'
                '    Val n -> n\n'
                '    Add a b -> eval a + eval b\n'
                'main =\n'
                '  Add (Val 19) (Val 23)\n'
                '    |> eval\n'
                '    |> String.fromInt\n',
                '42',
            ),
            (
                'double x = x * 2\n'
                'sum a b = a + b\n'
                'main =\n'
                '  [ 1, 2, 3, 4 ]\n'
                '    |> Array.map double\n'
                '    |> Array.foldl sum 0\n'
                '    |> String.fromInt\n',
                '20',
            ),
            (
                'main =\n'
                '  let cfg = { host = "gren", port = 8080 } in\n'
                '  cfg.host ++ ":" ++ String.fromInt cfg.port\n',
                'gren:8080',
            ),
            (emit_gren('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'main = unknown_ident\n',
    ),
    'ldpl65010': (
        'LDPL',
        'Lartu COBOL-inspired LDPL with DATA:/PROCEDURE:, STORE..IN, SUB-PROCEDURE, WHILE..REPEAT and DISPLAY / CPython WASI',
        'ldpl-lang.org',
        [
            (
                'DATA:\n'
                '  n is number\n'
                '  acc is number\n'
                'PROCEDURE:\n'
                '  STORE 1 IN n\n'
                '  STORE 0 IN acc\n'
                '  WHILE n IS LESS THAN 6 DO\n'
                '    ADD acc AND n IN acc\n'
                '    INCR n\n'
                '  REPEAT\n'
                '  DISPLAY "sum=" acc CRLF\n',
                'sum=15\n',
            ),
            (
                'DATA:\n'
                '  a is number\n'
                '  b is number\n'
                '  res is number\n'
                'PROCEDURE:\n'
                '  SUB-PROCEDURE mul-step\n'
                '    MULTIPLY a BY b IN res\n'
                '  END SUB-PROCEDURE\n'
                '  STORE 6 IN a\n'
                '  STORE 7 IN b\n'
                '  CALL mul-step\n'
                '  IF res IS EQUAL TO 42 THEN\n'
                '    DISPLAY "ok:" res CRLF\n'
                '  ELSE\n'
                '    DISPLAY "no" CRLF\n'
                '  END IF\n',
                'ok:42\n',
            ),
            (
                'DATA:\n'
                '  s1 is text\n'
                '  s2 is text\n'
                '  out is text\n'
                'PROCEDURE:\n'
                '  STORE "LD" IN s1\n'
                '  STORE "PL" IN s2\n'
                '  JOIN s1 AND s2 IN out\n'
                '  DISPLAY out CRLF\n',
                'LDPL\n',
            ),
            (emit_ldpl('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'DATA:\n  x is number\nPROCEDURE:\n  STORE 1 IN missing_var\n',
    ),
    'monte65010': (
        'Monte',
        'Python+E capability-secure Monte with immutable def vs mutable var, object/to message dispatch and closures / CPython WASI',
        'github.com/monte-language/monte',
        [
            (
                'def makeCounter(start) {\n'
                '  var n := start\n'
                '  return object {\n'
                '    to inc(delta) {\n'
                '      n := n + delta\n'
                '      return n\n'
                '    }\n'
                '  }\n'
                '}\n'
                'def c := makeCounter(10)\n'
                'traceln(c.inc(5), ",", c.inc(27))\n',
                '15,42\n',
            ),
            (
                'def fib(n) {\n'
                '  if (n <= 1) { return n }\n'
                '  return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'traceln("fib(7)=", fib(7))\n',
                'fib(7)=13\n',
            ),
            (
                'var total := 0\n'
                'for i in range(1, 6) {\n'
                '  total := total + i\n'
                '}\n'
                'traceln(total)\n',
                '15\n',
            ),
            (emit_monte('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'def x := 10\nx := 20\n',
    ),
    'pascalscript65010': (
        'Pascal Script',
        'RemObjects Pascal Script with program, var parameters, nested routines, case/repeat/for and Write/WriteLn / CPython WASI',
        'en.wikipedia.org/wiki/Pascal_Script',
        [
            (
                'program Demo;\n'
                'var s: integer;\n'
                'procedure AddTo(var acc: integer; x: integer);\n'
                'begin\n'
                '  acc := acc + x;\n'
                'end;\n'
                'function Double(n: integer): integer;\n'
                'begin\n'
                '  Double := n * 2;\n'
                'end;\n'
                'begin\n'
                '  s := 20;\n'
                '  AddTo(s, Double(11));\n'
                '  WriteLn(\'ans=\', IntToStr(s));\n'
                'end.\n',
                'ans=42\n',
            ),
            (
                'program Loops;\n'
                'var i, acc: integer;\n'
                'begin\n'
                '  acc := 0;\n'
                '  for i := 1 to 5 do acc := acc + i;\n'
                '  case acc of\n'
                '    15: WriteLn(\'fifteen\');\n'
                '    else WriteLn(\'other\');\n'
                '  end;\n'
                'end.\n',
                'fifteen\n',
            ),
            (
                'program Rep;\n'
                'var k: integer;\n'
                'begin\n'
                '  k := 1;\n'
                '  repeat\n'
                '    Write(IntToStr(k));\n'
                '    k := k + 1;\n'
                '  until k > 3;\n'
                'end.\n',
                '123',
            ),
            (emit_pascalscript('a"b\'\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\'\\c\nd\nZ'),
        ],
        'program Bad; begin x := 1; end.\n',
    ),
    'reduce65010': (
        'REDUCE',
        'Hearn REDUCE symbolic computer algebra with multivariate polynomials, df() differentiation, sub() and for sum/product / CPython WASI',
        'en.wikipedia.org/wiki/REDUCE',
        [
            (
                'p := (x + 1)^3;\n'
                'df(p, x);\n'
                'sub(x=2, df(p, x));\n',
                'x^3 + 3*x^2 + 3*x + 1\n'
                '3*x^2 + 6*x + 3\n'
                '27\n',
            ),
            (
                'procedure sq(n); n^2;\n'
                'for i := 1:4 sum sq(i);\n'
                'for k := 1:5 product k;\n',
                '30\n120\n',
            ),
            (
                'f := x^2*y + 3*y^2$\n'
                'g := df(f, y)$\n'
                'write("dy=", g, "\n");\n',
                'dy=x^2 + 6*y\n',
            ),
            (emit_reduce('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'for i := x:5 sum i;\n',
    ),
    'tscheme65010': (
        'T',
        'Yale T Scheme dialect with first-class object, define-operation generic dispatch, closures and set! / CPython WASI',
        'en.wikipedia.org/wiki/T_(programming_language)',
        [
            (
                '(define-operation (kar obj) (error "not a pair"))\n'
                '(define-operation (kdr obj) (error "not a pair"))\n'
                '(define-operation (pare? obj) nil)\n'
                '(define (kons a b)\n'
                '  (object nil\n'
                '    ((kar self) a)\n'
                '    ((kdr self) b)\n'
                '    ((pare? self) t)))\n'
                '(define p (kons 10 32))\n'
                '(display (+ (kar p) (kdr p)))\n'
                '(newline)\n',
                '42\n',
            ),
            (
                '(define (fact n)\n'
                '  (cond ((<= n 1) 1)\n'
                '        (else (* n (fact (- n 1))))))\n'
                '(display (fact 6))\n',
                '720',
            ),
            (
                '(let ((x 5))\n'
                '  (set! x (* x 3))\n'
                '  (display x))\n',
                '15',
            ),
            (emit_tscheme('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        '(define-operation (kar obj) (error "not a pair"))\n(kar 35)\n',
    ),
    'turingplus65010': (
        'Turing Plus',
        'Holt & Cordy Turing Plus systems language with module/export, var params, bounded loop..exit when and put / CPython WASI',
        'en.wikipedia.org/wiki/Turing%2B',
        [
            (
                'module Counter\n'
                '  export (step, val)\n'
                '  var count : int := 0\n'
                '  procedure step(d : int)\n'
                '    count := count + d\n'
                '  end step\n'
                '  function val() : int\n'
                '    result count\n'
                '  end val\n'
                'end Counter\n'
                'Counter.step(10)\n'
                'Counter.step(32)\n'
                'put Counter.val()\n',
                '42\n',
            ),
            (
                'var acc : int := 0\n'
                'var i : int := 1\n'
                'loop\n'
                '  exit when i > 5\n'
                '  acc := acc + i\n'
                '  i := i + 1\n'
                'end loop\n'
                'put "sum=", acc\n',
                'sum=15\n',
            ),
            (
                'procedure swap(var a, b : int)\n'
                '  var tmp : int := a\n'
                '  a := b\n'
                '  b := tmp\n'
                'end swap\n'
                'var x : int := 1\n'
                'var y : int := 9\n'
                'swap(x, y)\n'
                'put x, ":", y ..\n',
                '9:1',
            ),
            (emit_turingplus('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        'const K := 10\nK := 20\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65010a.py', k], tests, ref)
