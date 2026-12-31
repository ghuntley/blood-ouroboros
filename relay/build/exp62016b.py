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
        f'MODULE EMIT_MOD\n'
        f'PROGRAM : MAIN\n'
        f'WRITE({_qstr(pre)})\n'
        f'WRITE("{D}")\n'
        f'WRITE({_qstr(post)})\n'
        f'ENDROUTINE\n'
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


wrap = {'planc62016': emit}
labels = {
    'planc62016': [
        'PLANC',
        'PLANC left-to-right assignment (=:), routines, and structured control flow / QuickJS',
    ]
}
tests = [
    (
        'MODULE M1\n'
        'PROGRAM : P1\n'
        'INTEGER : a, b\n'
        '6 * 7 =: a =: b\n'
        'WRITE(a + b)\n'
        'ENDROUTINE\n'
        'ENDMODULE\n',
        '84',
    ),
    (
        'MODULE M2\n'
        'ROUTINE : double_it(x)\n'
        'RETURN x * 2\n'
        'ENDROUTINE\n'
        'PROGRAM : P2\n'
        'INTEGER : i, s\n'
        '0 =: s\n'
        'FOR i := 1 TO 4 DO\n'
        '  s + double_it(i) =: s\n'
        'ENDFOR\n'
        'WRITE("SUM=", s)\n'
        'ENDROUTINE\n'
        'ENDMODULE\n',
        'SUM=20',
    ),
    (
        'MODULE M3\n'
        'PROGRAM : P3\n'
        'INTEGER ARRAY : arr(1:3)\n'
        '10 =: arr(1)\n'
        '25 =: arr(2)\n'
        'IF arr(2) > arr(1) THEN\n'
        '  WRITE("OK:", arr(1) + arr(2))\n'
        'ELSE\n'
        '  WRITE("FAIL")\n'
        'ENDIF\n'
        'ENDROUTINE\n'
        'ENDMODULE\n',
        'OK:35',
    ),
    (emit('planc:' + D).replace(D, 'ok'), 'planc:ok'),
]
bad = {
    'planc62016': [
        'MODULE B1\nPROGRAM : P\n1 =: undeclared_var\nENDROUTINE\nENDMODULE\n',
        'MODULE B2\nPROGRAM : P\nWRITE(1 / 0)\nENDROUTINE\nENDMODULE\n',
        'WRITE(1)\n',
    ]
}


def register(reg):
    reg(
        'planc62016',
        'qjs',
        ['--std', '--script', '/tools/exp62016b_planc.js'],
        tests,
        'en.wikipedia.org/wiki/PLANC',
    )
