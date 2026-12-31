D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print(('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "')), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_quartzbyte(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    text = (
        'int main():\n'
        '    printf("%s", "'
        + _escape_c_double(a)
        + D
        + _escape_c_double(b)
        + '")\n'
        'end!\n'
    )
    return _make_source(raw, text, 'quartzbyte82049')


def emit_fluxus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Fluxus System.println wrapper requires trailing LF')
    a, b = raw[:-1].split(D)
    text = 'System.println("' + _escape_c_double(a) + D + _escape_c_double(b) + '");\n'
    return _make_source(raw, text, 'fluxus82049')


wrap = {
    'quartzbyte82049': emit_quartzbyte,
    'fluxus82049': emit_fluxus,
}


_QB_FIB = (
    'int main():\n'
    '    func fibonacci:\n'
    '        var a = 0\n'
    '        var b = 1\n'
    '        var i = 0\n'
    '        while i < fib_n:\n'
    '            var tmp = a + b\n'
    '            a = b\n'
    '            b = tmp\n'
    '            i = i + 1\n'
    '        fib_result = a\n'
    '    end!\n'
    '    var fib_n = 10\n'
    '    var fib_result = 0\n'
    '    fibonacci()\n'
    '    printf("fib(10)=%d\\n", fib_result)\n'
    '    util::2 ^ 10\n'
    'end!\n'
)

_QB_OOP = (
    'class Shape:\n'
    '    var scale = 3\n'
    '    method describe:\n'
    '        print(typeof(this))\n'
    '    end!\n'
    'end!\n'
    'class Box extends Shape:\n'
    '    var side = 5\n'
    '    init:\n'
    '        this.side = 5\n'
    '    end!\n'
    '    method area:\n'
    '        print(this.side * this.side * this.scale)\n'
    '    end!\n'
    'end!\n'
    'int main():\n'
    '    var b = new Box()\n'
    '    b.describe()\n'
    '    print(instanceof(b, Shape))\n'
    '    b.area()\n'
    '    var acc = 0\n'
    '    for n in range(1, 5):\n'
    '        acc = acc + n\n'
    '    print(acc)\n'
    'end!\n'
)

_QB_LOOP = (
    'int main():\n'
    '    var arr = [2, 4]\n'
    '    arr = arr + [9]\n'
    '    var sum = 0\n'
    '    var i = 0\n'
    '    loop:\n'
    '        if i >= len(arr):\n'
    '            break\n'
    '        end!\n'
    '        sum = sum + arr[i]\n'
    '        i = i + 1\n'
    '    end!\n'
    '    repeat 2 times:\n'
    '        sum = sum + 1\n'
    '    end!\n'
    '    util::factorial(6)\n'
    '    printf("sum=%d\\n", sum)\n'
    'end!\n'
)

_FL_ALIAS = (
    '0I32 = 1I32;\n'
    'System.println(0I32 as Str);\n'
    'let a = 0U32;\n'
    'a = 5I32;\n'
    'System.println(0U32 as Str);\n'
    'let b = new 10U32;\n'
    'b = 99I32;\n'
    'System.println(10U32 as Str);\n'
    'System.println(b as Str);\n'
)

_FL_LOOP = (
    'let i = 0I32;\n'
    'let sum = new 0I32;\n'
    'do when i < 5I32 {\n'
    '    sum = sum + i;\n'
    '    i = i + 1I32;\n'
    '}\n'
    'System.println(sum as Str);\n'
    'let arr = [10I32, 20I32, 30I32];\n'
    'System.println(arr[1I32] as Str);\n'
    'let zeros = [42I8; 3I32];\n'
    'System.println(zeros[2I32] as Str);\n'
)

_FL_WHEN = (
    'let flag = new 0I32;\n'
    'let acc = new 0I32;\n'
    'when flag == 1I32 {\n'
    '    acc = acc + 42I32;\n'
    '    flag = 0I32;\n'
    '}\n'
    'flag = 1I32;\n'
    'flag = 1I32;\n'
    'System.println(acc as Str);\n'
)

SPECS = {
    'quartzbyte82049': (
        'QuartzByte',
        'Stack-VM compiled language with f128 math, OOP, and C-style printf / CPython WASI',
        'https://github.com/NeonXCompany/QuartzByte',
        [
            (_QB_FIB, 'fib(10)=55\n1024\n'),
            (_QB_OOP, 'Box\ntrue\n75\n10\n'),
            (_QB_LOOP, '720\nsum=17\n'),
            (
                emit_quartzbyte('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z%s'),
                'a"b\\c\nZ%s\n',
            ),
        ],
        [
            'print("missing main")\n',
            'int main():\n    print("unterminated)\nend!\n',
            'int main():\n    var x = 1 / 0\nend!\n',
            'int main():\n    unknown_token @@@\nend!\n',
        ],
    ),
    'fluxus82049': (
        'Fluxus',
        'Literal-cell aliasing and reactive when/do-when imperative language / CPython WASI',
        'https://github.com/Til7701/Fluxus',
        [
            (_FL_ALIAS, '1\n5\n10\n99\n'),
            (_FL_LOOP, '10\n20\n42\n'),
            (_FL_WHEN, '84\n'),
            (
                emit_fluxus('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'Z\t!'),
                'a"b\\c\nZ\t!\n',
            ),
        ],
        [
            'let UpperName = 1I32;\n',
            'let x = 5I32\nSystem.println(x as Str);\n',
            'System.println("unterminated);\n',
            'let z = 10I32 / 0I32;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp82049a.py', k], tests, ref)
