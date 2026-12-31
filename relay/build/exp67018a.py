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
        f'.ENTRY MAIN, 0\n'
        f'PUTS {_qstr(pre)}\n'
        f'PUTS "{D}"\n'
        f'PUTS {_qstr(post)}\n'
        f'HALT\n'
        f'.END\n'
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


wrap = {'vaxasm67018': emit}
labels = {
    'vaxasm67018': [
        'VAX Assembly',
        'DEC VAX-11 MACRO-32 assembly subset (MOVL, ADDL3, SOBGTR, JSB/RSB, .ASCIZ) / QuickJS',
    ]
}
tests = [
    (
        'MSG: .ASCIZ "VAX:"\n'
        '.ENTRY MAIN, 0\n'
        'MOVAB MSG, R0\n'
        'PUTS (R0)\n'
        'MOVL #5, R1\n'
        'CLRL R2\n'
        'LOOP:\n'
        'ADDL2 R1, R2\n'
        'SOBGTR R1, LOOP\n'
        'PUTN R2\n'
        'HALT\n'
        '.END\n',
        'VAX:15',
    ),
    (
        '.ENTRY MAIN, 0\n'
        'MOVL #6, R0\n'
        'MOVL #7, R1\n'
        'JSB MULIT\n'
        'PUTN R2\n'
        'HALT\n'
        'MULIT:\n'
        'MULL3 R0, R1, R2\n'
        'RSB\n'
        '.END\n',
        '42',
    ),
    (
        'ARR: .LONG 10, 25, 40\n'
        '.ENTRY MAIN, 0\n'
        'MOVAB ARR, R3\n'
        'MOVL (R3)+, R0\n'
        'ADDL2 (R3)+, R0\n'
        'CMPL R0, #35\n'
        'BEQL OK\n'
        'PUTS "NO"\n'
        'HALT\n'
        'OK:\n'
        'PUTS "SUM="\n'
        'PUTN R0\n'
        'HALT\n'
        '.END\n',
        'SUM=35',
    ),
    (emit('vax:' + D).replace(D, 'ok'), 'vax:ok'),
]
bad = {
    'vaxasm67018': [
        '.ENTRY MAIN, 0\nDIVL2 #0, R0\nHALT\n',
        '.ENTRY MAIN, 0\nBRB MISSING_LBL\nHALT\n',
        '.ENTRY MAIN, 0\nRSB\nHALT\n',
    ]
}


def register(reg):
    reg(
        'vaxasm67018',
        'qjs',
        ['--std', '--script', '/tools/exp67018a_vax.js'],
        tests,
        'rosettacode.org/wiki/Category:VAX_Assembly',
    )
