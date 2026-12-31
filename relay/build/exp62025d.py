import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_protos_goals(s):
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
    goals = _encode_protos_goals(a) + [f'write_sans "{D}"'] + _encode_protos_goals(b)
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
    'protosl62025': ['PROTOS-L', 'IBM Germany order-sorted logic programming language / Python'],
}

wrap = {'protosl62025': emit}

bad = [
    b'sort bird.\nsubsort sparrow < bird.\nconst fido : dog.\nflies(X:bird).\n?- flies(fido).\n',
    b'?- X is 1 // 0.\n',
    b'?- write_sans "unterminated.\n',
]

_TESTS = [
    (
        'sort vehicle, car, bike.\n'
        'subsort car < vehicle.\n'
        'subsort bike < vehicle.\n'
        'const sedan : car.\n'
        'const bmx : bike.\n'
        'has_four_wheels(X:car) :- write_sans X, nl.\n'
        '?- has_four_wheels(bmx) ; has_four_wheels(sedan).\n',
        'sedan\n',
    ),
    (
        'fact(0, 1).\n'
        'fact(N:int, F:int) :- N > 0, N1 is N - 1, fact(N1, F1), F is N * F1.\n'
        '?- fact(5, F), write F, nl.\n',
        '120\n',
    ),
    (
        'sort animal, mammal, reptile.\n'
        'subsort mammal < animal.\n'
        'subsort reptile < animal.\n'
        'const dog : mammal.\n'
        'const snake : reptile.\n'
        'kind(X:animal, ok).\n'
        '?- kind(dog, ok), kind(snake, ok), write_sans "BOTH", nl.\n',
        'BOTH\n',
    ),
    (
        emit('PROTOS\n__INSERT_TABLE__\nL\n').replace(D, 'SORT'),
        'PROTOS\nSORT\nL\n',
    ),
]


def register(reg):
    reg(
        'protosl62025',
        'python',
        ['-B', '/tools/exp62025d.py', 'protosl62025'],
        _TESTS,
        'pldb.io/concepts/protos-l.html',
    )
