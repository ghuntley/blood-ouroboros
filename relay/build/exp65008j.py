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
        elif ch == "'":
            out.append("\\'")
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
        'MODULE EmitData\n'
        "@PRINT '" + _esc(a) + "';\n"
        "@PRINT '" + D + "';\n"
        "@PRINT '" + _esc(b) + "';\n"
        'END EmitData\n'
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
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ", d), end='')\n"
    )


labels = {
    'abel65008': ['ABEL', 'Data I/O Advanced Boolean Expression Language PLD simulator / Python'],
}

wrap = {
    'abel65008': emit,
}

tests = [
    (
        'MODULE Mux2\n'
        "TITLE '2-to-1 Multiplexer'\n"
        'DECLARATIONS\n'
        '  A, B, S pin;\n'
        "  Y pin istype 'com';\n"
        'EQUATIONS\n'
        '  Y = (!S & A) # (S & B);\n'
        'TEST_VECTORS ([S, A, B] -> Y)\n'
        '  [0, 1, 0] -> 1;\n'
        '  [1, 1, 0] -> 0;\n'
        'END Mux2\n',
        'PASS 1\nPASS 0\n',
    ),
    (
        'MODULE TTable\n'
        'DECLARATIONS\n'
        '  A, B pin;\n'
        '  F pin;\n'
        '  IN_SET = [A, B];\n'
        'EQUATIONS\n'
        '  TRUTH_TABLE (IN_SET -> F)\n'
        '    [0, .X.] -> 1;\n'
        '    [1, 1] -> 1;\n'
        '    [1, 0] -> 0;\n'
        'TEST_VECTORS (IN_SET -> F)\n'
        '  [0, 0] -> ?;\n'
        '  [1, 0] -> ?;\n'
        'END TTable\n',
        'F=1\nF=0\n',
    ),
    (
        'MODULE XorGate\n'
        'DECLARATIONS\n'
        '  P, Q pin;\n'
        '  Z pin;\n'
        'EQUATIONS\n'
        '  Z = P $ Q;\n'
        'TEST_VECTORS ([P, Q] -> Z)\n'
        '  [1, 1] -> ?;\n'
        'END XorGate\n',
        'Z=0\n',
    ),
    (
        emit("ab'\t\n__INSERT_TABLE__\nok").replace(D, 'ABL'),
        "ab'\t\nABL\nok",
    ),
]

bad = [
    'TITLE \'NoModule\'\nEND NoModule\n',
    'MODULE M\nDECLARATIONS\n  A, B pin; Y pin;\nEQUATIONS\n  Y = A & B;\nTEST_VECTORS ([A, B] -> Y)\n  [1, 0] -> 1;\nEND M\n',
    'MODULE M\nEQUATIONS\n  Y = A & ;\nEND M\n',
]


def register(reg):
    reg('abel65008', 'python', ['-B', '/tools/exp65008a.py', 'abel65008'], tests, 'https://pldb.io/concepts/abel.html')
