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
        f'string({_qstr(pre)}) PUTS\n'
        f'string("{D}") PUTS\n'
        f'string({_qstr(post)}) PUTS\n'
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


wrap = {'rope61026': emit}
labels = {
    'rope61026': [
        'IpTables Rope',
        'Digitage RPN packet-matching & stack scripting language / QuickJS',
    ]
}
tests = [
    ('6 7 * PRINT', '42'),
    ('hex("7f454c46") PACKET 0 4 SLICE string("\\x7fELF") EQUAL IF string("MATCH") ELSE string("MISS") ENDIF PRINT', 'MATCH'),
    ('10 3 MOD 1 EQUAL PAYLOAD_LEN 0 EQUAL AND IF string("MATCH_OK") ELSE string("NO") ENDIF PRINT', 'MATCH_OK'),
    (emit('rope:' + D).replace(D, 'ok'), 'rope:ok'),
]
bad = {
    'rope61026': [
        '1 + PRINT',
        '1 IF string("x") PRINT',
        'UNKNOWN_OP',
    ]
}


def register(reg):
    reg(
        'rope61026',
        'qjs',
        ['--std', '--script', '/tools/exp61026a_rope.js'],
        tests,
        'en.wikipedia.org/wiki/IpTables_Rope',
    )
