import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_sbone_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if part == '\n':
            out.append('(nl)')
        elif len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'(write-char {ord(part)})')
        else:
            out.append(f'(write "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    forms = _encode_sbone_writes(a) + [f'(write "{D}")'] + _encode_sbone_writes(b)
    t = Source('(progn\n' + '\n'.join(forms) + ')\n')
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
    'sbone62025': ['SB-ONE', 'Kobsa KL-ONE terminological knowledge representation language / QuickJS'],
}

wrap = {'sbone62025': emit}

bad = [
    b'(defconcept person (role age (nr 1 1)))\n(defindividual bob person)\n',
    b'(defconcept engine)\n(defconcept a (role r (vr engine)))\n(defindividual x a (filler r "bad"))\n',
    b'(defconcept unclosed\n',
]

_TESTS = [
    (
        '(defconcept engine)\n'
        '(defconcept v8 (isa engine))\n'
        '(defconcept vehicle (role has-engine (vr engine) (nr 1 2)))\n'
        '(defconcept sports-car (role has-engine (vr v8) (nr 1 1)))\n'
        '(write (subsumes? vehicle sports-car)) (nl)\n'
        '(write (subsumes? sports-car vehicle)) (nl)\n',
        'T\nNIL\n',
    ),
    (
        '(defconcept vehicle)\n'
        '(defconcept car (isa vehicle) (role doors (nr 1 1)))\n'
        '(defindividual sedan car (filler doors 4))\n'
        '(write (instance-of? sedan vehicle)) (write "-") (write (get-role sedan doors)) (nl)\n',
        'T-4\n',
    ),
    (
        '(defconcept agent)\n'
        '(partition beliefs system-belief user-belief)\n'
        '(defconcept user (isa agent) (role id (nr 1 1)))\n'
        '(defindividual u1 user (filler id 7))\n'
        '(write (get-role u1 id)) (nl)\n',
        '7\n',
    ),
    (
        emit('SB1\n__INSERT_TABLE__\nKL\n').replace(D, 'ONE'),
        'SB1\nONE\nKL\n',
    ),
]


def register(reg):
    reg(
        'sbone62025',
        'qjs',
        ['--std', '--script', '/tools/exp62025g_sbone62025.js'],
        _TESTS,
        'pldb.io/concepts/sb-one.html',
    )
