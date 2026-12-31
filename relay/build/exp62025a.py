import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_pil_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'TYPE_CHAR {ord(part)}')
        else:
            out.append(f'TYPE_RAW "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _encode_pil_lines(a) + [f'TYPE_RAW "{D}"'] + _encode_pil_lines(b) + ['STOP']
    t = Source('\n'.join(lines) + '\n')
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
    'pil62025': ['PIL', 'Pittsburgh Interpretative Language (JOSS-derived, Univ. of Pittsburgh 1966) / QuickJS'],
}

wrap = {'pil62025': emit}

bad = [
    b'TYPE 1 / 0\n',
    b'DO PART 99\n',
    b'TYPE "unterminated\n',
]

_TESTS = [
    (
        '* 1.1 IF X > 3; DONE\n'
        '* 1.2 S = S + X * X\n'
        '* 1.3 X = X + 1\n'
        '* 1.4 DO PART 1\n'
        'SET X = 1\n'
        'SET S = 0\n'
        'DO PART 1\n'
        'TYPE S\n',
        '14\n',
    ),
    (
        'SET A = 0\n'
        'FOR K = 1 (2) 7: SET A = A + K\n'
        'TYPE "SUM=", A\n',
        'SUM= 16\n',
    ),
    (
        'SET P = 2 ** 5 + 10\n'
        'TYPE P\n',
        '42\n',
    ),
    (
        emit('PIL\n__INSERT_TABLE__\nMTS\n').replace(D, 'OK'),
        'PIL\nOK\nMTS\n',
    ),
]


def register(reg):
    reg(
        'pil62025',
        'qjs',
        ['--std', '--script', '/tools/exp62025a_pil62025.js'],
        _TESTS,
        'try-mts.com/pil/',
    )
