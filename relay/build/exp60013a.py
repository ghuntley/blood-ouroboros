import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(ch)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D, 1)
    parts = []
    if left:
        parts.append(_qstr(left) + ' pr')
    parts.append('"' + D + '" pr')
    if right:
        parts.append(_qstr(right) + ' pr')
    res = Source('\n'.join(parts) + '\n')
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
    'cowsel60013': ['COWSEL', '1964 Popplestone RPN Lisp and CPL working-space language / C17 WASI'],
}

tests = [
    (
        'function member lambda x y comment Is x a member of list y;\n'
        'define y atom then *0 end\n'
        'y hd x equal then *1 end\n'
        'y tl -> y repeat up.\n'
        '*2 [*1 *2 *3] member pr\n'
        '*9 [*1 *2 *3] member pr',
        '10',
    ),
    (
        'function fact_loop lambda k acc comment Iterative factorial helper;\n'
        'define\n'
        '  k *1 lt then acc end\n'
        '  acc k times -> acc\n'
        '  k *1 minus -> k repeat up.\n'
        'function fact lambda n define\n'
        '  n *1 fact_loop.\n'
        '*5 fact pr nl',
        '120\n',
    ),
    (
        '[*1 *2] *3 cons hd pr spc [*1 *2] *3 cons tl hd pr',
        '3 1',
    ),
    (
        '"COW" pr "SEL" pr nl *6 *7 times pr',
        'COWSEL\n42',
    ),
]

bad = {
    'cowsel60013': [
        '"unterminated',
        'pr',
        'unknown_symbol',
        '[1 2',
    ]
}

wrap = {'cowsel60013': emit}


def register(reg):
    reg('cowsel60013', 'exp60013a', [], tests, 'en.wikipedia.org/wiki/COWSEL')
