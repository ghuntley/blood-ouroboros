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


def _esc_spiral_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    body = _esc_spiral_str(left) + D + _esc_spiral_str(right)
    prog = (
        '// Spiral staged relay\n'
        'inl emit ~s : string = join s\n'
        'inl main () = emit "' + body + '"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'spiral77001': ['spiral', 'Marko Grdinic Spiral staged functional language (inl, let, join, ~ dyn, fun closures, typed primitives) / CPython WASI'],
}

wrap = {'spiral77001': emit}

tests = {
    'spiral77001': [
        (
            '// Staged partial evaluation with float literal propagation\n'
            'inl add a b = a + b\n'
            'inl main () =\n'
            '    inl x = 1f64\n'
            '    inl y = 2\n'
            '    add x y\n',
            '3.000000',
        ),
        (
            '// Join-point specialization via let and tuple return\n'
            'let add a b : i32 = a + b\n'
            'inl main () = add 1 2, add 3 4, add 5 6\n',
            '(3, 7, 11)',
        ),
        (
            '// Closure conversion under dyn pattern ~g\n'
            'inl add a b : i32 = a + b\n'
            'inl main () =\n'
            '    inl ~x = 1\n'
            '    inl ~y = 2\n'
            '    inl f z = add x y + z\n'
            '    inl ~g = f\n'
            '    g 3, g 4, g 5\n',
            '(6, 7, 8)',
        ),
        (
            '// Recursive join-point Fibonacci with runtime if\n'
            'let fib n : i32 =\n'
            '    if n <= 1 then n\n'
            '    else fib (n - 1) + fib (n - 2)\n'
            'inl main () = fib 10\n',
            '55',
        ),
    ],
}

bad = {
    'spiral77001': (
        '// Polymorphic main return (forall a {number}) must be rejected\n'
        'inl main () =\n'
        '    inl x = 1\n'
        '    inl y = 2\n'
        '    x + y\n'
    ),
}


def register(reg):
    reg(
        'spiral77001',
        'python',
        ['-B', '/tools/exp77001b_spiral77001.py'],
        tests['spiral77001'],
        'github.com/mrakgr/The-Spiral-Language',
    )
