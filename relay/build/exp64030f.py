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
        f'begin\n'
        f'  write({_qstr(pre)}, "{D}", {_qstr(post)});\n'
        f'end.\n'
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


wrap = {'leda64030': emit}
labels = {
    'leda64030': [
        'Leda',
        'Timothy Budd multiparadigm Leda (Pascal functions, OOP classes, backtracking relations) / Python WASM',
    ]
}
tests = [
    (
        'function square(x: integer): integer;\n'
        'begin\n'
        '  return x * x;\n'
        'end;\n'
        'begin\n'
        '  write("SQ=", square(6));\n'
        'end.\n',
        'SQ=36',
    ),
    (
        'class Point;\n'
        '  var x, y: integer;\n'
        '  method move(dx, dy: integer);\n'
        '  begin\n'
        '    x <- x + dx;\n'
        '    y <- y + dy;\n'
        '  end;\n'
        'end;\n'
        'var p: Point;\n'
        'begin\n'
        '  p <- new Point(10, 20);\n'
        '  p.move(3, 5);\n'
        '  write(p.x, ",", p.y);\n'
        'end.\n',
        '13,25',
    ),
    (
        'relation parent(X, Y);\n'
        'begin\n'
        '  X <- "Alice"; Y <- "Bob"\n'
        '  []\n'
        '  X <- "Bob"; Y <- "Carol"\n'
        'end;\n'
        'relation grandparent(X, Z);\n'
        'begin\n'
        '  parent(X, Y);\n'
        '  parent(Y, Z);\n'
        'end;\n'
        'begin\n'
        '  for grandparent("Alice", G) do\n'
        '    write("GP=", G);\n'
        'end.\n',
        'GP=Carol',
    ),
    (emit('leda:' + D).replace(D, 'ok'), 'leda:ok'),
]
bad = {
    'leda64030': [
        'begin write(undef); end.\n',
        'begin write(1 / 0); end.\n',
        'function f(x: integer): integer; begin return x; end;\n',
    ]
}


def register(reg):
    reg(
        'leda64030',
        'python',
        ['-B', '/tools/exp64030f.py', 'leda64030'],
        tests,
        'pldb.io/concepts/leda.html',
    )
