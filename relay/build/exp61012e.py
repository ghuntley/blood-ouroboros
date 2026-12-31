import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'coralpp61012': [
        'Coral++',
        'Coral++ (Ramakrishnan et al., VLDB 1993) deductive Datalog rules, +=/-= updates and object methods / CPython WASI',
    ]
}

REF = 'pldb.io/concepts/coralpp.html'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('nl.')
            i += 1
        elif 32 <= ord(c) <= 126 and c != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            out.append('write("' + s[i:j] + '").')
            i = j
        else:
            out.append('putch(' + str(ord(c)) + ').')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append(_encode_chunk(left))
    parts.append('write("' + D + '").')
    if right:
        parts.append(_encode_chunk(right))
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'coralpp61012': emit}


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
    ('edge(1,2). edge(2,3). edge(3,4).\nreach(X,Y) :- edge(X,Y).\nreach(X,Z) :- reach(X,Y), edge(Y,Z).\n? reach(1, Z).', '2 3 4'),
    ('obj(e1, salary=65000).\nobj(e2, salary=40000).\nhigh(E) :- obj(E), E->salary > 50000.\n? high(X).', 'e1'),
    ('item(alpha, 10).\nitem(beta, 20).\nitem(X, Y) -= item(X, Y), Y < 15.\n? item(K, V).', 'beta 20'),
    ('base(2). base(3).\ndbl(Y) :- base(X), Y = X * 2.\n? dbl(Z).', '4 6'),
]

bad = {
    'coralpp61012': [
        'write("unterminated).',
        'p(1)',
        'q(Y) :- p(X), Y = X / 0.\np(5).\n? q(Z).',
        '? 1 = 1.',
    ]
}


def register(reg):
    reg('coralpp61012', 'python', ['-B', '/tools/exp61012e.py', 'coralpp61012'], TESTS, REF)
