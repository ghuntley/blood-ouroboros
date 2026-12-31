# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _emit_piece(s, lines):
    parts = s.split('\n')
    for idx, seg in enumerate(parts):
        if seg:
            i = 0
            n = len(seg)
            while i < n:
                ch = seg[i]
                o = ord(ch)
                if o < 32 or o >= 127:
                    lines.append('620,%d' % o)
                    i += 1
                elif ch == ' ':
                    lines.append('space')
                    i += 1
                else:
                    j = i
                    while j < n and 32 <= ord(seg[j]) < 127:
                        j += 1
                    lines.append('caption ' + seg[i:j])
                    i = j
        if idx + 1 < len(parts):
            lines.append('newline')


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = ['chapter 1']
    _emit_piece(a, lines)
    lines.append('caption ' + D)
    _emit_piece(b, lines)
    lines.append('stop')
    code = '\n'.join(lines) + '\n'
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'autocode60008': ['Autocode', 'Ferranti Mercury Autocode cycles, jumps, arrays, 620 and caption / C17 WASI'],
}

wrap = {
    'autocode60008': emit,
}

tests = [
    (
        'chapter 1\n'
        's = 0\n'
        'i = 1(1)5\n'
        's = s + i * i\n'
        'repeat\n'
        'print(s)1,0\n'
        'newline\n'
        'stop\n',
        '55\n',
    ),
    (
        'chapter 1\n'
        'n = 5\n'
        'f = 1\n'
        '1) jump 2, n <= 1\n'
        'f = f * n\n'
        'n = n - 1\n'
        'jump 1\n'
        '2) print(f)1,0\n'
        'space\n'
        '620,66\n'
        'stop\n',
        '120 B',
    ),
    (
        'chapter 1\n'
        'i = 1(1)3\n'
        'a(i) = i * 10\n'
        'repeat\n'
        'j = 2\n'
        'x = aj + phi sqrt(16)\n'
        'print(x, 1, 0)\n'
        'stop\n',
        '24',
    ),
    (
        emit('  hi\t!\n__INSERT_TABLE__end\n').replace(D, 'abXY'),
        '  hi\t!\nabXYend\n',
    ),
]

bad = [
    'repeat\nstop\n',
    'jump 99\nstop\n',
    'x = 1 / 0\nstop\n',
]


def register(reg):
    reg('autocode60008', 'exp60008b', [], tests, 'en.wikipedia.org/wiki/Autocode')
