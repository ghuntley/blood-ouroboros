import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_gpss_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\;])', s):
        if not part:
            continue
        if part == '\n':
            out.append('  NL')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\;'):
            out.append(f'  PUTCHAR {ord(part)}')
        else:
            out.append(f'  WRITE "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _encode_gpss_lines(a) + [f'  WRITE "{D}"'] + _encode_gpss_lines(b) + ['  START 0', '  END']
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
    'gpss8561023': ['GPSS/85', 'General Purpose Simulation System discrete-event simulator / Python'],
}

wrap = {'gpss8561023': emit}

bad = [
    b'  GENERATE 0,,0,1\n  TRANSFER ,MISSING\n  START 1\n',
    b'  UNKNOWN_BLOCK 10\n',
    b'  GENERATE 0,,0,1\n  PRINT BADOP\n  TERMINATE 1\n  START 1\n',
]

_TESTS = [
    (
        '* Single-server queue simulation\n'
        '  INITIAL X$DONE,0\n'
        '  GENERATE 10,,0,3\n'
        '  QUEUE LINE\n'
        '  SEIZE SVR\n'
        '  DEPART LINE\n'
        '  ADVANCE 5\n'
        '  RELEASE SVR\n'
        '  SAVEVALUE DONE+,1\n'
        '  TEST E X$DONE,3,SKIP\n'
        '  PRINT C1,QC$LINE,X$DONE\n'
        'SKIP TERMINATE 1\n'
        '  START 3\n'
        '  END\n',
        '25\n3\n3\n',
    ),
    (
        '  INITIAL X$SUM,0\n'
        '  INITIAL X$N,4\n'
        '  GENERATE 0,,0,1\n'
        'LOOP SAVEVALUE SUM+,X$N\n'
        '  SAVEVALUE N-,1\n'
        '  TEST E X$N,0,LOOP\n'
        '  PRINT X$SUM\n'
        '  TERMINATE 1\n'
        '  START 1\n'
        '  END\n',
        '10\n',
    ),
    (
        '  GENERATE 5,,0,2\n'
        '  SAVEVALUE TICKS+,C1\n'
        '  TEST E X$TICKS,5,SKIP\n'
        '  PRINT X$TICKS\n'
        'SKIP TERMINATE 1\n'
        '  START 2\n'
        '  END\n',
        '5\n',
    ),
    (
        emit('GPSS\n__INSERT_TABLE__\nEND\n').replace(D, '85'),
        'GPSS\n85\nEND\n',
    ),
]


def register(reg):
    reg(
        'gpss8561023',
        'python',
        ['-B', '/tools/exp61023b.py', 'gpss8561023'],
        _TESTS,
        'pldb.io/concepts/gpss-85.html',
    )
