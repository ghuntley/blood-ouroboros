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


def _escape_kode_single(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "process.stdout.write '" + _escape_kode_single(left) + D + _escape_kode_single(right) + "'\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'kode77014': [
        'kode',
        'monsterkodi kode CoffeeScript-compatible JS-transpiled language (ranges, is/empty/valid/each/copy/clone/eql/noon, classes) / QuickJS WASI',
    ],
}

wrap = {'kode77014': emit}

tests = {
    'kode77014': [
        (
            "a = 1...3\n"
            "b = [x*x for x in 1..3]\n"
            "c = (x+1 for x in [ 10 20 ])\n"
            "log a[-1], 'abc'[-2], b[1], c[0]\n",
            "2 b 4 11\n",
        ),
        (
            "t1 = 1 is 'number' and '' is 'string' and {} is Object and [] is Array\n"
            "t2 = 1 is Number or '' is String or [] is 'array'\n"
            "t3 = '0xFF' is num and '-4.536' is num and 42 is num\n"
            "t4 = '' is str and new String('abc') is str and {} is obj and not (null is obj)\n"
            "t5 = empty [] and empty {} and empty '' and empty null and empty NaN\n"
            "t6 = valid 0 and valid 'a' and valid [null] and valid Infinity\n"
            "log t1, t2, t3, t4, t5, t6\n",
            "true false true true true true\n",
        ),
        (
            "s = 'hi' each (c) -> c + c\n"
            "r = [1, 3] each (i, v) -> [1 - i, v * v]\n"
            "o = {a:1 b:3} each (k, v) -> ['_' + k, k + v]\n"
            "x = null\n"
            "for item in x\n"
            "  log 'unreachable'\n"
            "p = a:1 b:[2 3]\n"
            "q = clone p\n"
            "q.b[0] = 99\n"
            "log s, r[0], r[1], o._a, o._b, p eql q, p.b[0]\n",
            "hhii 9 1 a1 b3 false 2\n",
        ),
        (
            "class Box\n"
            "  @: (@v) ->\n"
            "  show: (tag) ->\n"
            "    if @v > 0 then tag + ':' + @v else 'empty'\n"
            "b = new Box 7\n"
            "n = noon x:1 y:2\n"
            "process.stdout.write b.show('ok') + '|' + (false ? 1 : 2) + '\\n' + n + '\\n'\n",
            "ok:7|2\nx   1\ny   2\n",
        ),
    ],
}

bad = {
    'kode77014': "x = 'unterminated string\nlog x\n",
}


def register(reg):
    reg(
        'kode77014',
        'qjs',
        ['--std', '--script', '/tools/exp77014a_kode77014.js'],
        tests['kode77014'],
        'https://github.com/monsterkodi/kode',
    )
