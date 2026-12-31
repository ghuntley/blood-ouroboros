import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_comtran_displays(s, seq_start=2):
    if not s:
        return [], seq_start
    out = []
    seq = seq_start
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append(f'{seq:05d} DISPLAY NEWLINE.')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'{seq:05d} DISPLAY CHAR({ord(part)}).')
        else:
            out.append(f'{seq:05d} DISPLAY "{part}".')
        seq += 1
    return out, seq


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    left, seq = _encode_comtran_displays(a, 2)
    mid = [f'{seq:05d} DISPLAY "{D}".']
    right, seq = _encode_comtran_displays(b, seq + 1)
    lines = ['01001 *PROCEDURE'] + left + mid + right + [f'{seq:05d} STOP.']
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
    'comtran60012': ['COMTRAN', 'IBM COMmercial TRANslator (Bob Bemer 1957) / Python'],
}

wrap = {'comtran60012': emit}

bad = [
    b'01001 *PROCEDURE\n01002 COMPUTE X = 1 / 0.\n',
    b'01001 *PROCEDURE\n01002 GO TO MISSING.\n',
    b'01001 *PROCEDURE\n01002 DISPLAY "UNTERMINATED\n',
]

_TESTS = [
    (
        '01001 *PROCEDURE\n'
        '01002 EMPLOYNO PICTURE 9999 VALUE 0.\n'
        '01003 BONDEDUCT PICTURE ZZZ9 VALUE 0.\n'
        '01004 CALL (42) EMPLOYNO.\n'
        '01005 COMPUTE BONDEDUCT = (EMPLOYNO * 3) + 7.\n'
        '01006 PRINT EMPLOYNO, "-", BONDEDUCT.\n'
        '01007 STOP.\n',
        '0042- 133\n',
    ),
    (
        '01001 *PROCEDURE\n'
        '01002 N PICTURE 99 VALUE 5.\n'
        '01003 ACC PICTURE 999 VALUE 1.\n'
        'LOOP.\n'
        '01004 IF N = 0 THEN GO TO DONE.\n'
        '01005 MULTIPLY ACC BY N GIVING ACC.\n'
        '01006 SUBTRACT 1 FROM N.\n'
        '01007 GO TO LOOP.\n'
        'DONE.\n'
        '01008 PRINT ACC.\n'
        '01009 STOP.\n',
        '120\n',
    ),
    (
        '01001 *PROCEDURE\n'
        '01002 A PICTURE 99 VALUE 10.\n'
        '01003 IF A GREATER THAN 5 THEN DISPLAY "HI" OTHERWISE DISPLAY "LO".\n'
        '01004 STOP.\n',
        'HI',
    ),
    (
        emit('C\n__INSERT_TABLE__\nZ\n').replace(D, 'IBM'),
        'C\nIBM\nZ\n',
    ),
]


def register(reg):
    reg(
        'comtran60012',
        'python',
        ['-B', '/tools/exp60012d.py', 'comtran60012'],
        _TESTS,
        'en.wikipedia.org/wiki/COMTRAN',
    )
