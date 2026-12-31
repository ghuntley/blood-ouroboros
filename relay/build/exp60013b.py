import json
import re

D = '__INSERT_TABLE__'
_SPECIAL = {'Space', 'LineFeed', 'Tab', 'CarriageReturn'}


class Source(str):
    pass


def _emit_part(part, lines):
    for tok in re.findall(r'[ \n\t\r]|[^ \n\t\r]+', part):
        if tok == ' ':
            lines.append('Say Space - Alex.')
        elif tok == '\n':
            lines.append('Say LineFeed - Alex.')
        elif tok == '\t':
            lines.append('Say Tab - Alex.')
        elif tok == '\r':
            lines.append('Say CarriageReturn - Alex.')
        elif tok in _SPECIAL:
            lines.append(f'Say {tok[0]} - Alex.')
            lines.append(f'Say {tok[1:]} - Alex.')
        else:
            lines.append(f'Say {tok} - Alex.')


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    lines = []
    if left:
        _emit_part(left, lines)
    lines.append(f'Say {D} - Alex.')
    if right:
        _emit_part(right, lines)
    res = Source('\n'.join(lines) + '\n')
    res.raw = raw
    assert res.isascii() and res.count(D) == 1
    return res


def _slot(s):
    tok = '@TBL@'
    while tok in s:
        tok = '@' + tok + '@'
    return tok


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"const d = {json.dumps(D)};\nstd.out.puts({tpl}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    slot = _slot(s)
    tpl = json.dumps(s.replace(D, slot))
    return f"d = {json.dumps(D)}\nprint({tpl}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    'alex60013': ['Alex', 'Houkens line-suffixed (- Alex.) stack and register esolang / C17 WASI'],
}

tests = [
    (
        'Set A1 5 - Alex.\n'
        'Label A - Alex.\n'
        'Put A1 - Alex.\n'
        'Decrement A1 - Alex.\n'
        'Say LineFeed - Alex.\n'
        'IfNotZero A1 A - Alex.\n',
        '5\n4\n3\n2\n1\n',
    ),
    (
        'Say H - Alex.\n'
        'Say i - Alex.\n'
        'Say , - Alex.\n'
        'Say Space - Alex.\n'
        'Say Alex - Alex.\n'
        'Say ! - Alex.\n'
        'Say LineFeed - Alex.\n',
        'Hi, Alex!\n',
    ),
    (
        'Set A1 6 - Alex.\n'
        'Push A1 - Alex.\n'
        'Set A2 7 - Alex.\n'
        'Mul A2 A1 - Alex.\n'
        'Put A2 - Alex.\n'
        'Say Space - Alex.\n'
        'Pop A3 - Alex.\n'
        'IfEquals A3 A1 ok - Alex.\n'
        'Say NO - Alex.\n'
        'Label ok - Alex.\n'
        'Put A3 - Alex.\n',
        '42 6',
    ),
    (
        'Set N 5 - Alex.\n'
        'Set S 0 - Alex.\n'
        'Label L - Alex.\n'
        'Add S N - Alex.\n'
        'Decrement N - Alex.\n'
        'IfNotZero N L - Alex.\n'
        'Put S - Alex.\n',
        '15',
    ),
]

bad = {
    'alex60013': [
        'Say H\n',
        'Bogus x - Alex.\n',
        'Pop A1 - Alex.\n',
        'Goto missing - Alex.\n',
    ]
}

wrap = {'alex60013': emit}


def register(reg):
    reg('alex60013', 'exp60013b', [], tests, 'esolangs.org/wiki/Alex')
