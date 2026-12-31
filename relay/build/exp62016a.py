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
        f'write({_qstr(pre)})\n'
        f'write("{D}")\n'
        f'write({_qstr(post)})\n'
        f'stop\n'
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


wrap = {'mauto62016': emit}
labels = {
    'mauto62016': [
        'Mercury Autocode',
        '1950s Ferranti Mercury Autocode subset (single-letter int/real vars, cycle/repeat, jumps) / QuickJS',
    ]
}
tests = [
    (
        's = 0\n'
        'cycle i = 1, 1, 5\n'
        's = s + i\n'
        'repeat\n'
        'print(s)\n'
        'stop\n',
        '15',
    ),
    (
        'a = 9\n'
        'b = sqrt(a) + 4\n'
        'if b > 6 -> 10\n'
        'write("NO")\n'
        'stop\n'
        '10 write("SQ=", b)\n'
        'stop\n',
        'SQ=7',
    ),
    (
        "n = 1\n"
        "n' = 4\n"
        "cycle i = 1, 1, 3\n"
        "a(i) = i * 10\n"
        "repeat\n"
        "write(a(3) + n' + n)\n"
        "stop\n",
        '35',
    ),
    (emit('ma:' + D).replace(D, 'ok'), 'ma:ok'),
]
bad = {
    'mauto62016': [
        'foo = 1\nstop\n',
        'x = 1 / 0\nstop\n',
        '-> 99\nstop\n',
    ]
}


def register(reg):
    reg(
        'mauto62016',
        'qjs',
        ['--std', '--script', '/tools/exp62016a_mauto.js'],
        tests,
        'www.chilton-computing.org.uk/acl/literature/reports/autocode.htm',
    )
