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
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'import std.io;\nio.out << "' + _escape_c_str(left) + D + _escape_c_str(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'nullc79033': ['nullc', 'WheretIB nullc C-like statically-typed language (classes, namespaces, enums, auto, for-each, std.io) / QuickJS WASI'],
}

wrap = {'nullc79033': emit}

tests = {
    'nullc79033': [
        (
            'import std.io;\n'
            'class Acc {\n'
            '    int total;\n'
            '    void Acc(int init) { this.total = init; }\n'
            '    void add(int x) { this.total += x; }\n'
            '}\n'
            'Acc a = Acc(10);\n'
            'for (int i = 1; i <= 5; i++) {\n'
            '    a.add(i);\n'
            '}\n'
            'io.out << a.total << "\\n";\n',
            '25\n',
        ),
        (
            'import std.io;\n'
            'int fib(int n) {\n'
            '    return n <= 1 ? n : fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'auto v = fib(10);\n'
            'if (v == 55) {\n'
            '    io.out << "fib10=" << v;\n'
            '} else {\n'
            '    io.out << "err";\n'
            '}\n',
            'fib10=55',
        ),
        (
            'import std.io;\n'
            'namespace Math {\n'
            '    enum Mode { ADD = 1, XOR = 2 }\n'
            '    int apply(int m, int x, int y) {\n'
            '        switch (m) {\n'
            '            case Mode.ADD: return x + y;\n'
            '            case Mode.XOR: return x ^ y;\n'
            '            default: return 0;\n'
            '        }\n'
            '    }\n'
            '}\n'
            'int[3] nums = { 3, 5, 7 };\n'
            'int s = 0;\n'
            'for (int n in nums) {\n'
            '    s = Math.apply(Math.Mode.ADD, s, n);\n'
            '}\n'
            'io.out << Math.apply(Math.Mode.XOR, s, 6);\n',
            '9',
        ),
    ],
}

bad = {
    'nullc79033': 'int main( { return 1; }\n',
}


def register(reg):
    reg(
        'nullc79033',
        'qjs',
        ['--std', '--script', '/tools/exp79033a_nullc79033.js'],
        tests['nullc79033'],
        'github.com/WheretIB/nullc',
    )
