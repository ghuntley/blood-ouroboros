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
        f'PUTS {_qstr(pre)}\n'
        f'PUTS "{D}"\n'
        f'PUTS {_qstr(post)}\n'
        f'HLT\n'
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


wrap = {'popasm62016': emit}
labels = {
    'popasm62016': [
        'PopAsm',
        'PopAsm x86-style macro assembler with exact rational EQU arithmetic / QuickJS',
    ]
}
tests = [
    (
        'FRAC EQU (1/3 + 2/3) * 42\n'
        'MOV EAX, FRAC\n'
        'WRITEN EAX\n'
        'HLT\n',
        '42',
    ),
    (
        'msg DB "POPASM", 0\n'
        'PUTS OFFSET msg\n'
        'MOV ECX, 3\n'
        'MOV EAX, 0\n'
        'L1:\n'
        'ADD EAX, ECX\n'
        'LOOP L1\n'
        'WRITEC 58\n'
        'WRITEN EAX\n'
        'HLT\n',
        'POPASM:6',
    ),
    (
        'MOV EAX, 10\n'
        'CMP EAX, 10\n'
        'JZ OK\n'
        'PUTS "BAD"\n'
        'HLT\n'
        'OK:\n'
        'PUTS "EQUAL"\n'
        'HLT\n',
        'EQUAL',
    ),
    (emit('pa:' + D).replace(D, 'ok'), 'pa:ok'),
]
bad = {
    'popasm62016': [
        'X EQU 1/0\nHLT\n',
        'BADOP EAX, 1\n',
        'JMP NOWHERE\n',
    ]
}


def register(reg):
    reg(
        'popasm62016',
        'qjs',
        ['--std', '--script', '/tools/exp62016c_popasm.js'],
        tests,
        'popasm.sourceforge.net/files/usr_man.pdf',
    )
