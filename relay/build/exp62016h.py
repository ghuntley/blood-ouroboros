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
        f'program Emitter;\n'
        f'begin\n'
        f'  write({_qstr(pre)}, "{D}", {_qstr(post)})\n'
        f'end\n'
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


wrap = {'lapse62016': emit}
labels = {
    'lapse62016': [
        'LAPSE',
        'Single-assignment applicative Pascal-like language with forall reductions / Python WASM',
    ]
}
tests = [
    (
        'program SumSquares;\n'
        'begin\n'
        '  s := forall i in 1..4 do i * i sum;\n'
        '  write(s)\n'
        'end\n',
        '30',
    ),
    (
        'function fact(n)\n'
        'begin\n'
        '  res := if n <= 1 then 1 else n * fact(n - 1);\n'
        '  return res;\n'
        'end;\n'
        'program Main;\n'
        'begin\n'
        '  f := fact(5);\n'
        '  write("5!=", f)\n'
        'end\n',
        '5!=120',
    ),
    (
        'program Lists;\n'
        'begin\n'
        '  xs := forall i in 1..3 do i * 10;\n'
        '  write(xs[2] + xs[3])\n'
        'end\n',
        '50',
    ),
    (emit('lapse:' + D).replace(D, 'ok'), 'lapse:ok'),
]
bad = {
    'lapse62016': [
        'program SA; begin x := 1; x := 2; write(x) end\n',
        'program DivZ; begin x := 1 / 0; write(x) end\n',
        'begin write(1) end\n',
    ]
}


def register(reg):
    reg(
        'lapse62016',
        'python',
        ['-B', '/tools/exp62016h.py', 'lapse62016'],
        tests,
        'foldoc.org/LAPSE',
    )
