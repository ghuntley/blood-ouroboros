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
    code = 'The message is "' + _esc(a) + '" + "' + D + '" + "' + _esc(b) + '". What is the message?\n'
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
    'student63002': ['STUDENT', "Bobrow's 1964 algebra word-problem & string solver / Python"],
}

wrap = {
    'student63002': emit,
}

tests = [
    (
        'The sum of Tom and Mary is 36. Tom is twice Mary. What is Tom? What is Mary?\n',
        '24\n12',
    ),
    (
        'Alice weighs 120 pounds. Bob is 30 pounds less than Alice. How many is Bob?\n',
        '90',
    ),
    (
        'Rate is 20 percent of 250. Find Rate.\n',
        '50',
    ),
    (
        emit('s0\t"\n__INSERT_TABLE__\nend').replace(D, 'STU'),
        's0\t"\nSTU\nend',
    ),
]

bad = [
    'What is UnknownVar?\n',
    'X is 5. X is 9. What is X?\n',
    'Just words with no question or valid equation.\n',
]


def register(reg):
    reg('student63002', 'python', ['-B', '/tools/exp63002a.py', 'student63002'], tests, 'https://en.wikipedia.org/wiki/STUDENT')
