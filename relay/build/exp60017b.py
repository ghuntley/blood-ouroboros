import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert '\x00' not in raw
    pre, post = raw.split(D, 1)
    lines = [
        '       IDENT   RELAY',
        '       SA1     MSG',
        '       RJ      =PRINT',
        '       EXIT',
        'MSG    BSS     0',
    ]

    def push_text(s):
        i = 0
        n = len(s)
        while i < n:
            o = ord(s[i])
            if s[i] == '~' or o < 32 or o >= 127:
                lines.append('       CON     %d' % o)
                i += 1
            else:
                j = i
                while j < n and s[j] != '~' and 32 <= ord(s[j]) < 127:
                    j += 1
                lines.append('       DIS     ~' + s[i:j] + '~')
                i = j

    push_text(pre)
    lines.append('       DIS     ~' + D + '~')
    push_text(post)
    lines.extend(['       CON     0', '       END'])
    t = Source('\n'.join(lines) + '\n')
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


wrap = {'compass60017': emit}
labels = {
    'compass60017': [
        'COMPASS',
        'CDC 6000/Cyber 60-bit macro assembly and simulator / C17 WASI',
    ]
}
tests = [
    (
        '       IDENT   ARITH\n       SA1     A\n       SA2     B\n       IX6     X1*X2\n       WRITEN  X6\n       EXIT\nA      CON     6\nB      CON     7\n       END\n',
        '42',
    ),
    (
        '       IDENT   LOOP\n       SB1     1\n       SB2     0\n       SB3     3\n       SA1     BASE\nLOOP   SX6     X1+B2\n       WRITEC  X6\n       SB2     B2+B1\n       LT      B2,B3,LOOP\n       EXIT\nBASE   CON     65\n       END\n',
        'ABC',
    ),
    (
        '       IDENT   MAC\nADD2   MACRO   DST,A,B\n       IX{DST} X{A}+X{B}\n       ENDM\nSTART  SA1     V1\n       SA2     V2\n       ADD2    6,1,2\n       SA6     RES\n       SA3     RES\n       WRITEN  X3\n       EXIT\nV1     CON     19\nV2     CON     25\nRES    BSS     1\n       END     START\n',
        '44',
    ),
    (emit('cdc\n' + D).replace(D, '6600'), 'cdc\n6600'),
]
bad = {
    'compass60017': [
        '       IDENT   BAD\n       UNKNOWN X1\n       END\n',
        '       IDENT   NOEND\n       EXIT\n',
        '       IDENT   UNDEF\n       SA1     MISSING\n       END\n',
    ]
}


def register(reg):
    reg('compass60017', 'exp60017b', [], tests, 'en.wikipedia.org/wiki/COMPASS')
