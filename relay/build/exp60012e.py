import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_cogo_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('NL')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'PRINT CHAR {ord(part)}')
        else:
            out.append(f'PRINT "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = ['JOB OUROBOROS'] + _encode_cogo_lines(a) + [f'PRINT "{D}"'] + _encode_cogo_lines(b) + ['FINISH']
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
    'cogo60012': ['COGO', 'Coordinate Geometry surveying language (MIT / IBM 1130) / QuickJS'],
}

wrap = {'cogo60012': emit}

bad = [
    b'PRINT DISTANCE 1 TO 99\n',
    b'INTERSECT 5 1 2 1 2\n',
    b'UNKNOWN_VERB 1 2\n',
]

_TESTS = [
    (
        'JOB SURVEY1\n'
        'STORE POINT 1 0 0\n'
        'STORE POINT 2 3 4\n'
        'PRINT DISTANCE 1 TO 2\n'
        'FINISH\n',
        '5.00\n',
    ),
    (
        'STORE POINT 1 100 200\n'
        'LOCATE TRAVERSE 2 FROM 1 N 90-00-00 E 50\n'
        'PRINT COORDINATES 2\n'
        'FINISH\n',
        '2: 150.00 200.00\n',
    ),
    (
        'STORE 1 0 0\n'
        'STORE 2 10 0\n'
        'STORE 3 10 5\n'
        'STORE 4 0 5\n'
        'AREA 1 2 3 4\n'
        'INTERSECT 5 1 3 2 4\n'
        'PRINT COORDINATES 5\n'
        'FINISH\n',
        '50.00\n5: 5.00 2.50\n',
    ),
    (
        emit('PT\n__INSERT_TABLE__\nOK\n').replace(D, '123'),
        'PT\n123\nOK\n',
    ),
]


def register(reg):
    reg(
        'cogo60012',
        'qjs',
        ['--std', '--script', '/tools/exp60012e_cogo60012.js'],
        _TESTS,
        'pldb.io/concepts/cogo.html',
    )
