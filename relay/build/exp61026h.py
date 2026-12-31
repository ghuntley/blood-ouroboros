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
        f'EVENT Emit {{\n'
        f'  WRITE({_qstr(pre)}, "{D}", {_qstr(post)});\n'
        f'}}\n'
        f'SCHEDULE Emit AT 0;\n'
        f'SIMULATE UNTIL 1;\n'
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


wrap = {'edsim61026': emit}
labels = {
    'edsim61026': [
        'EDSIM',
        '1977 Leicester Polytechnic discrete-event simulation language / Python',
    ]
}
tests = [
    ('VAR q = 0;\nEVENT Arrive {\n  q = q + 1;\n  IF (q < 3) { SCHEDULE Arrive AFTER 5; }\n}\nEVENT Report {\n  PRINT("t=", CLOCK, " q=", q);\n}\nSCHEDULE Arrive AT 0;\nSCHEDULE Report AT 12;\nSIMULATE UNTIL 15;\n', 't=12 q=3\n'),
    ('EVENT Ping(n) {\n  WRITE(n);\n  IF (n > 1) { SCHEDULE Ping(n - 1) AFTER 2; }\n}\nSCHEDULE Ping(3) AT 1;\nSIMULATE UNTIL 10;\n', '321'),
    ('EVENT Late { WRITE("L"); }\nEVENT Early { WRITE("E"); }\nSCHEDULE Late AT 10;\nSCHEDULE Early AT 2;\nSIMULATE UNTIL 10;\n', 'EL'),
    (emit('ed:' + D).replace(D, 'sim'), 'ed:sim'),
]
bad = {
    'edsim61026': [
        'EVENT A { WRITE(1); }\nSCHEDULE A AT 0;\n',
        'EVENT A { SCHEDULE Missing AT 1; }\nSCHEDULE A AT 0;\nSIMULATE UNTIL 5;\n',
        'EVENT A { SCHEDULE A AT -1; }\nSCHEDULE A AT 0;\nSIMULATE UNTIL 5;\n',
    ]
}


def register(reg):
    reg(
        'edsim61026',
        'python',
        ['-B', '/tools/exp61026h.py', 'edsim61026'],
        tests,
        'pldb.io/concepts/edsim.html',
    )
