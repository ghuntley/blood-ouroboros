import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'cuch61012': [
        'CUCH',
        'CUCH (Bohm & Gross, 1966) Curry-Church combinator (S/K/I/B/C/W/Y) and normal-order lambda calculus / QuickJS',
    ]
}

REF = 'en.wikipedia.org/wiki/Combinatory_logic'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl;')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('print "' + s[i:j] + '";')
            i = j
        else:
            out.append('putc ' + str(ord(c)) + ';')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('print "' + D + '";')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'cuch61012': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    ('printnum (S K K 19);', '19'),
    ('add = \\m n f x. m f (n f x);\nmul = \\m n f x. m (n f) x;\nprintnum (mul 6 (add 3 4));', '42'),
    ('true = K;\nfalse = K I;\ncond = \\p a b. p a b;\nprintnum (cond false 10 25);', '25'),
    ('printnum (C K 11 99);', '99'),
]

bad = {
    'cuch61012': [
        'print "unterminated;',
        'printnum (unboundVar 1);',
        'printnum (\\x.x x) (\\x.x x);',
        'printnum (S K;',
    ]
}


def register(reg):
    reg('cuch61012', 'qjs', ['--std', '--script', '/tools/exp61012b_cuch61012.js'], TESTS, REF)
