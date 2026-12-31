# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '0. OUTPUT RELAY FILE-C ; HSP C .\n'
        '1. MOVE "' + _esc(a) + '" TO OUT (C) .\n'
        '2. WRITE-ITEM C .\n'
        '3. MOVE "' + D + '" TO OUT (C) .\n'
        '4. WRITE-ITEM C .\n'
        '5. MOVE "' + _esc(b) + '" TO OUT (C) .\n'
        '6. WRITE-ITEM C .\n'
        '7. CLOSE-OUT FILES C .\n'
        '8. STOP . (END)\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'flowmatic60008': ['FLOW-MATIC', 'UNIVAC B-0 English-sentence numbered operations / C17 WASI'],
}

wrap = {
    'flowmatic60008': emit,
}

tests = [
    (
        '0. OUTPUT RESULT FILE-C ; HSP C .\n'
        '1. MOVE 6 TO X .\n'
        '2. MOVE 7 TO Y .\n'
        '3. MULTIPLY X BY Y GIVING Z (C) .\n'
        '4. WRITE-ITEM C .\n'
        '5. STOP . (END)\n',
        '42',
    ),
    (
        '0. INPUT IN FILE-A ; OUTPUT OUT FILE-B .\n'
        '1. MOVE 1 TO I .\n'
        '2. MOVE 0 TO S .\n'
        '3. COMPARE I WITH 5 ; IF GREATER GO TO OPERATION 7 ; OTHERWISE GO TO OPERATION 4 .\n'
        '4. ADD I TO S .\n'
        '5. ADD 1 TO I .\n'
        '6. JUMP TO OPERATION 3 .\n'
        '7. MOVE S TO VAL (B) .\n'
        '8. WRITE-ITEM B .\n'
        '9. STOP .\n',
        '15',
    ),
    (
        '0. OUTPUT OUT FILE-C .\n'
        '1. MOVE "OK" TO MSG (C) .\n'
        '2. SET OPERATION 3 TO GO TO OPERATION 5 .\n'
        '3. MOVE "BAD" TO MSG (C) .\n'
        '4. JUMP TO OPERATION 5 .\n'
        '5. TEST "Z" AGAINST Z ; IF EQUAL GO TO OPERATION 6 ; OTHERWISE GO TO OPERATION 7 .\n'
        '6. WRITE-ITEM C .\n'
        '7. STOP . (END)\n',
        'OK',
    ),
    (
        emit('1\n"a"\t__INSERT_TABLE__\n2').replace(D, '9aX'),
        '1\n"a"\t9aX\n2',
    ),
]

bad = [
    '1. MOVE 1 TO X .\n',
    '0. UNKNOWN VERB .\n1. STOP .\n',
    '0. DIVIDE 1 BY 0 GIVING X .\n1. STOP .\n',
]


def register(reg):
    reg('flowmatic60008', 'exp60008d', [], tests, 'en.wikipedia.org/wiki/FLOW-MATIC')
