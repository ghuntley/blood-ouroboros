import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_claire_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  putchar({ord(part)})')
        else:
            out.append(f'  princ("{part}")')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_claire_prints(a) + [f'  princ("{D}")'] + _encode_claire_prints(b)
    t = Source('(\n' + ',\n'.join(body) + '\n)\n')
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
    'claire69003': ['CLAIRE', 'Yves Caseau high-level functional, object-oriented and set-based language / Python'],
}

wrap = {'claire69003': emit}

bad = [
    'princ("unclosed)\n',
    'princ(undeclared_claire_id)\n',
    '[broken(x) : integer -> 1 / 0]\nbroken(1)\n',
]

_TESTS = [
    (
        '[fib(n:integer) : integer -> (if (n < 2) 1 else fib(n - 1) + fib(n - 2))]\n'
        'printf("fib(6)=~S\\n", fib(6))\n',
        'fib(6)=13\n',
    ),
    (
        'Point <: object(x:integer = 0, y:integer = 0)\n'
        'let p := Point(x = 3, y = 4) in printf("~S,~S\\n", p.x, p.y)\n',
        '3,4\n',
    ),
    (
        '(acc := 0,\n'
        ' for k in (1 .. 5) acc := acc + k,\n'
        ' printf("~S:~S\\n", acc, size(union({1, 2}, {2, 3, 4}))))\n',
        '15:4\n',
    ),
]


def register(reg):
    reg(
        'claire69003',
        'python',
        ['-B', '/tools/exp69003b.py', 'claire69003'],
        _TESTS,
        'https://en.wikipedia.org/wiki/Claire_(programming_language)',
    )
