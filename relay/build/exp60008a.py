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
        'PROCESS RELAY\n'
        'CHAPTER MAIN\n'
        'ENTRY START\n'
        'WRITE("' + _esc(a) + '", "' + D + '", "' + _esc(b) + '")\n'
        'RETURN\n'
        'ENDPROCESS\n'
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
    'babbage60008': ['Babbage', 'GEC 4000 high-level assembly language subset / C17 WASI'],
}

wrap = {
    'babbage60008': emit,
}

tests = [
    (
        'PROCESS FACT\n'
        'CHAPTER MAIN\n'
        'ENTRY START\n'
        'WORD N := 1\n'
        'WORD F := 1\n'
        'WHILE N <= 5 LOOP\n'
        '  F := F * N\n'
        '  N := N + 1\n'
        'REPEAT\n'
        'WRITE("5!=", F, "\\n")\n'
        'RETURN\n'
        'ENDPROCESS\n',
        '5!=120\n',
    ),
    (
        'PROCESS FIB\n'
        'CHAPTER MAIN\n'
        'ENTRY START\n'
        'WRITE(FIB(7))\n'
        'OUTCH(65)\n'
        'RETURN\n'
        'CHAPTER HELPER\n'
        'PROC FIB(K)\n'
        'IF K <= 1 THEN RETURN K FI\n'
        'RETURN FIB(K - 1) + FIB(K - 2)\n'
        'ENDPROC\n'
        'ENDPROCESS\n',
        '13A',
    ),
    (
        'PROCESS ARITH\n'
        'CHAPTER MAIN\n'
        'ENTRY START\n'
        'LITERAL BASE = 10\n'
        'HALF X := 27\n'
        'BYTE Y := X MOD BASE\n'
        'IF Y > 5 THEN WRITE(X + Y) ELSE WRITE(0) FI\n'
        'RETURN\n'
        'ENDPROCESS\n',
        '34',
    ),
    (
        emit('A\\"B\t\n__INSERT_TABLE__\nZ').replace(D, '0123X'),
        'A\\"B\t\n0123X\nZ',
    ),
]

bad = [
    'PROCESS UNCLOSED\nWRITE("hi")\n',
    'PROCESS DIVZ\nWORD X := 1 / 0\nENDPROCESS\n',
    'PROCESS BAD\nUNKNOWN_OP\nENDPROCESS\n',
]


def register(reg):
    reg('babbage60008', 'exp60008a', [], tests, 'en.wikipedia.org/wiki/Babbage_(programming_language)')
