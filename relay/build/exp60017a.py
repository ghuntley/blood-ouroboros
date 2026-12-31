import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


_HDR = """|0000 @bank $2 @addr $2
|0100 #0000 .bank STZ2 ;data .addr STZ2
@chunk .bank LDZ2 ;exp/sbank STA2 .addr LDZ2 ;exp/saddr STA2 ;exp #02 DEO2 ;buf
@loop LDAk DUP #00 EQU ,done JCN #18 DEO INC2 DUP2 ;buf_end LTH2 ,loop JCN POP2
.addr LDZ2 #0200 ADD2 DUP2 .addr STZ2 #0000 NEQ2 ,chunk JCN
.bank LDZ2 INC2 .bank STZ2 ,chunk JMP
@done POP POP2 BRK
@exp 01 0200 &sbank 0000 &saddr 0000 0000 :buf
|0200 @buf $0200 @buf_end
|0400 @data """


def _enc_chunk(s):
    parts = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        o = ord(c)
        if o < 33 or o >= 127:
            parts.append('%02x' % o)
            i += 1
        else:
            j = i
            while j < n and 33 <= ord(s[j]) < 127:
                j += 1
            parts.append('"' + s[i:j])
            i = j
    return ' '.join(parts)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert '\x00' not in raw
    pre, post = raw.split(D, 1)
    segs = [x for x in (_enc_chunk(pre), '"' + D, _enc_chunk(post), '00') if x]
    t = Source(_HDR + ' '.join(segs) + '\n')
    t.raw = raw
    assert t.count(D) == 1 and t.isascii()
    return t


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"const d='{D}';\n"
        f"std.out.puts({json.dumps(s)}.split({json.dumps(mark)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    mark = '@@TABLE@@'
    while mark in t:
        mark = '@' + mark + '@'
    s = t.replace(D, mark)
    return (
        f"d='{D}'\n"
        f"print({repr(s)}.replace({repr(mark)},d),end='')\n"
    )


wrap = {'uxntal60017': emit}
labels = {
    'uxntal60017': [
        'Uxntal',
        'Uxn 8/16-bit stack VM assembly with macros and multi-bank expansion / C17 WASI',
    ]
}
tests = [
    ('|0100 #2a #0a DIVk DUP #30 ADD #18 DEO MUL SUB #30 ADD #18 DEO BRK', '42'),
    ('|0100 #41 @loop DUP #18 DEO INC DUP #44 LTH ,loop JCN POP BRK', 'ABC'),
    ('%emit { #18 DEO } |0100 ;msg @p LDAk DUP #00 EQU ,done JCN emit INC2 ,p JMP @done POP2 BRK @msg "Uxn 21 00', 'Uxn!'),
    (emit('hi\n' + D).replace(D, 'uxn'), 'hi\nuxn'),
]
bad = {
    'uxntal60017': [
        '|0100 BADOP BRK',
        '|0100 ;missing JMP2 BRK',
        '|0100 ( unclosed comment',
    ]
}


def register(reg):
    reg('uxntal60017', 'exp60017a', [], tests, 'wiki.xxiivv.com/site/uxntal.html')
