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


def _escape_arch_str(s):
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
        "import ./inc/basics.arch\n\n"
        "func main()\n"
        '\tprint("' + _escape_arch_str(left) + D + _escape_arch_str(right) + '")\n'
        "\tret\n"
        "end\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'architech79027': ['Architech', 'EasyDevCpp Architech minimal C++-targeted language (import, func/ret/end, var $x, print/println, + concat, #/#cs..#ce) / QuickJS WASI'],
}

wrap = {'architech79027': emit}

tests = {
    'architech79027': [
        (
            'import ./basics.arch\n\nfunc main()\n\tprint("Hello World!")\n\tret\nend\n',
            'Hello World!',
        ),
        (
            '#cs\n  block comment\n#ce\nimport ./inc/basics.arch\n\nfunc main()\n\tvar $name = "Arch"\n\t$name = $name + "itech"\n\tprintln("Hello, " + $name + "!") # inline comment\n\tret\nend\n',
            'Hello, Architech!\n',
        ),
        (
            'func compute()\n\tvar $x = 6 * 7 - 2\n\tret $x\nend\n\nfunc main()\n\tprintln("ans=" + compute())\n\tret\nend\n',
            'ans=40\n',
        ),
        (
            'func main()\n\tvar $s = "A"\n\t$s = $s + "B"\n\tprint($s)\n\tprintln("C")\n\tret\nend\n',
            'ABC\n',
        ),
    ],
}

bad = {
    'architech79027': 'func helper()\n\tprint($undeclared)\n\tret\nend\n',
}


def register(reg):
    reg(
        'architech79027',
        'qjs',
        ['--std', '--script', '/tools/exp79027a_architech79027.js'],
        tests['architech79027'],
        'https://github.com/EasyDevCpp/Architech',
    )
