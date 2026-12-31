import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_balm_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'PRINTS(CHAR({ord(part)}))')
        else:
            out.append(f'PRINTS("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    stmts = _encode_balm_writes(a) + [f'PRINTS("{D}")'] + _encode_balm_writes(b)
    t = Source(';'.join(stmts) + ';\n')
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
    'balm60012': ['BALM', 'Block And List Manipulation (Harrison 1969) / QuickJS'],
}

wrap = {'balm60012': emit}

bad = [
    b'PRINT(1/0);',
    b'IF 1 THEN PRINT(2',
    b'PRINT(HD(NIL));',
]

_TESTS = [
    ('-FACT = PROC(N), IF N LT 2 THEN 1 ELSE N * FACT(N - 1) END; PRINT(FACT(6));', '720\n'),
    ('-LL = 10 : 20 : 30 : NIL; PRINT(HD(TL(LL))); PRINT(LENGTH(LL));', '20\n3\n'),
    ('PROG(I, S), I = 1; S = ""; WHILE I LE 4 DO S = CONCAT(S, "A"); I = I + 1 END; PRINTS(S) END;', 'AAAA'),
    (emit('A\n__INSERT_TABLE__\nB\n').replace(D, 'Hi!'), 'A\nHi!\nB\n'),
]


def register(reg):
    reg(
        'balm60012',
        'qjs',
        ['--std', '--script', '/tools/exp60012a_balm60012.js'],
        _TESTS,
        'pldb.io/concepts/balm.html',
    )
