import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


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


def _escape_c(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o == 7: out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "fn print(s)\n"
        "{\n"
        "    while (#s) {\n"
        "        putchar(#s);\n"
        "        s = s + 1;\n"
        "    }\n"
        "}\n\n"
        "fn main()\n"
        "{\n"
        f'    print("{_escape_c(left)}{D}{_escape_c(right)}");\n'
        "}\n"
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'notabc79048': ['not-abc', 'Michael Lehn minimal self-hosting 64-bit systems language (fn, local/global, &/*/# pointers, while/if/else, putchar/malloc) / QuickJS WASI'],
}

wrap = {'notabc79048': emit}

tests = {
    'notabc79048': [
        (
            'fn print(s)\n'
            '{\n'
            '    while (#s) {\n'
            '        putchar(#s);\n'
            '        s = s + 1;\n'
            '    }\n'
            '}\n'
            'fn println(s) { print(s); putchar(\'\\n\'); }\n'
            'fn main() { println("hello, world!"); }\n',
            'hello, world!\n',
        ),
        (
            'fn putnum(n)\n'
            '{\n'
            '    if (n >= 10) { putnum(n / 10); }\n'
            '    putchar(\'0\' + (n % 10));\n'
            '}\n'
            'fn fact(n)\n'
            '{\n'
            '    if (n <= 1) { 1; } else { n * fact(n - 1); }\n'
            '}\n'
            'fn main() { putnum(fact(6)); putchar(\'\\n\'); }\n',
            '720\n',
        ),
        (
            'global acc;\n'
            'fn add_to(p, v) { *p = *p + v; }\n'
            'fn main()\n'
            '{\n'
            '    local buf, i;\n'
            '    acc = 65;\n'
            '    add_to(&acc, 3);\n'
            '    buf = malloc(16);\n'
            '    #buf = acc;\n'
            '    #(buf + 1) = \'!\';\n'
            '    i = 0;\n'
            '    while (i < 2) {\n'
            '        putchar(#(buf + i));\n'
            '        i = i + 1;\n'
            '    }\n'
            '    free(buf);\n'
            '}\n',
            'D!',
        ),
    ],
}

bad = {
    'notabc79048': 'fn main() { local x; x = 10 / 0; }\n',
}


def register(reg):
    reg(
        'notabc79048',
        'qjs',
        ['--std', '--script', '/tools/exp79048a_notabc79048.js'],
        tests['notabc79048'],
        'https://github.com/michael-lehn/not-abc',
    )
