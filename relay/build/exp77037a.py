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


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    return "std.out.puts('" + _escape_js_single(a) + "' + '" + D + "' + '" + _escape_js_single(b) + "')\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    return "print('" + _escape_py_str(a) + "' + '" + D + "' + '" + _escape_py_str(b) + "', end='')\n"


def _escape_c_dq(s):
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


def emit_gwion(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'<<<"{_escape_c_dq(left)}","{D}","{_escape_c_dq(right)}">>>;\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_crap(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '#include <stdio.h>\n'
        'main\n'
        f'    printf  "%s", "{_escape_c_dq(left)}"\n'
        f'    printf  "%s", """{D}"""\n'
        f'    printf  "%s", "{_escape_c_dq(right)}"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def _mcode_emit_bytes(s):
    return ''.join(f'4[{ord(c)}]:' for c in s)


def emit_mcode(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        f'$"{D}\n'
        '~\n'
        + _mcode_emit_bytes(left)
        + 'Hs\n'
        + '~Hs\n'
        + _mcode_emit_bytes(right)
        + 'H_\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'gwion77037': ['Gwion', 'ChucK-inspired strongly-timed musical PL (=> chuck, <<< >>> print, fun, if/for/while/repeat) / CPython WASI'],
    'crap77037': ['Crap', 'Concise RegEx-Aware Preprocessor (main, semantic indent, double-space args, repeat, for-in, unless/until, print.h, triple-quotes) / CPython WASI'],
    'mcode77037': ['M-Code', '32-bit self-modifying register/string-buffer esolang ($" string init, 4/5/6/A/B/C registers, |label|, arithmetic, jumps, H/;) / CPython WASI'],
}

wrap = {
    'gwion77037': emit_gwion,
    'crap77037': emit_crap,
    'mcode77037': emit_mcode,
}

tests = {
    'gwion77037': [
        (
            '<<<"Hello, World!", "">>>;\n',
            'Hello, World!',
        ),
        (
            '0 => int s;\n'
            'for (1 => int i; i <= 5; i++) {\n'
            '    s + i => s;\n'
            '}\n'
            '<<<"sum=", s, "\\n">>>;\n',
            'sum=15\n',
        ),
        (
            'fun int fact(int n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            '<<<fact(6)>>>;\n',
            '720',
        ),
    ],
    'crap77037': [
        (
            '#include <stdio.h>\n'
            'main\n'
            '    repeat  3\n'
            '        puts  "hi"\n',
            'hi\nhi\nhi\n',
        ),
        (
            '#include <stdio.h>\n'
            'main\n'
            '    int a[] = {2, 4, 6}\n'
            '    int j\n'
            '    for j in a\n'
            '        printf  "%i:%i ", j_index, j\n',
            '0:2 1:4 2:6 ',
        ),
        (
            '#include <stdio.h>\n'
            '#include "print.h"\n'
            '#define LIMIT 4\n'
            'main\n'
            '    int x = 1\n'
            '    until  x == LIMIT\n'
            '        unless  x == 2\n'
            '            print  x\n'
            '        x = x + 1\n'
            '    println  "done"\n',
            '1 3 done\n',
        ),
    ],
    'mcode77037': [
        (
            '4|data end|\n'
            'j|main|\n'
            '$ main\n'
            '}|$pos||data|\n'
            '.\n'
            'i|pos|\n'
            '}|pos|\n'
            '?|main|\n'
            ';\n'
            '_\n'
            '$data\n'
            'Hello,[32]world!\n'
            '$data end\n',
            'Hello, world!\n',
        ),
        (
            '4[6]5[7]*\n'
            '4[61]:\n'
            '3H_\n',
            '=42',
        ),
        (
            '$"AB\n'
            '$"XY\n'
            '^[0]o:~^[1]:H~H_\n',
            'XYYABB',
        ),
    ],
}

bad = {
    'gwion77037': '10 => int x\n<<<x>>>;\n',
    'crap77037': '#include <stdio.h>\nmain\n    puts  "unterminated\n',
    'mcode77037': '4|missing_label|H_\n',
}

REFS = {
    'gwion77037': 'https://github.com/fennecdjay/Gwion',
    'crap77037': 'https://github.com/themanyone/crap',
    'mcode77037': 'https://esolangs.org/wiki/M-Code',
}


def register(reg):
    for k in ('gwion77037', 'crap77037', 'mcode77037'):
        reg(k, 'python', ['-B', '/tools/exp77037a.py', k], tests[k], REFS[k])
