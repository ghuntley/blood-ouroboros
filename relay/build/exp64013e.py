import json
import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _encode_kitten_prints(s):
    if not s:
        return []
    out = []
    for part in re.split(r'([\x00-\x1f"\\])', s):
        if not part:
            continue
        if len(part) == 1 and (ord(part) < 32 or part in '"\\'):
            out.append(f'  {ord(part)} char_out')
        else:
            out.append(f'  "{part}" print')
    return out


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _encode_kitten_prints(a) + [f'  "{D}" print'] + _encode_kitten_prints(b)
    t = Source('define main ( -> +IO):\n' + '\n'.join(body) + '\n;\nmain\n')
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
    'kitten64013': ['Kitten', 'Statically-typed concatenative stack language with quotations and effects / QuickJS'],
}

wrap = {'kitten64013': emit}

bad = [
    b'define broken (: "unclosed ;\n',
    b'10 unknown_kitten_word\n',
    b'-> orphan_binding;\n',
]

_TESTS = [
    (
        'define fact (Int -> Int):\n'
        '  -> n;\n'
        '  if (n 1 <=) { 1 } else { n (n 1 -) fact * }\n'
        ';\n'
        'define sum_sq ([Int] -> Int):\n'
        '  { dup * } map 0 { + } foldl\n'
        ';\n'
        '5 fact show say\n'
        '[1, 2, 3, 4] sum_sq show say\n',
        '120\n30\n',
    ),
    (
        '"Hello, " print "Kitten!" say\n'
        '10 3 + 2 * show say\n',
        'Hello, Kitten!\n26\n',
    ),
    (
        'define step (Int -> Int): -> x; x 2 * 1 + ;\n'
        'define main ( -> +IO):\n'
        '  [1, 2, 3] { step } map { show print "," print } each\n'
        '  newline\n'
        ';\n',
        '3,5,7,\n',
    ),
    (
        '3 4 { 2 * } dip + show say\n',
        '10\n',
    ),
]

def register(reg):
    reg(
        'kitten64013',
        'qjs',
        ['--std', '--script', '/tools/exp64013e_kitten64013.js'],
        _TESTS,
        'https://rosettacode.org/wiki/Category:Kitten',
    )
