import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_computest_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f])', s):
        if not part:
            continue
        if len(part) == 1 and ord(part) < 32:
            out.append(f'TC:{ord(part)}')
        else:
            out.append(f'TL:{part}')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _encode_computest_lines(a) + [f'TL:{D}'] + _encode_computest_lines(b) + ['E:']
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
    'computest61023': ['COMPUTEST', 'UCSF CAI dialogue and testing language (Starkweather 1962) / Python'],
}

wrap = {'computest61023': emit}

bad = [
    b'C:#X = 1 / 0\nE:\n',
    b'J:*MISSING\nE:\n',
    b'NOT_A_COMMAND\n',
]

_TESTS = [
    (
        'R: Interactive CAI match and conditional branch\n'
        'DATA:Bemer COMTRAN\n'
        'A:#ANS\n'
        'M:comtran,cobol\n'
        'TY:PASS\n'
        'JN:*FAIL\n'
        'E:\n'
        '*FAIL\n'
        'T:FAIL\n'
        'E:\n',
        'PASS\n',
    ),
    (
        'C:#I = 1\n'
        'C:#ACC = 1\n'
        '*LOOP\n'
        'J(#I > 5):*DONE\n'
        'C:#ACC = #ACC * #I\n'
        'C:#I = #I + 1\n'
        'J:*LOOP\n'
        '*DONE\n'
        'T:#ACC\n'
        'E:\n',
        '120\n',
    ),
    (
        'U:*GREET\n'
        'T:END\n'
        'E:\n'
        '*GREET\n'
        'T:HI\n'
        'RET:\n',
        'HI\nEND\n',
    ),
    (
        emit('UCSF\n__INSERT_TABLE__\nCAI\n').replace(D, '1964'),
        'UCSF\n1964\nCAI\n',
    ),
]


def register(reg):
    reg(
        'computest61023',
        'python',
        ['-B', '/tools/exp610_a23_exp61023h.py', 'computest61023'],
        _TESTS,
        'pldb.io/concepts/computest.html',
    )
