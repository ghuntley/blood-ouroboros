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


def _escape_miri_str(s):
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main()\n'
        '    print("' + _escape_miri_str(left) + D + _escape_miri_str(right) + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'miri79047': ['miri', 'Miri GPU-first statically-typed language (fn, gpu let/var, forall, out, List, f-strings, print/println) / QuickJS WASI'],
}

wrap = {'miri79047': emit}

tests = {
    'miri79047': [
        (
            'fn grade(points int) String\n'
            '    "pass" if points >= 50 else "fail"\n\n'
            'gpu let exam = [40, 35, 20, 10]\n'
            'gpu let homework = [30, 10, 25, 45]\n'
            'gpu var total = [0, 0, 0, 0]\n\n'
            'forall i in 0..4\n'
            '    total[i] = exam[i] + homework[i]\n\n'
            'let result = total\n'
            'for points in result\n'
            '    println(f"{points} {grade(points)}")\n',
            '70 pass\n45 fail\n45 fail\n55 pass\n',
        ),
        (
            'fn scale(a out Array<int, 4>)\n'
            '    forall i in 0..a.length()\n'
            '        a[i] = a[i] * 2\n\n'
            'fn main()\n'
            '    var cpu = [1, 2, 3, 4]\n'
            '    gpu var dev = [1, 2, 3, 4]\n'
            '    scale(cpu)\n'
            '    scale(dev)\n'
            '    gpu let x = [1.0, 2.0, 3.0, 4.0]\n'
            '    gpu let y = [5.0, 6.0, 7.0, 8.0]\n'
            '    gpu var dst = [0.0, 0.0, 0.0, 0.0]\n'
            '    let a = 2.0\n'
            '    forall i in 0..x.length()\n'
            '        dst[i] = a * x[i] + y[i]\n'
            '    let result = dst\n'
            '    println(f"{cpu[3]} {dev[2]} | {result[0]} {result[1]} {result[2]} {result[3]}")\n',
            '8 6 | 7.0 10.0 13.0 16.0\n',
        ),
        (
            'use system.collections.list\n\n'
            'let a = List([1, 2, 3])\n'
            'var b = a\n'
            'b.push(4)\n'
            'let head = a.first() ?? 0\n'
            'println(f"{a.length()} {b.length()} {head + 10}")\n',
            '3 4 11\n',
        ),
        (
            'fn fact(n int) int\n'
            '    var acc = 1\n'
            '    var k = n\n'
            '    while k > 1 and not (k == 0)\n'
            '        acc = acc * k\n'
            '        k = k - 1\n'
            '    return acc\n\n'
            'fn main()\n'
            '    let v = fact(5)\n'
            '    if v > 100 or v == 0\n'
            '        println(v)\n'
            '    else\n'
            '        println(0)\n',
            '120\n',
        ),
    ],
}

bad = {
    'miri79047': (
        'use system.collections.list\n\n'
        'let scores = List([90, 75])\n'
        'let best = scores.first()\n'
        'println(f"{best + 10}")\n'
    ),
}


def register(reg):
    reg(
        'miri79047',
        'qjs',
        ['--std', '--script', '/tools/exp79047a_miri79047.js'],
        tests['miri79047'],
        'https://github.com/miri-lang/miri',
    )
