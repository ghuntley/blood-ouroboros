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
        f'MODULE EMIT_SYS;\n'
        f'TASK MAIN PRIORITY 10\n'
        f'BEGIN\n'
        f'  WRITE({_qstr(pre)}, "{D}", {_qstr(post)});\n'
        f'END;\n'
        f'ENDMODULE\n'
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


wrap = {'ltr262016': emit}
labels = {
    'ltr262016': [
        'LTR2',
        'Real-time modular language (LTR2) with priority tasks and SIGNAL/SEND/WAIT concurrency / Python WASM',
    ]
}
tests = [
    (
        'MODULE M1;\n'
        'SIGNAL ch;\n'
        'TASK PRODUCER PRIORITY 10\n'
        'BEGIN\n'
        '  SEND ch, 42;\n'
        'END;\n'
        'TASK CONSUMER PRIORITY 5\n'
        'INTEGER v := 0;\n'
        'BEGIN\n'
        '  WAIT ch, v;\n'
        '  WRITE("SIG=", v);\n'
        'END;\n'
        'ENDMODULE\n',
        'SIG=42',
    ),
    (
        'MODULE M2;\n'
        'PROCEDURE ACC(n) IS\n'
        'INTEGER i := 1;\n'
        'INTEGER s := 0;\n'
        'BEGIN\n'
        '  LOOP WHILE i <= n DO\n'
        '    s := s + i;\n'
        '    i := i + 1;\n'
        '  ENDLOOP;\n'
        '  RETURN s;\n'
        'END;\n'
        'TASK T PRIORITY 1\n'
        'BEGIN\n'
        '  WRITE(ACC(6));\n'
        'END;\n'
        'ENDMODULE\n',
        '21',
    ),
    (
        'MODULE M3;\n'
        'TASK HI PRIORITY 20\n'
        'BEGIN\n'
        '  WRITE("A");\n'
        'END;\n'
        'TASK LO PRIORITY 1\n'
        'BEGIN\n'
        '  WRITE("B");\n'
        'END;\n'
        'ENDMODULE\n',
        'AB',
    ),
    (emit('ltr2:' + D).replace(D, 'ok'), 'ltr2:ok'),
]
bad = {
    'ltr262016': [
        'MODULE B1; SIGNAL s; TASK T PRIORITY 1 BEGIN WAIT s, x; END; ENDMODULE\n',
        'MODULE B2; TASK T PRIORITY 1 BEGIN SEND nosig, 1; END; ENDMODULE\n',
        'TASK ONLY;\n',
    ]
}


def register(reg):
    reg(
        'ltr262016',
        'python',
        ['-B', '/tools/exp62016g.py', 'ltr262016'],
        tests,
        'foldoc.org/LTR2',
    )
