import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'neliac60002': [
        'NELIAC',
        'NELIAC (1958) left-to-right -> assignment, FIXED/FLOAT modes, EXP shift and control flow / C17 WASI',
    ]
}

REF = 'en.wikipedia.org/wiki/NELIAC'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('NEWLINE;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('WRITE("' + s[i:j] + '");')
            i = j
        else:
            out.append('WRITEC(' + str(ord(c)) + ');')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['BEGIN']
    if left:
        parts.append(_encode_chunk(left))
    parts.append('WRITE("' + D + '");')
    if right:
        parts.append(_encode_chunk(right))
    parts.append('END.')
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'neliac60002': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    (
        'PROGRAM DEMO1;\n'
        'BEGIN\n'
        '  FIXED A, B, RES;\n'
        '  3 -> A; 4 -> B;\n'
        '  A * A + 2 EXP 3 - B -> RES;\n'
        '  WRITE(RES);\n'
        'END.',
        '13',
    ),
    (
        'BEGIN\n'
        '  COMMENT Loop and conditional branch;\n'
        '  FIXED I, SUM, A(5);\n'
        '  0 -> SUM;\n'
        '  FOR I = 1 STEP 1 UNTIL 5 DO\n'
        '  BEGIN\n'
        '    I * I -> A(I);\n'
        '    IF I = 3 THEN GO TO SKIP;\n'
        '    SUM + A(I) -> SUM;\n'
        '    SKIP: DUMMY;\n'
        '  END;\n'
        '  WRITE(SUM);\n'
        'END.',
        '46',
    ),
    (
        'BEGIN\n'
        '  FLOAT X, Y;\n'
        '  1.5 -> X; X * 4.0 + 0.5 -> Y;\n'
        '  WRITE(Y);\n'
        'END.',
        '6.5',
    ),
    (
        'BEGIN\n'
        '  FIXED N;\n'
        '  10 -> N;\n'
        '  IF N > 5, HIT;\n'
        '  WRITE("MISS"); STOP;\n'
        '  HIT: WRITE("HIT");\n'
        'END.',
        'HIT',
    ),
]

bad = {
    'neliac60002': [
        'BEGIN FIXED X; X := 5; END.',
        'BEGIN WRITE("unterminated); END.',
        'BEGIN GO TO NOWHERE; END.',
        'BEGIN FIXED X; 1 / 0 -> X; END.',
    ]
}


def register(reg):
    reg('neliac60002', 'exp60002b', [], TESTS, REF)
