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
    code = (
        'OUT -> text = "' + _esc(a) + '" + "' + D + '" + "' + _esc(b) + '"\n'
        '{ OUT -> text }\n'
    )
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
    'kgl65008': ['KGL', 'Knowledge Graph Language (capjamesg) semantic triple query language / Python'],
}

wrap = {
    'kgl65008': emit,
}

tests = [
    (
        'coffee -> isMadeBy -> Hasbean\n'
        'Hasbean -> Country -> UK\n'
        'coffee -> is -> "beverage\\n"\n'
        '{ coffee -> is }\n'
        '{ coffee -> isMadeBy }!\n',
        'beverage\n["UK"]\n',
    ),
    (
        'a -> next -> b\n'
        'b -> next -> c\n'
        '{ a } <-> { c }\n'
        '{ a }#\n',
        'a -> b -> c\n1\n',
    ),
    (
        'album -> folklore -> "2020"\n'
        '{ album }?\n'
        '{ album -> folklore }\n',
        'true\n2020',
    ),
    (
        emit('kg\t"\n__INSERT_TABLE__\nok').replace(D, 'KGL'),
        'kg\t"\nKGL\nok',
    ),
]

bad = [
    'coffee -> is -> beverage\n',
    '{ nonexistent }\n',
    'unparseable line without arrow\n',
]


def register(reg):
    reg('kgl65008', 'python', ['-B', '/tools/exp65008a.py', 'kgl65008'], tests, 'https://github.com/capjamesg/knowledge-graph-language')
