"""Builder module for Wave 790 Lane 26 (exp79026)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def _escape_dq(s, escape_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif escape_dollar and c == '$': out.append('\\$')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_cloxrs(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'printf("{_escape_dq(left)}{D}{_escape_dq(right)}");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_dfkup(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dfkup echo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = f"echo '{_escape_py_str(left)}{D}{_escape_py_str(right)}'\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_simpler(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('simpler sys.screen.print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main(sys) {\n'
        f'  sys.screen.print("{_escape_dq(left)}{D}{_escape_dq(right)}")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_pancake(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('pancake out wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    stmts = []
    for ln in lines:
        if D in ln:
            l_part, r_part = ln.split(D)
            stmts.append(f'  "{_escape_dq(l_part)}{D}{_escape_dq(r_part)}" out')
        else:
            stmts.append(f'  "{_escape_dq(ln)}" out')
    prog = 'global {\n' + '\n'.join(stmts) + '\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_anzen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('anzen print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        f'let out: @mut <- "{_escape_dq(left)}{D}{_escape_dq(right)}"\n'
        'print(out)\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _emit_bx_segments(s):
    out = []
    buf = []
    for ch in s:
        if ch == '$':
            if buf:
                out.append('$' + ''.join(buf) + '$[.>]')
                buf = []
            out.append('_24.')
        elif ch == '\x00':
            if buf:
                out.append('$' + ''.join(buf) + '$[.>]')
                buf = []
            out.append('_00.')
        else:
            buf.append(ch)
    if buf:
        out.append('$' + ''.join(buf) + '$[.>]')
    return ''.join(out)


def emit_bx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    l_cut = max(left.rfind('$'), left.rfind('\x00'))
    l_pre = left[:l_cut + 1] if l_cut >= 0 else ''
    l_tail = left[l_cut + 1:] if l_cut >= 0 else left

    r_cuts = [p for p in (right.find('$'), right.find('\x00')) if p >= 0]
    r_cut = min(r_cuts) if r_cuts else len(right)
    r_head = right[:r_cut]
    r_suf = right[r_cut:]

    prog = _emit_bx_segments(l_pre) + '$' + l_tail + D + r_head + '$[.>]' + _emit_bx_segments(r_suf)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cloxrs79026': ['cloxrs', 'Rust clox Lox dialect (printf, string*num repeat, string+any concat, nil missing fields) / CPython WASI'],
    'dfkup79026': ['dfkup', 'DFkup indent-based typed scripting language (var/let/const, fn/func generics, &, $interp) / CPython WASI'],
    'simpler79026': ['simpler', 'Simpler capability- and effect-checked message-send language (main(sys), !IO, Str/List/Map) / CPython WASI'],
    'pancake79026': ['pancake', 'Pancake stack-oriented language (global/public/private procedures, $1..$n, ?.. conditionals, to) / CPython WASI'],
    'anzen79026': ['anzen', 'Anzen three-assignment language (<- move, &- alias, := deep copy, @mut, print) / CPython WASI'],
    'bx79026': ['Brainfuck extended', 'None1 Brainfuck extended (Bx) with 8-bit register, _XX hex, $string$, ?...:... conditional / QuickJS WASI'],
}

wrap = {
    'cloxrs79026': emit_cloxrs,
    'dfkup79026': emit_dfkup,
    'simpler79026': emit_simpler,
    'pancake79026': emit_pancake,
    'anzen79026': emit_anzen,
    'bx79026': emit_bx,
}

tests = {
    'cloxrs79026': [
        (
            'print "ab" * 3;\n'
            'print "val=" + 42;\n',
            'ababab\nval=42\n',
        ),
        (
            'class Base {\n'
            '  greet() { return "hi"; }\n'
            '}\n'
            'class Sub < Base {\n'
            '  greet() { return super.greet() + "!"; }\n'
            '}\n'
            'var s = Sub();\n'
            'printf(s.missing);\n'
            'printf(s.greet());\n',
            'nilhi!',
        ),
        (
            'fun makeCounter() {\n'
            '  var n = 0;\n'
            '  fun inc() { n = n + 1; return n; }\n'
            '  return inc;\n'
            '}\n'
            'var c = makeCounter();\n'
            'print c();\n'
            'print c();\n'
            'var sum = 0;\n'
            'for (var i = 1; i <= 5; i = i + 1) sum = sum + i;\n'
            'print sum;\n',
            '1\n2\n15\n',
        ),
    ],
    'dfkup79026': [
        (
            'var score = 42\n'
            'score = score + 8\n'
            'let name = "dfkup"\n'
            'if score > 45:\n'
            '  echo "Hi, " & "$name=$score"\n'
            'else:\n'
            '  echo "low"\n',
            'Hi, dfkup=50\n',
        ),
        (
            'fn add(a, b: int): int =\n'
            '  result = a + b\n'
            '\n'
            'var total = 0\n'
            'for i in 1..5:\n'
            '  total = add(total, i)\n'
            'echo total\n',
            '15\n',
        ),
        (
            'func first[T: array[string]](xs: T): string =\n'
            '  return xs[0]\n'
            '\n'
            'var items = ["alpha", "beta"]\n'
            'echo first(items)\n',
            'alpha\n',
        ),
    ],
    'simpler79026': [
        (
            'greet(screen : Screen, who : Str) !IO {\n'
            '  screen.print("hello, ".concat(who).replace("world", "simpler"))\n'
            '}\n'
            'main(sys) {\n'
            '  greet(sys.screen, "world")\n'
            '}\n',
            'hello, simpler\n',
        ),
        (
            'main(sys) {\n'
            '  counts = Map()\n'
            '  words = ["b", "a", "b"]\n'
            '  words.each { w in counts.set(w, counts.get(w) + 1) }\n'
            '  counts.byValue.each { k in sys.screen.print(k.concat(":").concat(counts.get(k).toStr)) }\n'
            '}\n',
            'b:2\na:1\n',
        ),
        (
            'fact(n : Int) : Int {\n'
            '  if n <= 1 { 1 } else { n * fact(n - 1) }\n'
            '}\n'
            'main(sys) {\n'
            '  sys.screen.print(fact(5).toStr)\n'
            '}\n',
            '120\n',
        ),
    ],
    'pancake79026': [
        (
            'private factorial 1 {\n'
            '    1 $1 = ? 1 ret .\n'
            '    1 $1 - factorial $1 *\n'
            '}\n'
            'global {\n'
            '    5 factorial out\n'
            '}\n',
            '120\n',
        ),
        (
            'public pushPair 0 {\n'
            '    2 3\n'
            '}\n'
            'global {\n'
            '    1 pushPair rot out out out\n'
            '    4 to x\n'
            '    x 5 + out\n'
            '}\n',
            '1\n3\n2\n9\n',
        ),
        (
            'global {\n'
            '    ; boolean ops and conditional\n'
            '    true false | true & ? "yes" out .\n'
            '    1 2 = ! ? "neq" out .\n'
            '}\n',
            'yes\nneq\n',
        ),
    ],
    'anzen79026': [
        (
            'let x: @mut <- "Hello, World!"\n'
            'print(x)\n'
            'let y: @mut &- x\n'
            'print(y)\n'
            'x := "Hi, Universe!"\n'
            'print(y)\n',
            'Hello, World!\nHello, World!\nHi, Universe!\n',
        ),
        (
            'let a: @mut <- "one"\n'
            'let b: @mut := a\n'
            'a := "two"\n'
            'print(a)\n'
            'print(b)\n',
            'two\none\n',
        ),
        (
            '// move and rebind\n'
            'let src: @mut <- "payload"\n'
            'let dst: @mut <- src\n'
            'src <- "fresh"\n'
            'print(dst)\n'
            'print(src)\n',
            'payload\nfresh\n',
        ),
    ],
    'bx79026': [
        (
            '_48._65._6c.._6f._20._57._6f._72._6c._64._21.',
            'Hello World!',
        ),
        (
            '#factorial of 5#\n'
            '_05?+\\[*\\]%):_01)\'',
            '120',
        ),
        (
            '_0A@_03+~}$ok$[.>]',
            '0Dok',
        ),
    ],
}

bad = {
    'cloxrs79026': 'fun f() { return 1; }\nprint f(1);\n',
    'dfkup79026': 'let x = 1\nx = 2\n',
    'simpler79026': 'badfn(screen : Screen) {\n  screen.print("no effect")\n}\nmain(sys) {\n  badfn(sys.screen)\n}\n',
    'pancake79026': 'global {\n  1 +\n}\n',
    'anzen79026': 'let a: @mut <- "x"\nlet b: @mut <- a\nprint(a)\n',
    'bx79026': '_05[+',
}


def register(reg):
    reg(
        'cloxrs79026',
        'python',
        ['-B', '/tools/exp79026a.py', 'cloxrs79026'],
        tests['cloxrs79026'],
        'https://github.com/aurelilia/cloxrs',
    )
    reg(
        'dfkup79026',
        'python',
        ['-B', '/tools/exp79026a.py', 'dfkup79026'],
        tests['dfkup79026'],
        'https://github.com/dfkup/dfkup',
    )
    reg(
        'simpler79026',
        'python',
        ['-B', '/tools/exp79026a.py', 'simpler79026'],
        tests['simpler79026'],
        'https://github.com/isene/simpler',
    )
    reg(
        'pancake79026',
        'python',
        ['-B', '/tools/exp79026a.py', 'pancake79026'],
        tests['pancake79026'],
        'https://github.com/ab9st8/pancake',
    )
    reg(
        'anzen79026',
        'python',
        ['-B', '/tools/exp79026a.py', 'anzen79026'],
        tests['anzen79026'],
        'https://github.com/anzen-lang/anzen',
    )
    reg(
        'bx79026',
        'qjs',
        ['--std', '--script', '/tools/exp79026a_bx79026.js'],
        tests['bx79026'],
        'https://esolangs.org/wiki/Brainfuck_extended',
    )
