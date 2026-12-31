import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_lolli_goals(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('nl')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'put_char({ord(part)})')
        else:
            out.append(f'write_sans "{part}"')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    goals = _encode_lolli_goals(a) + [f'write_sans "{D}"'] + _encode_lolli_goals(b)
    t = Source('?- ' + ', '.join(goals) + '.\n')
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
    'lolli60012': ['Lolli', 'Intuitionistic linear logic programming (Hodas & Miller) / Python'],
}

wrap = {'lolli60012': emit}

bad = [
    b'?- a -o true.',
    b'?- (a -o (a & true)).',
    b'?- write_sans "unterminated.',
]

_TESTS = [
    (
        'MODULE linear.\n'
        'toggle :- on -o ((on, write_sans "ON", nl) & (on, write_sans "OK", nl)).\n'
        '?- toggle.\n',
        'ON\nOK\n',
    ),
    (
        'fact(0, 1).\n'
        'fact(N, F) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
        '?- fact(5, F), write F, nl.\n',
        '120\n',
    ),
    (
        'swap(A, B) :- (tok(A), tok(B)) -o (tok(B), tok(A), write_sans B, write_sans A).\n'
        '?- swap(x, y).\n',
        'yx',
    ),
    (
        emit('L\n__INSERT_TABLE__\nR\n').replace(D, 'OK'),
        'L\nOK\nR\n',
    ),
]


def register(reg):
    reg(
        'lolli60012',
        'python',
        ['-B', '/tools/exp60012b.py', 'lolli60012'],
        _TESTS,
        'rosettacode.org/wiki/Category:Lolli',
    )
