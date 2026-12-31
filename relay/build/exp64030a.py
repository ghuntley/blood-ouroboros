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
        f'fun main\n'
        f'  print({_qstr(pre)}, "{D}", {_qstr(post)})\n'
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


wrap = {'battlestar64030': emit}
labels = {
    'battlestar64030': [
        'Battlestar',
        'Battlestar systems/assembly-style high-level language (fun/for/const/print) / QuickJS',
    ]
}
tests = [
    (
        'fun main\n'
        '  x = "hello"\n'
        '  x += " "\n'
        '  x += "world"\n'
        '  print(x)\n'
        'end\n',
        'hello world',
    ),
    (
        'fun add2(a, b)\n'
        '  return a + b\n'
        'end\n'
        'fun main\n'
        '  s = 0\n'
        '  for i from 1 to 5\n'
        '    s += add2(i, 1)\n'
        '  end\n'
        '  print("S=", s)\n'
        'end\n',
        'S=20',
    ),
    (
        'const K = 42\n'
        'fun main\n'
        '  if K > 40\n'
        '    print("OK:", K)\n'
        '  else\n'
        '    print("NO")\n'
        '  end\n'
        'end\n',
        'OK:42',
    ),
    (emit('bs:' + D).replace(D, 'ok'), 'bs:ok'),
]
bad = {
    'battlestar64030': [
        'const C = 1\nC = 2\n',
        'fun main\n  print(1 / 0)\nend\n',
        'fun main\n  print(undef_var)\nend\n',
    ]
}


def register(reg):
    reg(
        'battlestar64030',
        'qjs',
        ['--std', '--script', '/tools/exp64030a_battlestar.js'],
        tests,
        'github.com/xyproto/battlestar',
    )
