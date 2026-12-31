D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, rendered, key):
    s = Source(rendered)
    s.raw = raw
    s.k = key
    return s


def _split_marker(raw):
    if raw.count(D) != 1:
        raise ValueError(f'Template must contain {D!r} exactly once')
    return raw.split(D, 1)


def _c_esc(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def _chunks(s, size=65536):
    return [s[i:i + size] for i in range(0, len(s), size)] if s else []


def emit_chapel(raw):
    left, right = _split_marker(raw)
    parts = []
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'write("{_c_esc(ch)}");\n')
        mid = f'write("{_c_esc(lc[-1])}'
    else:
        mid = 'write("'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}");\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'write("{_c_esc(ch)}");\n')
    else:
        mid += '");\n'
        parts.append(mid)
    return _make_source(raw, ''.join(parts), 'chapel64027')


def emit_aliceml(raw):
    left, right = _split_marker(raw)
    parts = ['val _ = (\n']
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'  print "{_c_esc(ch)}";\n')
        mid = f'  print "{_c_esc(lc[-1])}'
    else:
        mid = '  print "'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}";\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'  print "{_c_esc(ch)}";\n')
    else:
        mid += '";\n'
        parts.append(mid)
    parts.append('  ()\n)\n')
    return _make_source(raw, ''.join(parts), 'aliceml64027')


def emit_claro(raw):
    left, right = _split_marker(raw)
    use_print = raw.endswith('\n')
    if use_print:
        right_body = right[:-1]
    else:
        right_body = right
    fn = 'print' if use_print else 'write'
    parts = []
    lc = _chunks(left)
    rc = _chunks(right_body)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'write("{_c_esc(ch)}");\n')
        mid = f'{fn}("{_c_esc(lc[-1])}'
    else:
        mid = f'{fn}("'
    # Note: if using print() with trailing newline stripped, chunk after D cleanly
    if not rc:
        parts.append(mid + D + '");\n')
    elif len(rc) == 1:
        parts.append(mid + D + _c_esc(rc[0]) + '");\n')
    else:
        # Emit prefix+D with write, then middle chunks, then last chunk with print/write
        parts.append(f'write("{_c_esc(lc[-1]) if lc else ""}{D}{_c_esc(rc[0])}");\n')
        for ch in rc[1:-1]:
            parts.append(f'write("{_c_esc(ch)}");\n')
        parts.append(f'{fn}("{_c_esc(rc[-1])}");\n')
    return _make_source(raw, ''.join(parts), 'claro64027')


def emit_simula(raw):
    left, right = _split_marker(raw)

    def _sim_esc(s):
        return s.replace('"', '""')

    parts = ['BEGIN\n']
    llines = left.split('\n')
    for ln in llines[:-1]:
        for ch in _chunks(ln):
            parts.append(f'  OutText("{_sim_esc(ch)}");\n')
        parts.append('  OutImage;\n')
    if llines[-1]:
        for ch in _chunks(llines[-1]):
            parts.append(f'  OutText("{_sim_esc(ch)}");\n')

    rlines = right.split('\n')
    parts.append(f'  OutText("{D}");\n')
    for idx, ln in enumerate(rlines):
        if ln:
            for ch in _chunks(ln):
                parts.append(f'  OutText("{_sim_esc(ch)}");\n')
        if idx < len(rlines) - 1:
            parts.append('  OutImage;\n')
    parts.append('END;\n')
    return _make_source(raw, ''.join(parts), 'simula64027')


def emit_fancy(raw):
    left, right = _split_marker(raw)
    parts = []
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'"{_c_esc(ch)}" print;\n')
        mid = f'"{_c_esc(lc[-1])}'
    else:
        mid = '"'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}" print;\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'"{_c_esc(ch)}" print;\n')
    else:
        mid += '" print;\n'
        parts.append(mid)
    return _make_source(raw, ''.join(parts), 'fancy64027')


def emit_jisonlex(raw):
    left, right = _split_marker(raw)
    rendered = '%lex\n%%\n[\\s\\S]{1,32768} { out(yytext); }\n/lex\n%%\n' + left + D + right
    return _make_source(raw, rendered, 'jisonlex64027')


