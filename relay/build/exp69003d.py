import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_myrddin_puts(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'    std.putbyte({ord(part)})')
        else:
            out.append(f'    std.put("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_myrddin_puts(a) + [f'    std.put("{D}")'] + _encode_myrddin_puts(b)
    t = Source('use std\nconst main = { -> void\n' + '\n'.join(body) + '\n;;}\n')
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
    'myrddin69003': ['Myrddin', 'Ori Bernstein statically-typed systems language with ;; blocks, closures and std.put / Python'],
}

wrap = {'myrddin69003': emit}

bad = [
    'use std\nconst not_main = { -> void std.put("x") ;;}\n',
    'use std\nconst main = { -> void std.put("{}", missing_myr_var) ;;}\n',
    'use std\nconst main = { -> void std.put("unclosed ;;}\n',
]

_TESTS = [
    (
        'use std\n'
        'const main = { args : byte[:][:] -> void\n'
        '    std.put("Hello, Myrddin!\\n")\n'
        ';;}\n',
        'Hello, Myrddin!\n',
    ),
    (
        'use std\n'
        'const fact = { n : int -> int\n'
        '    if n <= 1\n'
        '        -> 1\n'
        '    else\n'
        '        -> n * fact(n - 1)\n'
        '    ;;\n'
        ';;}\n'
        'const main = { -> void\n'
        '    std.put("6!={}\\n", fact(6))\n'
        ';;}\n',
        '6!=720\n',
    ),
    (
        'use std\n'
        'const main = { -> void\n'
        '    var xs = [2, 4, 6, 8]\n'
        '    var acc = 0\n'
        '    for x : xs\n'
        '        acc += x\n'
        '    ;;\n'
        '    std.put("len={} sum={}\\n", xs.len, acc)\n'
        ';;}\n',
        'len=4 sum=20\n',
    ),
]


def register(reg):
    reg(
        'myrddin69003',
        'python',
        ['-B', '/tools/exp69003d.py', 'myrddin69003'],
        _TESTS,
        'https://rosettacode.org/wiki/Category:Myrddin',
    )
