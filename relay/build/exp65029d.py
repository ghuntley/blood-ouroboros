import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_fuzuli_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'(putchar {ord(part)})')
        else:
            out.append(f'(print "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_fuzuli_prints(a) + [f'(print "{D}")'] + _encode_fuzuli_prints(b)
    t = Source('(block\n  ' + '\n  '.join(body) + '\n)\n')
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
    'fuzuli65029': ['Fuzuli', 'Lisp-style S-expression scripting language with ALGOL-inspired control blocks / Python'],
}

wrap = {'fuzuli65029': emit}

bad = [
    b'(print "unclosed)\n',
    b'(unknown_fuzuli_op 1 2)\n',
    b'bare_atom_not_sexpr\n',
]

_TESTS = [
    (
        '(println "Hello, Fuzuli!")\n',
        'Hello, Fuzuli!\n',
    ),
    (
        '(def fact (n)\n'
        '  (if (<= n 1)\n'
        '    (return 1)\n'
        '    (return (* n (fact (- n 1))))\n'
        '  )\n'
        ')\n'
        '(println (fact 6))\n',
        '720\n',
    ),
    (
        '(let acc 0)\n'
        '(for i 1 5\n'
        '  (let acc (+ acc (* i i)))\n'
        ')\n'
        '(def xs (list 2 4 6))\n'
        '(def doubled (map (function (x) (* x 3)) xs))\n'
        '(println (+ acc ":" (nth doubled 1)))\n',
        '55:12\n',
    ),
]


def register(reg):
    reg(
        'fuzuli65029',
        'python',
        ['-B', '/tools/exp65029d.py', 'fuzuli65029'],
        _TESTS,
        'https://github.com/jbytecode/fuzuli',
    )