def emit_wart(raw):
    left, right = _split_marker(raw)
    parts = []
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'(pr "{_c_esc(ch)}")\n')
        mid = f'(pr "{_c_esc(lc[-1])}'
    else:
        mid = '(pr "'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}")\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'(pr "{_c_esc(ch)}")\n')
    else:
        mid += '")\n'
        parts.append(mid)
    return _make_source(raw, ''.join(parts), 'wart64027')


def emit_enso(raw):
    left, right = _split_marker(raw)
    parts = ['main =\n']
    lc = _chunks(left)
    rc = _chunks(right)
    if lc:
        for ch in lc[:-1]:
            parts.append(f'    IO.print "{_c_esc(ch)}"\n')
        mid = f'    IO.print "{_c_esc(lc[-1])}'
    else:
        mid = '    IO.print "'
    mid += D
    if rc:
        mid += f'{_c_esc(rc[0])}"\n'
        parts.append(mid)
        for ch in rc[1:]:
            parts.append(f'    IO.print "{_c_esc(ch)}"\n')
    else:
        mid += '"\n'
        parts.append(mid)
    return _make_source(raw, ''.join(parts), 'enso64027')


wrap = {
    'chapel64027': emit_chapel,
    'aliceml64027': emit_aliceml,
    'claro64027': emit_claro,
    'simula64027': emit_simula,
    'fancy64027': emit_fancy,
    'jisonlex64027': emit_jisonlex,
    'wart64027': emit_wart,
    'enso64027': emit_enso,
}

labels = {
    'chapel64027': ['Chapel', 'Cray/HPE parallel language: config const, proc/iter, ranges, forall, reduce, write/writeln / CPython WASI'],
    'aliceml64027': ['Alice ML', 'Saarland ML with futures, Promise.promise/future/fulfill, spawn, lazy, pattern matching / CPython WASI'],
    'claro64027': ['Claro', 'Statically-typed concurrent DAG language: graph function, node/root @refs, <-| future unwrap / CPython WASI'],
    'simula64027': ['Simula (cim)', 'Simula 67 (GNU Cim) OOP & block-structured simulation: CLASS, NEW, PROCEDURE, FOR STEP UNTIL, OutText/OutImage / CPython WASI'],
    'fancy64027': ['Fancy', 'Dynamic Ruby/Smalltalk/Io message-passing language: class, def, @ivar, blocks, times:/if_true:else: / CPython WASI'],
    'jisonlex64027': ['Jison Lex', 'Lexical analyzer DSL: %lex/%s/%x start states, macro patterns, regex rules, yytext, this.begin/popState / CPython WASI'],
    'wart64027': ['Wart', 'Minimal Lisp dialect: def, mac quasiquote/unquote, multi-branch if, indentation grouping, pr/prn / CPython WASI'],
    'enso64027': ['Enso', 'Layout-sensitive functional dataflow language: case-of matching, pipes |>, lambdas ->, IO.println / CPython WASI'],
}

bad = {
    'chapel64027': [
        'proc broken(x: int) { writeln(x);',
        'writeln(undefined_chapel_var);',
    ],
    'aliceml64027': [
        'val p = Promise.promise (); val _ = Promise.fulfill (p, 1); val _ = Promise.fulfill (p, 2);',
        'val x = unknown_ident + 1',
    ],
    'claro64027': [
        'graph function g(x: int) -> future<int> { node a <- x + 1; }\nvar r <-| g(5);\n',
        'graph function g(x: int) -> future<int> { root z <- @missing + 1; }\nvar r <-| g(5);\n',
    ],
    'simula64027': [
        'BEGIN OutText("unclosed); OutImage; END;',
        'BEGIN INTEGER x; x := unknown_sim + 1; END;',
    ],
    'fancy64027': [
        'class Broken { def foo { "unclosed println }',
        'unknown_receiver foo_msg;',
    ],
    'jisonlex64027': [
        '%% missing %lex header %%\n',
        '%lex\n%%\n[0-9]+ { return "NUM"; }\n/lex\n%%\n@invalid_unmatched\n',
    ],
    'wart64027': [
        '(def bad (x) (+ x 1)',
        '(prn nonexistent_wart_var)',
    ],
    'enso64027': [
        'helper x = x + 1\n',
        'main =\n    IO.println unknown_enso_sym\n',
    ],
}


