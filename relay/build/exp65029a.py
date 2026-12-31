import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_chuck_chout(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'chout <= Std.chr({ord(part)});')
        else:
            out.append(f'chout <= "{part}";')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_chuck_chout(a) + [f'chout <= "{D}";'] + _encode_chuck_chout(b)
    t = Source('\n'.join(body) + '\n')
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
    'chuck65029': ['ChucK', 'Strongly-timed concurrent audio language with => chuck operator and <<< >>> output / QuickJS'],
}

wrap = {'chuck65029': emit}

bad = [
    b'<<< "unclosed >>>;\n',
    b'<<< unknown_chuck_var >>>;\n',
    b'10 => ;\n',
]

_TESTS = [
    (
        '<<< "Hello world!" >>>;\n'
        '10 => int x;\n'
        '<<< "x=", x >>>;\n',
        'Hello world!\nx= 10\n',
    ),
    (
        'fun int fact(int n) {\n'
        '  if (n <= 1) return 1;\n'
        '  return n * fact(n - 1);\n'
        '}\n'
        '<<< fact(5) >>>;\n',
        '120\n',
    ),
    (
        'class Accum {\n'
        '  int total;\n'
        '  fun void add(int v) { total + v => total; }\n'
        '  fun int get() { return total; }\n'
        '}\n'
        'Accum a;\n'
        '1 => int i;\n'
        'while (i <= 4) {\n'
        '  a.add(i * i);\n'
        '  i++;\n'
        '}\n'
        '<<< a.get() >>>;\n',
        '30\n',
    ),
]


def register(reg):
    reg(
        'chuck65029',
        'qjs',
        ['--std', '--script', '/tools/exp65029a_chuck65029.js'],
        _TESTS,
        'https://rosettacode.org/wiki/Category:ChucK',
    )
