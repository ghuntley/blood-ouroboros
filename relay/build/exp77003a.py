D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _chunk_dq(s, size=32768):
    if not s:
        return []
    return [f'"{_escape_dq(s[i : i + size])}"' for i in range(0, len(s), size)]


def emit_zkl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    args = _chunk_dq(left) + [f'"{D}"'] + _chunk_dq(right)
    prog = 'print(' + ', '.join(args) + ');\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_taichi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = [
        'import taichi as ti\n',
        'ti.init(arch=ti.cpu)\n',
    ]
    for lit in _chunk_dq(left):
        lines.append(f'print({lit}, end="")\n')
    lines.append(f'print("{D}", end="")\n')
    for lit in _chunk_dq(right):
        lines.append(f'print({lit}, end="")\n')
    prog = ''.join(lines)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'zkl77003': [
        'zkl',
        'General-purpose OOP/functional curly-bracketed language (fcn, var, L(), .apply, .fmt, print/println) / QuickJS WASI',
    ],
    'taichi77003': [
        'Taichi',
        'Python-embedded parallel numerical DSL (@ti.kernel, @ti.func, ti.field, ti.Vector, struct-for) / CPython WASI',
    ],
}

wrap = {
    'zkl77003': emit_zkl,
    'taichi77003': emit_taichi,
}

tests = {
    'zkl77003': [
        ('print("Hello, World!")', 'Hello, World!'),
        (
            'fcn fact(x) {\n'
            '  if (x == 0) return(1);\n'
            '  return(x * fact(x - 1));\n'
            '}\n'
            'println("%s! = %s".fmt(5, fact(5)));\n',
            '5! = 120\n',
        ),
        (
            'var a = 1 + "2";\n'
            'var b = "1" + 2;\n'
            'var xs = L(1, 2, 3).apply(fcn(x) { x * x });\n'
            'println(a, ":", b, ":", xs[0], ",", xs[1], ",", xs[2]);\n',
            '3:12:1,4,9\n',
        ),
        (
            'var s = 0;\n'
            'var i = 1;\n'
            'while (i <= 5) {\n'
            '  if (i % 2 == 1) s = s + i;\n'
            '  i = i + 1;\n'
            '}\n'
            'print("sum=", s);\n',
            'sum=9',
        ),
    ],
    'taichi77003': [
        (
            'import taichi as ti\n'
            'ti.init(arch=ti.cpu)\n'
            'f = ti.field(ti.i32, shape=(6,))\n'
            '@ti.kernel\n'
            'def fill():\n'
            '    for i in f:\n'
            '        f[i] = i * i\n'
            'fill()\n'
            'print(",".join(str(f[i]) for i in range(6)))\n',
            '0,1,4,9,16,25\n',
        ),
        (
            'import taichi as ti\n'
            'ti.init(arch=ti.cpu)\n'
            'grid = ti.field(dtype=ti.i32, shape=(3, 4))\n'
            '@ti.func\n'
            'def complex_norm_sq(x, y):\n'
            '    z = ti.Vector([x, y])\n'
            '    return int(z.norm_sqr())\n'
            '@ti.kernel\n'
            'def compute():\n'
            '    for i, j in grid:\n'
            '        grid[i, j] = complex_norm_sq(i, j)\n'
            'compute()\n'
            'print(grid[2, 3], grid[1, 2])\n',
            '13 5\n',
        ),
        (
            'import taichi as ti\n'
            'ti.init(arch=ti.cpu)\n'
            'total = ti.field(ti.i32, shape=())\n'
            '@ti.kernel\n'
            'def sum_rect(n: ti.i32, m: ti.i32):\n'
            '    for i, j in ti.ndrange(n, m):\n'
            '        ti.atomic_add(total[None], i + j)\n'
            'sum_rect(3, 4)\n'
            'print(total[None])\n',
            '30\n',
        ),
    ],
}

bad = {
    'zkl77003': [
        'print("unterminated',
        'undefined_identifier + 1',
        'fcn broken(x) { return(x);',
    ],
    'taichi77003': [
        'print("plain python without taichi")\n',
        'import taichi as ti\nprint("missing ti.init")\n',
        'import taichi as ti\nti.init(arch=ti.cpu)\n@ti.func\ndef dev(x):\n    return x + 1\nprint(dev(2))\n',
    ],
}


def register(reg):
    reg(
        'zkl77003',
        'qjs',
        ['--std', '--script', '/tools/exp77003a_zkl77003.js'],
        tests['zkl77003'],
        'https://tio.run/#zkl',
    )
    reg(
        'taichi77003',
        'python',
        ['-B', '/tools/exp77003a.py', 'taichi77003'],
        tests['taichi77003'],
        'https://github.com/taichi-dev/taichi',
    )