def dyn(d, k=None):
    return d


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D, 1)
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
    res = f"import sys;sys.stdout.buffer.write(({expr}).encode('ascii'))\n"
    assert res.count(D) == 1
    return res


def register(reg):
    py = ['-B', '/tools/exp64027a.py']

    reg('chapel64027', 'python', py + ['chapel64027'], [
        (
            'config const n: int = 5;\n'
            'proc sq(x: int): int { return x * x; }\n'
            'proc main() {\n'
            '  var A: [1..n] int;\n'
            '  forall i in 1..n { A[i] = sq(i); }\n'
            '  writeln(+ reduce A);\n'
            '}\n',
            '55\n',
        ),
        (
            'iter evens(k: int) {\n'
            '  for i in 1..k { if i % 2 == 0 then yield i; }\n'
            '}\n'
            'for e in evens(8) { write(e, ","); }\n'
            'writeln("done");\n',
            '2,4,6,8,done\n',
        ),
        (
            'proc fact(n: int): int {\n'
            '  if n <= 1 then return 1;\n'
            '  return n * fact(n - 1);\n'
            '}\n'
            'writeln("6!=", fact(6));\n',
            '6!=720\n',
        ),
    ], 'https://en.wikipedia.org/wiki/Chapel_(programming_language)')

    reg('aliceml64027', 'python', py + ['aliceml64027'], [
        (
            'val p = Promise.promise ()\n'
            'val f = Promise.future p\n'
            'val _ = spawn (print ("ans=" ^ Int.toString f ^ "\\n"))\n'
            'val _ = print "ready\\n"\n'
            'val _ = Promise.fulfill (p, 42)\n',
            'ready\nans=42\n',
        ),
        (
            'fun fact n = if n <= 1 then 1 else n * fact (n - 1)\n'
            'val lf = lazy (fact 5)\n'
            'val _ = print (Int.toString (Future.await lf) ^ "\\n")\n',
            '120\n',
        ),
        (
            'fun sum_list xs =\n'
            '  case xs of [] => 0 | h :: t => h + sum_list t\n'
            'val s = let val xs = [3, 4, 5, 6] in sum_list xs end\n'
            'val _ = print (Int.toString s ^ "\\n")\n',
            '18\n',
        ),
    ], 'https://en.wikipedia.org/wiki/Alice_(programming_language)')

    reg('claro64027', 'python', py + ['claro64027'], [
        (
            'graph function calc(x: int, y: int) -> future<int> {\n'
            '  root res <- @mul + @diff;\n'
            '  node mul <- @t3 * @sq;\n'
            '  node t3 <- 3 * x;\n'
            '  node sq <- x * x;\n'
            '  node diff <- @sq - y;\n'
            '}\n'
            'var out <-| calc(4, 5);\n'
            'print(out);\n',
            '203\n',
        ),
        (
            'function fib(n: int) -> int {\n'
            '  if (n <= 1) { return n; }\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'print("fib7=" + fib(7));\n',
            'fib7=13\n',
        ),
        (
            'var acc = 0;\n'
            'for (x in [2, 4, 6, 8]) { acc += x * x; }\n'
            'print(acc);\n',
            '120\n',
        ),
    ], 'https://github.com/JasonSteving99/claro-lang')

    reg('simula64027', 'python', py + ['simula64027'], [
        (
            'BEGIN\n'
            '  INTEGER i, s;\n'
            '  s := 0;\n'
            '  FOR i := 1 STEP 1 UNTIL 10 DO s := s + i;\n'
            '  OutText("SUM="); OutInt(s, 0); OutImage;\n'
            'END;\n',
            'SUM=55\n',
        ),
        (
            'BEGIN\n'
            '  CLASS Counter(v);\n'
            '  INTEGER v;\n'
            '  BEGIN\n'
            '    PROCEDURE Inc(d); INTEGER d; v := v + d;\n'
            '  END;\n'
            '  REF(Counter) c;\n'
            '  c :- NEW Counter(10);\n'
            '  c.Inc(7);\n'
            '  OutInt(c.v, 0); OutImage;\n'
            'END;\n',
            '17\n',
        ),
        (
            'BEGIN\n'
            '  INTEGER PROCEDURE Fact(n); INTEGER n;\n'
            '    IF n <= 1 THEN Fact := 1 ELSE Fact := n * Fact(n - 1);\n'
            '  OutInt(Fact(5), 0); OutImage;\n'
            'END;\n',
            '120\n',
        ),
    ], 'https://directory.fsf.org/wiki/Cim')

    reg('fancy64027', 'python', py + ['fancy64027'], [
        (
            'class Accum {\n'
            '  def initialize: start { @total = start; }\n'
            '  def add: n { @total = @total + n; }\n'
            '  def total { @total }\n'
            '}\n'
            'a = Accum new: 10;\n'
            '4 times: { |i| a add: (i + 1) };\n'
            'a total println;\n',
            '20\n',
        ),
        (
            '(3 < 5) if_true: { "yes" println } else: { "no" println };\n',
            'yes\n',
        ),
        (
            'res = [1, 2, 3, 4] map: { |x| x * x };\n'
            'res println;\n',
            '[1, 4, 9, 16]\n',
        ),
    ], 'https://github.com/bakkdoor/fancy')

    reg('jisonlex64027', 'python', py + ['jisonlex64027'], [
        (
            '%lex\n'
            'DIGIT [0-9]\n'
            'ID [A-Za-z_][A-Za-z0-9_]*\n'
            '%%\n'
            '\\s+ /* skip */\n'
            '{DIGIT}+ { return "NUM"; }\n'
            '{ID} { return "ID"; }\n'
            '[=+*] { return "OP"; }\n'
            '/lex\n'
            '%%\n'
            'x = 42 + y\n',
            'ID:x\nOP:=\nNUM:42\nOP:+\nID:y\n',
        ),
        (
            '%lex\n'
            '%x STR\n'
            '%%\n'
            '" { this.begin("STR"); }\n'
            '<STR>" { this.popState(); }\n'
            '<STR>[^"]+ { console.log("Q=" + yytext); }\n'
            '\\s+ /* skip */\n'
            '[a-z]+ { console.log("W=" + yytext.toUpperCase()); }\n'
            '/lex\n'
            '%%\n'
            'hi "secret" bye\n',
            'W=HI\nQ=secret\nW=BYE\n',
        ),
        (
            '%lex\n'
            '%%\n'
            '[a-z]+ { out(yytext + ":" + yyleng + ";"); }\n'
            '\\s+ /* skip */\n'
            '/lex\n'
            '%%\n'
            'alpha beta\n',
            'alpha:5;beta:4;',
        ),
    ], 'https://github.com/zaach/jison-lex')

    reg('wart64027', 'python', py + ['wart64027'], [
        (
            '(mac inc1 (x) `(+ ,x 1))\n'
            '(def (fact n)\n'
            '  (if (<= n 1) 1\n'
            '      (* n (fact (- n 1)))))\n'
            '(prn (inc1 (fact 5)))\n',
            '121\n',
        ),
        (
            '(let x 10\n'
            '  (while (> x 0)\n'
            '    (when (odd? x) (pr x " "))\n'
            '    (= x (- x 1)))\n'
            '  (prn ""))\n',
            '9 7 5 3 1 \n',
        ),
        (
            'def add3 (a b c)\n'
            '  + a b c\n'
            'prn (add3 10 20 12)\n',
            '42\n',
        ),
    ], 'https://github.com/akkartik/wart')

    reg('enso64027', 'python', py + ['enso64027'], [
        (
            'classify x =\n'
            '    case x of\n'
            '        1 -> "one"\n'
            '        2 -> "two"\n'
            '        _ -> "other"\n'
            'main =\n'
            '    IO.println (classify 2)\n',
            'two\n',
        ),
        (
            'fact n = if n <= 1 then 1 else n * (fact (n - 1))\n'
            'main =\n'
            '    res = 6 |> fact\n'
            '    IO.println res\n',
            '720\n',
        ),
        (
            'main =\n'
            '    xs = [1, 2, 3, 4]\n'
            '    tot = xs.map (x -> x * x) . fold 0 (a -> b -> a + b)\n'
            '    IO.println tot\n',
            '30\n',
        ),
    ], 'https://github.com/enso-org/enso')
