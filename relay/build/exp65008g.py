# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = '<PRINC "' + _esc(a) + '"><PRINC "' + D + '"><PRINC "' + _esc(b) + '">\n'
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
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'mdl65008': ['MDL', 'MIT MDL (Muddle, 1971) Lisp descendant with <> forms / Python'],
}

wrap = {
    'mdl65008': emit,
}

tests = [
    (
        '<DEFINE SQUARE (X) <* .X .X>>\n'
        '<PRINC <SQUARE 9>>\n'
        '<CRLF>\n',
        '81\n',
    ),
    (
        '<PROG ((I 1) (SUM 0))\n'
        '  <REPEAT ()\n'
        '    <COND (<G? .I 4> <RETURN .SUM>)>\n'
        '    <SET SUM <+ .SUM .I>>\n'
        '    <SET I <+ .I 1>>>>\n'
        '<PRINC "PROG-OK">\n',
        'PROG-OK',
    ),
    (
        '<SETG TITLE "ZORK">\n'
        '<PRINC ,TITLE>\n',
        'ZORK',
    ),
    (
        emit('md\t"\n__INSERT_TABLE__\nok').replace(D, 'MDL'),
        'md\t"\nMDL\nok',
    ),
]

bad = [
    '<PRINC .UNDEFINED_LOCAL>\n',
    '<UNKNOWN-SUBR 1 2>\n',
    '<DEFINE UNCLOSED (X)\n',
]


def register(reg):
    reg('mdl65008', 'python', ['-B', '/tools/exp65008a.py', 'mdl65008'], tests, 'https://en.wikipedia.org/wiki/MDL_(programming_language)')
