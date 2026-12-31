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
        f'class emitter [\n'
        f'  attributes:\n'
        f'    tag => string\n'
        f']\n'
        f'emitter e1 [ tag -> "table" ].\n'
        f'?- emitter E [ tag -> "table" ], write({_qstr(pre)}, "{D}", {_qstr(post)}).\n'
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


wrap = {'rol262016': emit}
labels = {
    'rol262016': [
        'ROL2',
        'Rule-based Object Language 2 (class inheritance, object frames, deductive method rules) / Python WASM',
    ]
}
tests = [
    (
        'class person [\n'
        '  attributes:\n'
        '    name => string,\n'
        '    birthyear => integer\n'
        '  methods:\n'
        '    age(CY) :- self[birthyear => BY], CY >= BY, A is CY - BY.\n'
        ']\n'
        'person p1 [ name -> "Ada", birthyear -> 1815 ].\n'
        '?- person P [ name -> "Ada", age(1852) + Age ], write("Ada:", Age).\n',
        'Ada:37',
    ),
    (
        'class animal [\n'
        '  attributes:\n'
        '    kind => string\n'
        ']\n'
        'class dog isa animal [\n'
        '  attributes:\n'
        '    sound => string\n'
        ']\n'
        'dog d1 [ kind -> "canine", sound -> "woof" ].\n'
        '?- animal A [ kind -> K, sound -> S ], write(K, "=", S).\n',
        'canine=woof',
    ),
    (
        'class box [\n'
        '  attributes:\n'
        '    w => integer,\n'
        '    h => integer\n'
        '  methods:\n'
        '    area :- self[w => W], self[h => H], R is W * H.\n'
        ']\n'
        'box b1 [ w -> 6, h -> 7 ].\n'
        '?- box B [ area + Area ], write(Area).\n',
        '42',
    ),
    (emit('rol2:' + D).replace(D, 'ok'), 'rol2:ok'),
]
bad = {
    'rol262016': [
        'class p [ attributes: x => int ]\nunknown u1 [ x -> 1 ].\n',
        'class p [ attributes: x => int ]\np p1 [ x -> 1 ].\n?- p P [ x -> 999 ], write("no").\n',
        'class p [ attributes: x => int ]\np p1 [ x -> 1 ].\n?- p P [ x -> V ], Z is V / 0.\n',
    ]
}


def register(reg):
    reg(
        'rol262016',
        'python',
        ['-B', '/tools/exp62016d.py', 'rol262016'],
        tests,
        'pldb.io/concepts/rol2.html',
    )
