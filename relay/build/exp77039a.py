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


def _escape_9_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'main {\n'
        '  print "' + _escape_9_str(left) + '";\n'
        '  print "' + D + '";\n'
        '  print "' + _escape_9_str(right) + '";\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'nine77039': ['9', 'Bounded-loop boolean-bit esolang compiling to 90 (declare, const, lambdas, subroutines, repeat/while/with, print) / QuickJS WASI'],
}

wrap = {'nine77039': emit}

tests = {
    'nine77039': [
        (
            'nand(x, y) => !(x & y)\n'
            'hello {\n'
            '  print "Hello, World!";\n'
            '}\n'
            'main {\n'
            '  print nand(1, 0);\n'
            '  print ~1 | 0;\n'
            '  print "\\n";\n'
            '  run hello;\n'
            '}\n',
            '10\nHello, World!',
        ),
        (
            'declare a;\n'
            'declare b;\n'
            'main {\n'
            '  a++;\n'
            '  b += a & 1;\n'
            '  if b {\n'
            '    print a;\n'
            '  }\n'
            '  print "ok" ? (a & b);\n'
            '  print "no" ? (!b);\n'
            '}\n',
            '1ok',
        ),
        (
            'const rows = 4;\n'
            'main {\n'
            '  repeat rows with idx {\n'
            '    repeat idx {\n'
            '      print "1";\n'
            '    }\n'
            '    with 2 {\n'
            '      print "*";\n'
            '    }\n'
            '    print "\\n";\n'
            '  }\n'
            '}\n',
            '\n1\n11*\n111\n',
        ),
    ],
}

bad = {
    'nine77039': (
        'main {\n'
        '  declare x;\n'
        '  x++;\n'
        '  print x;\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'nine77039',
        'qjs',
        ['--std', '--script', '/tools/exp77039a_nine77039.js'],
        tests['nine77039'],
        'esolangs.org/wiki/9',
    )
