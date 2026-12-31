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
    code = "MAIN = .OUT('" + _esc(a) + "', '" + D + "', '" + _esc(b) + "') .;\n"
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
    'cwic61019': ['CWIC', 'Compiler for Writing and Implementing Compilers grammar & AST VM / CPython WASI'],
}

wrap = {
    'cwic61019': emit,
}

tests = [
    (
        ".INPUT 'a + b * c'\n"
        "EXPR = TERM ( '+' TERM .OUT('ADD;') / '-' TERM .OUT('SUB;') )* .;\n"
        "TERM = FACTOR ( '*' FACTOR .OUT('MUL;') )* .;\n"
        "FACTOR = .ID .OUT('LD ', *1, ';') .;\n",
        'LD a;LD b;LD c;MUL;ADD;',
    ),
    (
        ".INPUT 'sum 12 30'\n"
        "PROG = .ID .NUM .NUM :ADD[3] .OUTL(*1) .;\n",
        'ADD(sum,12,30)\n',
    ),
    (
        ".INPUT 'x'\n"
        "S = ( 'y' .OUT('NO') / .ID .OUT('YES:', *1) ) .;\n",
        'YES:x',
    ),
    (
        emit("'q'\n\t__INSERT_TABLE__\nr").replace(D, 'd4X'),
        "'q'\n\td4X\nr",
    ),
]

bad = [
    ".INPUT 'bad'\nMAIN = 'good' .;\n",
    "MAIN = UNDEFINED_RULE .;\n",
    "MAIN = .OUT('unclosed) .;\n",
]


def register(reg):
    reg('cwic61019', 'python', ['-B', '/tools/exp61019a.py', 'cwic61019'], tests, 'en.wikipedia.org/wiki/CWIC')
