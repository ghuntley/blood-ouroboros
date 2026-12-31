import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _qstr(s):
    out = ['"']
    for c in s:
        if c == '"': out.append('\\"')
        elif c == '\\': out.append('\\\\')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif ord(c) < 32 or ord(c) >= 127: out.append('\\x%02x' % ord(c))
        else: out.append(c)
    out.append('"')
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D, 1)
    t = Source(
        f'payload ready.\n'
        f'query payload [S] -> write({_qstr(pre)}, "{D}", {_qstr(post)}).\n'
    )
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"const d='{D}';\nstd.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return f"d='{D}'\nprint({repr(s)}.replace({repr(mark)},d),end='')\n"


wrap = {'sampletalk62016': emit}
labels = {
    'sampletalk62016': [
        'Sampletalk',
        'Sampletalk pattern-matching logic language with Horn rules and negation / Python WASM',
    ]
}
tests = [
    (
        'box is open.\n'
        'book is a box.\n'
        '[X] is accessible :- [X] is a [Y], [Y] is open.\n'
        'query book is accessible -> write("ACCESSIBLE").\n',
        'ACCESSIBLE',
    ),
    (
        'crate is closed.\n'
        'apple is in crate.\n'
        'pear is in basket.\n'
        'query [Item] is in basket -> write("FOUND:", [Item]).\n',
        'FOUND:pear',
    ),
    (
        'door is unlocked.\n'
        'key is valid :- door is unlocked, ~~ door is broken.\n'
        'query key is valid -> write("OPEN").\n',
        'OPEN',
    ),
    (emit('st:' + D).replace(D, 'ok'), 'st:ok'),
]
bad = {
    'sampletalk62016': [
        'a is b.\nquery c is d -> write("NO").\n',
        'a is b.\nquery a is [X] -> write([Missing]).\n',
        'unclosed [var.\n',
    ]
}


def register(reg):
    reg(
        'sampletalk62016',
        'python',
        ['-B', '/tools/exp62016e.py', 'sampletalk62016'],
        tests,
        'sampletalk.github.io',
    )
