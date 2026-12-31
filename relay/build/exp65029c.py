import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_mirth_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    {ord(part)} putchar')
        else:
            out.append(f'    "{part}" print')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_mirth_prints(a) + [f'    "{D}" print'] + _encode_mirth_prints(b)
    t = Source('module passthrough\ndef main {\n' + '\n'.join(body) + '\n}\n')
    t.raw = raw
    return t


def _split_for_wrap(t):
    assert t.count(D) == 1
    a, b = t.split(D)
    i = 0
    while f'@@T{i}@@' in a or f'@@T{i}@@' in b:
        i += 1
    tag = f'@@T{i}@@'
    return tag, json.dumps(a + tag + b, ensure_ascii=True)


def js_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'std.out.puts({lit}.split({json.dumps(tag)}).join("{D}"));\n'


def py_wrap(t):
    tag, lit = _split_for_wrap(t)
    return f'print({lit}.replace({json.dumps(tag)}, "{D}"), end="")\n'


labels = {
    'mirth65029': ['mirth', 'Strongly-typed concatenative functional language with stack effects and dip/if combinators / QuickJS'],
}

wrap = {'mirth65029': emit}

bad = [
    b'def broken { unknown_mirth_word }\n',
    b'def main { "unclosed }\n',
    b'def main { + }\n',
]

_TESTS = [
    (
        'module examples.hello\n'
        'import std.world\n'
        'def main {\n'
        '    "Hello, mirth!" print-ln\n'
        '}\n',
        'Hello, mirth!\n',
    ),
    (
        'def fact [ Int -- Int ] {\n'
        '    dup 1 <= if(drop 1, dup 1 - fact *)\n'
        '}\n'
        'def main {\n'
        '    5 fact str print-ln\n'
        '}\n',
        '120\n',
    ),
    (
        'def square [ Int -- Int ] { dup * }\n'
        'def main {\n'
        '    3 4 dip(square) + str print-ln\n'
        '    0\n'
        '    while(dup 3 <, dup str print "," print 1 +)\n'
        '    drop\n'
        '    "" print-ln\n'
        '}\n',
        '13\n0,1,2,\n',
    ),
]


def register(reg):
    reg(
        'mirth65029',
        'qjs',
        ['--std', '--script', '/tools/exp65029c_mirth65029.js'],
        _TESTS,
        'https://github.com/mirth-lang/mirth',
    )
