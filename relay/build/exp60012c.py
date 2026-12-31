import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_s3_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'WRITE(CHAR({ord(part)}))')
        else:
            out.append(f'WRITE("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    stmts = _encode_s3_writes(a) + [f'WRITE("{D}")'] + _encode_s3_writes(b)
    t = Source('BEGIN\n' + ';\n'.join(stmts) + '\nEND.\n')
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
    's360012': ['S3', 'ICL 2900 Series / VME systems language (ALGOL 68 derived) / QuickJS'],
}

wrap = {'s360012': emit}

bad = [
    b'BEGIN INT x := 1 / 0 END.',
    b'BEGIN IF 1 EQ 1 THEN PRINT(1) END.',
    b'BEGIN PRINT(UNDEF) END.',
]

_TESTS = [
    (
        '@ ICL S3 factorial and loop @\n'
        'PROC FACT = (INT N) INT: BEGIN\n'
        '  IF N LT 2 THEN 1 ELSE N * FACT(N - 1) FI\n'
        'END;\n'
        'PRINT(FACT(5));\n',
        '120\n',
    ),
    (
        'BEGIN\n'
        '  INT S := 0;\n'
        '  FOR I FROM 1 TO 5 DO\n'
        '    IF I MOD 2 EQ 1 THEN S := S + I FI\n'
        '  OD;\n'
        '  CASE S IN WRITE("A"), WRITE("B") OUT WRITE("S=", S) ESAC\n'
        'END.\n',
        'S=9',
    ),
    (
        'BEGIN\n'
        '  INT X := 10;\n'
        '  REF INT P := X;\n'
        '  P := P + 32;\n'
        '  PRINT(X)\n'
        'END.\n',
        '42\n',
    ),
    (
        emit('S3\n__INSERT_TABLE__\nEND\n').replace(D, 'VME'),
        'S3\nVME\nEND\n',
    ),
]


def register(reg):
    reg(
        's360012',
        'qjs',
        ['--std', '--script', '/tools/exp60012c_s360012.js'],
        _TESTS,
        'en.wikipedia.org/wiki/S3_(programming_language)',
    )
