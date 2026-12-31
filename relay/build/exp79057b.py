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


def _escape_c_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('rca print() requires a trailing newline')
    body = raw[:-1]
    left, right = body.split(D)
    prog = 'let s = "' + _escape_c_str(left) + D + _escape_c_str(right) + '"\nprint(s)\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'rca79057': ['rca', 'RCA AI-native statically typed indentation language (fn, let mut, Tensor, matmul, broadcasting, track/grad autodiff) / QuickJS WASI'],
}

wrap = {'rca79057': emit}

tests = {
    'rca79057': [
        (
            'fn add(a: Int, b: Int) -> Int:\n'
            '    return a + b\n'
            '\n'
            'fn fib(n: Int) -> Int:\n'
            '    if n <= 1:\n'
            '        return n\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            '\n'
            'let result = add(10, 20)\n'
            'print(result)\n'
            'print(fib(8))\n',
            '30\n21\n',
        ),
        (
            'let a = Tensor([[1.0, 2.0], [3.0, 4.0]])\n'
            'let b = Tensor([[5.0, 6.0], [7.0, 8.0]])\n'
            'print(matmul(a, b))\n'
            'print(a + Tensor([10.0, 20.0]))\n',
            'Tensor([[19.0, 22.0], [43.0, 50.0]])\n'
            'Tensor([[11.0, 22.0], [13.0, 24.0]])\n',
        ),
        (
            'let x = track(Tensor([2.0, 3.0]))\n'
            'let y = sum(x * x + Tensor([1.0, 1.0]))\n'
            'let g = grad(y, x)\n'
            'print(g)\n'
            'let mut acc = 0\n'
            'let mut i = 1\n'
            'while i <= 5:\n'
            '    if i == 4:\n'
            '        break\n'
            '    acc = acc + i * i\n'
            '    i = i + 1\n'
            'print(acc)\n',
            'Tensor([4.0, 6.0])\n14\n',
        ),
    ],
}

bad = {
    'rca79057': 'let x = 1\nx = 2\n',
}


def register(reg):
    reg(
        'rca79057',
        'qjs',
        ['--std', '--script', '/tools/exp79057b_rca79057.js'],
        tests['rca79057'],
        'https://github.com/Rochanhlua/rca',
    )
