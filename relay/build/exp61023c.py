import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_flub_lines(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  OUTCH {ord(part)}')
        else:
            out.append(f'  OUTSTR "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    lines = _encode_flub_lines(a) + [f'  OUTSTR "{D}"'] + _encode_flub_lines(b) + ['  STOP']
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
    'flub61023': ['FLUB', 'First Language Under Bootstrap (W. M. Waite / STAGE2 VM) / QuickJS'],
}

wrap = {'flub61023': emit}

bad = [
    b'  DIV A, 0\n  STOP\n',
    b'  JUMP NOWHERE\n',
    b'  RETURN\n',
]

_TESTS = [
    (
        '* Factorial via CALL/RETURN in FLUB\n'
        '  LOC N, ACC\n'
        '  VAL N = 6\n'
        '  VAL ACC = 1\n'
        '  CALL FACT\n'
        '  OUTVAL ACC\n'
        '  STOP\n'
        'FACT: COMPARE N, 1\n'
        '  IF LE DONE\n'
        '  MPY ACC, N\n'
        '  SUB N, 1\n'
        '  CALL FACT\n'
        'DONE: RETURN\n',
        '720\n',
    ),
    (
        '* Indirect memory GET/PUT via PTR field\n'
        '  LOC P, X, Y\n'
        '  MEMALLOC P, 4\n'
        '  VAL X = 42\n'
        '  FLG X = 7\n'
        '  PUT P, X\n'
        '  GET Y, P\n'
        '  OUTVAL VAL(Y)\n'
        '  OUTVAL FLG(Y)\n'
        '  STOP\n',
        '42\n7\n',
    ),
    (
        '  LOC C\n'
        '  VAL C = 65\n'
        'LOOP: OUTCH C\n'
        '  ADD C, 1\n'
        '  COMPARE C, 68\n'
        '  IF LT LOOP\n'
        '  OUTCH 10\n'
        '  STOP\n',
        'ABC\n',
    ),
    (
        emit('FLUB\n__INSERT_TABLE__\nSTAGE2\n').replace(D, 'VM'),
        'FLUB\nVM\nSTAGE2\n',
    ),
]


def register(reg):
    reg(
        'flub61023',
        'qjs',
        ['--std', '--script', '/tools/exp61023c_flub61023.js'],
        _TESTS,
        'foldoc.org/FLUB',
    )
