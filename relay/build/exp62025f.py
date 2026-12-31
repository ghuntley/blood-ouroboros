import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_pamela_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'write(chr({ord(part)}))')
        else:
            out.append(f'write("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    stmts = _encode_pamela_writes(a) + [f'write("{D}")'] + _encode_pamela_writes(b)
    t = Source(';\n'.join(stmts) + '\n')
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
    'pamela62025': ['PAMELA', 'PerformAnce ModEling LAnguage (van Gemund 1992) / Python'],
}

wrap = {'pamela62025': emit}

bad = [
    b'print(1 / 0)\n',
    b'print(undefined_proc)\n',
    b'write("unterminated)\n',
]

_TESTS = [
    (
        '% Parallel critical path with semaphore signal/wait synchronization\n'
        'process P1 = ( computation(10) ; signal(tok) ; computation(5) )\n'
        'process P2 = ( wait(tok) ; computation(12) )\n'
        'let system = ( P1 // P2 )\n'
        'print(system)\n',
        '22\n',
    ),
    (
        'process stage(n) = ( computation(n * 3) ; computation(4) )\n'
        'print(time(stage(2) // stage(5)))\n',
        '19\n',
    ),
    (
        'process W = ( computation(7) ; computation(8) )\n'
        'print(time(W ; W))\n',
        '30\n',
    ),
    (
        emit('PAMELA\n__INSERT_TABLE__\nTUD\n').replace(D, 'PAR'),
        'PAMELA\nPAR\nTUD\n',
    ),
]


def register(reg):
    reg(
        'pamela62025',
        'python',
        ['-B', '/tools/exp62025f.py', 'pamela62025'],
        _TESTS,
        'pldb.io/concepts/pamela.html',
    )
