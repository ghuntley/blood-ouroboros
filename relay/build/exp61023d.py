import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_edl_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'        WRCH {ord(part)}')
        else:
            out.append(f'        WRC "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = (
        ['PROG    START']
        + _encode_edl_lines(a)
        + [f'        WRC "{D}"']
        + _encode_edl_lines(b)
        + ['        EXIT', '        END PROG']
    )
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
    'edl61023': ['EDL', 'IBM Series/1 Event Driven Language (EDX) / Python'],
}

wrap = {'edl61023': emit}

bad = [
    b'PROG    START\n        DIV X,0\n        END\n',
    b'PROG    START\n        B MISSING\n        END\n',
    b'PROG    START\n        BADOP 1\n        END\n',
]

_TESTS = [
    (
        '* Sum 1..10 in EDL\n'
        'PROG    START\n'
        '        MOVE SUM,0\n'
        '        MOVE I,1\n'
        'LOOP    COMPARE I,10\n'
        '        BH DONE\n'
        '        ADD SUM,I\n'
        '        ADD I,1\n'
        '        B LOOP\n'
        'DONE    WRC SUM\n'
        '        WRCH 10\n'
        '        EXIT\n'
        'SUM     DS 1\n'
        'I       DS 1\n'
        '        END PROG\n',
        '55\n',
    ),
    (
        'PROG    START\n'
        '        MPY A,B\n'
        '        ADD A,2\n'
        '        WRC MSG\n'
        '        WRC A\n'
        '        WRCH 10\n'
        '        EXIT\n'
        'A       DC 6\n'
        'B       DC 7\n'
        "MSG     DC 'RES='\n"
        '        END PROG\n',
        'RES=44\n',
    ),
    (
        'PROG    START\n'
        '        SUB N,5\n'
        '        BZ ZERO\n'
        '        WRC "NO"\n'
        '        EXIT\n'
        'ZERO    WRC "YES"\n'
        '        EXIT\n'
        'N       DC 5\n'
        '        END PROG\n',
        'YES',
    ),
    (
        emit('EDX\n__INSERT_TABLE__\nEND\n').replace(D, 'S1'),
        'EDX\nS1\nEND\n',
    ),
]


def register(reg):
    reg(
        'edl61023',
        'python',
        ['-B', '/tools/exp61023d.py', 'edl61023'],
        _TESTS,
        'en.wikipedia.org/wiki/IBM_Series/1',
    )
