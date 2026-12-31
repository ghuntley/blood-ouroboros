import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'kparlog61012': [
        'Kernel Parlog',
        'Kernel PARLOG (Clark & Gregory) explicit <= input matching, : guards, , parallel and & sequential conjunctions / CPython WASI',
    ]
}

REF = 'www.doc.ic.ac.uk/~klc/parlog.html'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('? nl.')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('? write("' + s[i:j] + '").')
            i = j
        else:
            out.append('? put(' + str(ord(c)) + ').')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('? write("' + D + '").')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'kparlog61012': emit}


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
    (
        'merge(X, Y, Z) <- X <= [H | T] : Z = [H | R], merge(T, Y, R).\n'
        'merge(X, Y, Z) <- X <= [] : Z = Y.\n'
        '? merge([1, 2], [3, 4], Out) , write(Out).',
        '1 2 3 4',
    ),
    (
        'prod(S) <- S = [10, 20, 30].\n'
        'cons(S) <- S <= [H | T] : write(H) & write(" ") & cons(T).\n'
        'cons(S) <- S <= [] : write("done").\n'
        '? cons(Stream) , prod(Stream).',
        '10 20 30 done',
    ),
    (
        'abs(X, Y) <- X < 0 : Y is 0 - X.\n'
        'abs(X, Y) <- X >= 0 : Y is X.\n'
        '? abs(-42, R) & write(R).',
        '42',
    ),
    ('? write("A") & write("B") & write("C").', 'ABC'),
]

bad = {
    'kparlog61012': [
        '? write("unterminated).',
        '? unknownPred(1).',
        'p(X) <- X <= [A | B] : write(A).\n? p(UnboundVar).',
        '? X is 1 / 0.',
    ]
}


def register(reg):
    reg('kparlog61012', 'python', ['-B', '/tools/exp61012h.py', 'kparlog61012'], TESTS, REF)
