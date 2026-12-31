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


def emit_ceylon(raw):
    left, right = raw.split(D)
    parts = ['shared void run() {\n']
    for ch in _chunk(left):
        parts.append('  process.write("' + _esc_dq(ch) + '");\n')
    parts.append('  process.write("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  process.write("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    return _make_source(raw, ''.join(parts), 'ceylon64008')


def emit_scilab(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('mputstr("' + _esc_dq(ch) + '");\n')
    parts.append('mputstr("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('mputstr("' + _esc_dq(ch) + '");\n')
    return _make_source(raw, ''.join(parts), 'scilab64008')


def emit_granule(raw):
    left, right = raw.split(D)
    segs = ['"' + _esc_dq(ch) + '"' for ch in _chunk(left)] + ['"' + D + '"'] + ['"' + _esc_dq(ch) + '"' for ch in _chunk(right)]
    return _make_source(raw, 'main : String\nmain = ' + ' ++ '.join(segs) + '\n', 'granule64008')


def emit_smali(raw):
    left, right = raw.split(D)
    parts = [
        '.class public LEmit;\n'
        '.super Ljava/lang/Object;\n'
        '.method public static main([Ljava/lang/String;)V\n'
        '  .registers 2\n'
        '  sget-object v0, Ljava/lang/System;->out:Ljava/io/PrintStream;\n'
    ]
    for ch in _chunk(left):
        parts.append('  const-string v1, "' + _esc_dq(ch) + '"\n')
        parts.append('  invoke-virtual {v0, v1}, Ljava/io/PrintStream;->print(Ljava/lang/String;)V\n')
    parts.append('  const-string v1, "' + D + '"\n')
    parts.append('  invoke-virtual {v0, v1}, Ljava/io/PrintStream;->print(Ljava/lang/String;)V\n')
    for ch in _chunk(right):
        parts.append('  const-string v1, "' + _esc_dq(ch) + '"\n')
        parts.append('  invoke-virtual {v0, v1}, Ljava/io/PrintStream;->print(Ljava/lang/String;)V\n')
    parts.append('  return-void\n.end method\n')
    return _make_source(raw, ''.join(parts), 'smali64008')


def emit_dedukti(raw):
    left, right = raw.split(D)
    parts = ['Out : Type.\n']
    for ch in _chunk(left):
        parts.append('#PRINT "' + _esc_dq(ch) + '".\n')
    parts.append('#PRINT "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('#PRINT "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'dedukti64008')


def _pyr_node(lit):
    return (
        '   ^\n'
        '  / \\\n'
        ' /out\\\n'
        '/-----\\\n'
        '   ^\n'
        '  / \\\n'
        f' /"{lit}"\\\n'
        '/-----\\\n\n'
    )


def emit_pyramidscheme(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append(_pyr_node(_esc_dq(ch)))
    parts.append(_pyr_node(D))
    for ch in _chunk(right):
        parts.append(_pyr_node(_esc_dq(ch)))
    return _make_source(raw, ''.join(parts), 'pyramidscheme64008')


def emit_aluasm(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('  puts "' + _esc_dq(ch) + '"\n')
    parts.append('  puts "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('  puts "' + _esc_dq(ch) + '"\n')
    parts.append('  hlt\n')
    return _make_source(raw, ''.join(parts), 'aluasm64008')


def emit_povray(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('#debug "' + _esc_dq(ch) + '"\n')
    parts.append('#debug "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('#debug "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'povray64008')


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
    'ceylon64008': emit_ceylon,
    'scilab64008': emit_scilab,
    'granule64008': emit_granule,
    'smali64008': emit_smali,
    'dedukti64008': emit_dedukti,
    'pyramidscheme64008': emit_pyramidscheme,
    'aluasm64008': emit_aluasm,
    'povray64008': emit_povray,
}

SPECS = {
    'ceylon64008': (
        'Ceylon',
        'Red Hat Ceylon statically-typed language with shared void run, class/methods, if exists, switch, ranges and process.write / CPython WASI',
        'en.wikipedia.org/wiki/Ceylon_(programming_language)',
        [
            (
                'class Counter(Integer start) {\n'
                '    variable Integer val = start;\n'
                '    shared Integer inc(Integer d) {\n'
                '        val = val + d;\n'
                '        return val;\n'
                '    }\n'
                '}\n'
                'shared void run() {\n'
                '    value c = Counter(10);\n'
                '    variable Integer out = 0;\n'
                '    for (i in 1..4) {\n'
                '        out = c.inc(i);\n'
                '    }\n'
                '    print("SUM=" + out);\n'
                '}\n',
                'SUM=20\n',
            ),
            (
                'shared void run() {\n'
                '    String? name = "Ceylon";\n'
                '    if (exists n = name) {\n'
                '        switch (n)\n'
                '        case ("Ceylon") { print("OK"); }\n'
                '        else { print("OTHER"); }\n'
                '    }\n'
                '}\n',
                'OK\n',
            ),
            (
                'Integer fact(Integer n) {\n'
                '    if (n <= 1) { return 1; }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'shared void run() {\n'
                '    print(fact(5));\n'
                '}\n',
                '120\n',
            ),
            (
                emit_ceylon('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'shared void run() {\n    print(undefinedVar);\n}\n',
    ),
    'scilab64008': (
        'Scilab',
        'Scientific numerical matrix language with 2D matrices, * / .* / transpose, det, sum, functions, loops and disp/mprintf / CPython WASI',
        'en.wikipedia.org/wiki/Scilab',
        [
            (
                'A = [1, 2; 3, 4];\n'
                'B = [2, 0; 1, 2];\n'
                'C = A * B;\n'
                'mprintf("DET=%d SUM=%d\\n", det(A), sum(C));\n',
                'DET=-2 SUM=26\n',
            ),
            (
                'function y = sqsum(n)\n'
                '    y = 0;\n'
                '    for k = 1:n\n'
                '        y = y + k * k;\n'
                '    end\n'
                'endfunction\n'
                'disp(sqsum(4));\n',
                '30\n',
            ),
            (
                'V = [1, 2, 3];\n'
                'W = V .* [4, 5, 6];\n'
                'disp(W\');\n',
                '4\n10\n18\n',
            ),
            (
                emit_scilab('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'A = [1, 2; 3, 4];\nB = [1, 2, 3];\nC = A * B;\n',
    ),
    'granule64008': (
        'Granule',
        'Graded modal linear functional language with linear arrows, graded A [n], pattern matching [x], and static linearity checking / CPython WASI',
        'github.com/granule-project/granule',
        [
            (
                'dup : forall {a : Type} . a [2] -> (a, a)\n'
                'dup [x] = (x, x)\n'
                'sumPair : (Int, Int) -> Int\n'
                'sumPair (a, b) = a + b\n'
                'main : Int\n'
                'main = sumPair (dup [21])\n',
                '42\n',
            ),
            (
                'not : Bool -> Bool\n'
                'not False = True;\n'
                'not True = False\n'
                'main : Bool\n'
                'main = not False\n',
                'True\n',
            ),
            (
                'map : forall {a : Type, b : Type, n : Nat} . (a -> b) [n] -> Vec n a -> Vec n b\n'
                'map [_] Nil = Nil;\n'
                'map [f] (Cons x xs) = Cons (f x) (map [f] xs)\n'
                'inc : Int -> Int\n'
                'inc x = x + 1\n'
                'main : Vec 3 Int\n'
                'main = map [inc] (Cons 1 (Cons 2 (Cons 3 Nil)))\n',
                'Cons 2 (Cons 3 (Cons 4 Nil))\n',
            ),
            (
                emit_granule('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'dupBroken : forall {a : Type} . a -> (a, a)\ndupBroken x = (x, x)\nmain : (Int, Int)\nmain = dupBroken 5\n',
    ),
    'smali64008': (
        'Smali',
        'Android Dalvik VM assembly language with .class/.method/.registers, arithmetic, branches, sget-object and invoke-virtual PrintStream / CPython WASI',
        'github.com/JesusFreke/smali',
        [
            (
                '.class public LMathDemo;\n'
                '.super Ljava/lang/Object;\n'
                '.method public static main([Ljava/lang/String;)V\n'
                '  .registers 4\n'
                '  const/4 v1, 0x6\n'
                '  const/4 v2, 0x7\n'
                '  mul-int v3, v1, v2\n'
                '  sget-object v0, Ljava/lang/System;->out:Ljava/io/PrintStream;\n'
                '  invoke-virtual {v0, v3}, Ljava/io/PrintStream;->println(I)V\n'
                '  return-void\n'
                '.end method\n',
                '42\n',
            ),
            (
                '.class public LLoopDemo;\n'
                '.super Ljava/lang/Object;\n'
                '.method public static main([Ljava/lang/String;)V\n'
                '  .registers 5\n'
                '  const/4 v1, 0x0\n'
                '  const/4 v2, 0x1\n'
                '  const/4 v3, 0x5\n'
                '  :loop\n'
                '  if-gt v2, v3, :done\n'
                '  add-int/2addr v1, v2\n'
                '  add-int/lit8 v2, v2, 0x1\n'
                '  goto :loop\n'
                '  :done\n'
                '  sget-object v0, Ljava/lang/System;->out:Ljava/io/PrintStream;\n'
                '  invoke-virtual {v0, v1}, Ljava/io/PrintStream;->println(I)V\n'
                '  return-void\n'
                '.end method\n',
                '15\n',
            ),
            (
                '.class public LCallDemo;\n'
                '.super Ljava/lang/Object;\n'
                '.method public static sq(I)I\n'
                '  .registers 2\n'
                '  mul-int v0, p0, p0\n'
                '  return v0\n'
                '.end method\n'
                '.method public static main([Ljava/lang/String;)V\n'
                '  .registers 3\n'
                '  const/16 v1, 0x9\n'
                '  invoke-static {v1}, LCallDemo;->sq(I)I\n'
                '  move-result v2\n'
                '  sget-object v0, Ljava/lang/System;->out:Ljava/io/PrintStream;\n'
                '  invoke-virtual {v0, v2}, Ljava/io/PrintStream;->println(I)V\n'
                '  return-void\n'
                '.end method\n',
                '81\n',
            ),
            (
                emit_smali('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '.class public LBad;\n.super Ljava/lang/Object;\n.method public static main([Ljava/lang/String;)V\n  const/4 v1, 0x1\n  const/4 v2, 0x0\n  div-int v3, v1, v2\n  return-void\n.end method\n',
    ),
    'dedukti64008': (
        'dedukti',
        'Lambda-Pi-calculus modulo rewriting with Type, constructors, def, [vars] lhs --> rhs rewrite rules and #EVAL / CPython WASI',
        'deducteam.github.io',
        [
            (
                'N : Type.\n'
                '0 : N.\n'
                's : N -> N.\n'
                'def add : N -> N -> N.\n'
                '[x] add x 0 --> x.\n'
                '[x, y] add x (s y) --> s (add x y).\n'
                'def 2 : N := s (s 0).\n'
                'def 3 : N := s (s (s 0)).\n'
                '#EVAL add 2 3.\n',
                's (s (s (s (s 0))))\n',
            ),
            (
                'B : Type.\n'
                'true : B.\n'
                'false : B.\n'
                'def and : B -> B -> B.\n'
                '[b] and true b --> b.\n'
                '[b] and false b --> false.\n'
                '#EVAL and true false.\n'
                '#EVAL and true true.\n',
                'false\ntrue\n',
            ),
            (
                'List : Type.\n'
                'nil : List.\n'
                'cons : List -> List -> List.\n'
                'a : List.\n'
                'b : List.\n'
                'def app : List -> List -> List.\n'
                '[ys] app nil ys --> ys.\n'
                '[x, xs, ys] app (cons x xs) ys --> cons x (app xs ys).\n'
                '#EVAL app (cons a nil) (cons b nil).\n',
                'cons a (cons b nil)\n',
            ),
            (
                emit_dedukti('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'N : Type.\n#EVAL undeclaredSym.\n',
    ),
    'pyramidscheme64008': (
        'Pyramid Scheme',
        '2D ASCII-art pyramid-tree Lisp esolang with ^ roots, / \\ edges, --- bases, out, chr, set, loop and ? / CPython WASI',
        'esolangs.org/wiki/Pyramid_Scheme',
        [
            (
                '    ^\n'
                '   / \\\n'
                '  /out\\\n'
                ' /-----\\\n'
                '    ^\n'
                '   / \\\n'
                '  / + \\\n'
                ' /-----\\\n'
                ' ^     ^\n'
                '/6\\   /7\\\n'
                '---   ---\n',
                '13',
            ),
            (
                '      ^\n'
                '     / \\\n'
                '    /out\\\n'
                '   /-----\\\n'
                '      ^\n'
                '     / \\\n'
                '    /chr\\\n'
                '   /-----\\\n'
                '      ^\n'
                '     / \\\n'
                '    / * \\\n'
                '   /-----\\\n'
                '   ^     ^\n'
                '  /8\\   /9\\\n'
                '  ---   ---\n',
                'H',
            ),
            (
                '      ^\n'
                '     / \\\n'
                '    /out\\\n'
                '   /-----\\\n'
                '      ^\n'
                '     / \\\n'
                '    / ? \\\n'
                '   /-----\\\n'
                '  ^    ^  ^\n'
                ' /<\\  /1\\/2\\\n'
                ' ---  ------\n'
                '^   ^\n'
                '/3\\/5\\\n'
                '------\n',
                '1',
            ),
            (
                emit_pyramidscheme('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'Not a pyramid\n',
    ),
    'aluasm64008': (
        'AluAsm',
        'AluVM deterministic RISC assembly with registers, put, add/sub/mul, eq/lt/gt, jif CO, jmp, call, ret, CK flag and puts / CPython WASI',
        'github.com/AluVM/aluasm',
        [
            (
                '  put a16, 0\n'
                '  put a32, 1\n'
                'loop:\n'
                '  add a16, a32\n'
                '  add a32, 1\n'
                '  gt a32, 5\n'
                '  jif CO, done\n'
                '  jmp loop\n'
                'done:\n'
                '  out a16\n'
                '  hlt\n',
                '15\n',
            ),
            (
                '  put a16, 6\n'
                '  put a32, 7\n'
                '  call mul_fn\n'
                '  out a16\n'
                '  hlt\n'
                'mul_fn:\n'
                '  mul a16, a32\n'
                '  ret\n',
                '42\n',
            ),
            (
                '  puts "ALU="\n'
                '  put u16, 100\n'
                '  sub u16, 58\n'
                '  out u16\n'
                '  hlt\n',
                'ALU=42\n',
            ),
            (
                emit_aluasm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '  put u16, 1\n  sub u16, 5\n  hlt\n',
    ),
    'povray64008': (
        'POV-Ray SDL',
        'POV-Ray Scene Description Language with #declare/#local/#macro/#for/#if, 3D vectors, vdot/vcross/vlength, sphere/box and #debug / CPython WASI',
        'en.wikipedia.org/wiki/POV-Ray',
        [
            (
                '#declare A = <1, 2, 3>;\n'
                '#declare B = <4, 5, 6>;\n'
                '#declare D = vdot(A, B);\n'
                '#declare C = vcross(x, y);\n'
                '#debug concat("DOT=", str(D, 0, 0), " C=", C, "\\n")\n',
                'DOT=32 C=<0, 0, 1>\n',
            ),
            (
                '#macro AddScaled(P, S)\n'
                '  #local R = P * S;\n'
                '  #debug concat(R, "\\n")\n'
                '#end\n'
                'AddScaled(<2, 3, 4>, 5)\n',
                '<10, 15, 20>\n',
            ),
            (
                '#declare Sum = 0;\n'
                '#for (I, 1, 5)\n'
                '  #declare Sum = Sum + I;\n'
                '#end\n'
                'sphere { <0, Sum, 0>, 1 }\n'
                '#debug concat("S=", str(Sum, 0, 0), "\\n")\n',
                'S=15\n',
            ),
            (
                emit_povray('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '#debug missingVar\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp64008a.py', k], tests, ref)
