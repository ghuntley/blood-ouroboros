import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_nu_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  (putchar {ord(part)})')
        else:
            out.append(f'  (write "{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_nu_writes(a) + [f'  (write "{D}")'] + _encode_nu_writes(b)
    t = Source('(progn\n' + '\n'.join(body) + '\n)\n')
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
    'nu65029': ['Nu', 'Tim Burks interpreted object-oriented Lisp language with Objective-C-style message syntax / Python'],
}

wrap = {'nu65029': emit}

bad = [
    b'(puts "unclosed)\n',
    b'(unknown_nu_word 1 2)\n',
    b'bare_nu_atom\n',
]

_TESTS = [
    (
        '(puts "Hello, Nu!")\n',
        'Hello, Nu!\n',
    ),
    (
        '(function fact (n)\n'
        '  (if (<= n 1)\n'
        '    (then 1)\n'
        '    (else (* n (fact (- n 1))))\n'
        '  )\n'
        ')\n'
        '(puts (fact 6))\n',
        '720\n',
    ),
    (
        '(class Counter is NSObject\n'
        '  (ivar total)\n'
        '  (- (id) add: (int) n is\n'
        '    (set total (+ total n))\n'
        '  )\n'
        '  (- (int) value is total)\n'
        ')\n'
        '(set c ((Counter alloc) init))\n'
        '(for (set i 1) (<= i 4) (set i (+ i 1))\n'
        '  (c add: (* i i))\n'
        ')\n'
        '(puts (c value))\n',
        '30\n',
    ),
]


def register(reg):
    reg(
        'nu65029',
        'python',
        ['-B', '/tools/exp65029h.py', 'nu65029'],
        _TESTS,
        'https://en.wikipedia.org/wiki/Nu_(programming_language)',
    )
