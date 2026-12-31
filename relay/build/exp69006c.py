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
        f'val _ = print {_qstr(pre)}\n'
        f'val _ = print "{D}"\n'
        f'val _ = print {_qstr(post)}\n'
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


wrap = {'mlite69006': emit}
labels = {
    'mlite69006': [
        'MLite',
        'Nils M Holm lightweight ML language (fun..where guards, :: pattern matching, local..in..end) / Python WASM',
    ]
}
tests = [
    (
        ';; iota with where guard from mLite spec\n'
        'fun iota (a, b) where (a = b) = [a]\n'
        '       | (a, b)               = a :: iota (a + 1, b)\n'
        'fun sum []        = 0\n'
        '      | (x :: xs) = x + sum xs\n'
        'val _ = print ("SUM=" ^ str (sum (iota (1, 5))))\n',
        'SUM=15',
    ),
    (
        'local\n'
        '  fun fact 0 = 1\n'
        '         | n = n * fact (n - 1)\n'
        'in\n'
        '  val f5 = fact 5\n'
        'end\n'
        'val _ = print ("5!=" ^ str f5)\n',
        '5!=120',
    ),
    (
        'val res = let\n'
        '  val xs = map (fn x => x * x) [1, 2, 3, 4]\n'
        'in\n'
        '  foldl (fn (a, b) => a + b) 0 xs\n'
        'end\n'
        'val _ = print res\n',
        '30',
    ),
    (emit('mlite:' + D).replace(D, 'ok'), 'mlite:ok'),
]
bad = {
    'mlite69006': [
        'fun only_zero 0 = 1\nval _ = print (only_zero 2)\n',
        'val _ = print (1 / 0)\n',
        'val _ = print undefined_ident\n',
    ]
}


def register(reg):
    reg(
        'mlite69006',
        'python',
        ['-B', '/tools/exp69006c.py', 'mlite69006'],
        tests,
        't3x.org/mlite/index.html',
    )
