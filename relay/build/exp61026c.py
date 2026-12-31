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
        f'((RELAY X) < (WRITE {_qstr(pre)}) (WRITE X) (WRITE {_qstr(post)}))\n'
        f'(PROVE (RELAY "{D}"))\n'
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


wrap = {'hcprvr61026': emit}
labels = {
    'hcprvr61026': [
        'HCPRVR',
        'Daniel Chester S-expression Horn Clause Prover / Python',
    ]
}
tests = [
    ('((MEMBER X (X . Z)))\n((MEMBER X (Y . Z)) < (MEMBER X Z))\n(PROVE (MEMBER b (a b c)) (WRITE "FOUND"))\n', 'FOUND'),
    ('((APPEND NIL Y Y))\n((APPEND (X . XS) Y (X . ZS)) < (APPEND XS Y ZS))\n(PROVE (APPEND (1 2) (3 4) R) (WRITE R))\n', '(1 2 3 4)'),
    ('((FACT 0 1))\n((FACT N R) < (> N 0) (IS N1 (- N 1)) (FACT N1 R1) (IS R (* N R1)))\n(PROVE (FACT 6 F) (WRITE F))\n', '720'),
    (emit('hcp:' + D).replace(D, 'ok'), 'hcp:ok'),
]
bad = {
    'hcprvr61026': [
        '((FACT 0 1))\n(PROVE (FACT 3 R))\n',
        '(PROVE (UNCLOSED',
        '((A) < (A))\n(PROVE (A))\n',
    ]
}


def register(reg):
    reg(
        'hcprvr61026',
        'python',
        ['-B', '/tools/exp61026c.py', 'hcprvr61026'],
        tests,
        'foldoc.org/HCPRVR',
    )
