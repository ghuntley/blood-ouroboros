import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_mupad_writes(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'io::putchar({ord(part)});')
        else:
            out.append(f'io::write("{part}");')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_mupad_writes(a) + [f'io::write("{D}");'] + _encode_mupad_writes(b)
    t = Source('\n'.join(body) + '\n')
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
    'mupad69003': ['MuPAD', 'Computer algebra system language with proc/begin/end_proc, symbolic diff/subs and loops / QuickJS'],
}

wrap = {'mupad69003': emit}

bad = [
    'print(Unquoted, "unclosed);\n',
    'print(undeclared_mupad_sym);\n',
    'f := proc(x) begin return(1/0); end_proc; f(1);\n',
]

_TESTS = [
    (
        'fact := proc(n)\n'
        'begin\n'
        '  if n <= 1 then return(1); else return(n * fact(n - 1)); end_if;\n'
        'end_proc;\n'
        'print(Unquoted, fact(6));\n',
        '720\n',
    ),
    (
        'p := x^3 + 2 * x;\n'
        'dp := diff(p, x);\n'
        'print(Unquoted, subs(dp, x = 4));\n',
        '50\n',
    ),
    (
        'xs := [1, 2, 3, 4];\n'
        'sq := map(xs, proc(k) begin return(k * k); end_proc);\n'
        's := 0;\n'
        'for i from 1 to nops(sq) do\n'
        '  s := s + sq[i];\n'
        'end_for;\n'
        'print(Unquoted, "sum=", s);\n',
        'sum=, 30\n',
    ),
]


def register(reg):
    reg(
        'mupad69003',
        'qjs',
        ['--std', '--script', '/tools/exp69003a_mupad69003.js'],
        _TESTS,
        'https://en.wikipedia.org/wiki/MuPAD',
    )
