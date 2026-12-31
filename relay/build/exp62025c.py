import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_opal_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  WRITE(CHR({ord(part)}))')
        else:
            out.append(f'  WRITE("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    args = _encode_opal_writes(a) + [f'  WRITE("{D}")'] + _encode_opal_writes(b)
    t = Source('IMPLEMENTATION Main\nDEF main == SEQ(\n' + ',\n'.join(args) + '\n)\n')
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
    'opal062025': ['OPAL-0', 'Optimized Applicative Language (TU Berlin SIGNATURE/IMPLEMENTATION/FUN/DEF) / QuickJS'],
}

wrap = {'opal062025': emit}

bad = [
    b'IMPLEMENTATION M\nDEF main == 1 / 0\n',
    b'IMPLEMENTATION M\nDEF f(0) == 1\nDEF main == WRITELN(f(9))\n',
    b'IMPLEMENTATION M\nDEF main == IF 1 THEN 2 FI\n',
]

_TESTS = [
    (
        'SIGNATURE Math\n'
        'FUN gcd : nat ** nat -> nat\n'
        'IMPLEMENTATION Math\n'
        'DEF gcd(a, 0) == a\n'
        'DEF gcd(a, b) == gcd(b, a % b)\n'
        'DEF main == WRITELN(gcd(48, 18))\n',
        '6\n',
    ),
    (
        'IMPLEMENTATION Fib\n'
        'DEF fib(0) == 0\n'
        'DEF fib(1) == 1\n'
        'DEF fib(n) == fib(n - 1) + fib(n - 2)\n'
        'DEF main == WRITELN(fib(8))\n',
        '21\n',
    ),
    (
        'IMPLEMENTATION LetTest\n'
        'DEF main == LET x == 6, y == x + 1 IN WRITELN(x * y)\n',
        '42\n',
    ),
    (
        emit('OPAL\n__INSERT_TABLE__\nTUB\n').replace(D, '0'),
        'OPAL\n0\nTUB\n',
    ),
]


def register(reg):
    reg(
        'opal062025',
        'qjs',
        ['--std', '--script', '/tools/exp62025c_opal062025.js'],
        _TESTS,
        'en.wikipedia.org/wiki/OPAL_(programming_language)',
    )
