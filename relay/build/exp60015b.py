import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_nuprl(s):
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source('(\\x.x)("' + _esc_nuprl(a) + D + _esc_nuprl(b) + '") ;;\n')
    t.raw = raw
    return t


def dyn(d, k='nuprl60015'):
    return _esc_nuprl(d)


def js_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('std.out.puts(' + json.dumps(a + m + b) + '.split(' + json.dumps(m) + ').join("' + D + '"));\n')
    s.raw = t
    return s


def py_wrap(t):
    assert t.isascii() and t.count(D) == 1
    m = '__T0__'
    i = 0
    while m in t:
        i += 1
        m = f'__T{i}__'
    a, b = t.split(D)
    s = Source('print(' + ascii(a + m + b) + '.replace(' + repr(m) + ', "' + D + '"), end="")\n')
    s.raw = t
    return s


labels = {
    'nuprl60015': ['Nuprl', 'Constructive type theory lazy term evaluator (lambda, ind, spread, decide) / C WASI']
}

tests = {
    'nuprl60015': [
        (
            'let fact = \\n. ind(n; x,y.0; 1; u,v.u*v) ;;\nfact(5) ;;\n',
            '120',
        ),
        (
            'spread(<decide(inl("hello"); x.x; y.y), 42>; a, b. atom_eq(a; "hello"; "OK"; "NO")) ;;\n',
            'OK',
        ),
        (
            'list_ind(2 . 3 . 4 . nil; 0; h,t,acc. h * h + acc) ;;\n',
            '29',
        ),
        (
            'let first = \\p. spread(p; x,y.x) ;;\nfirst(<"A\\"B\\\\C\\n", axiom>) ;;\n',
            'A"B\\C\n',
        ),
    ]
}

bad = {
    'nuprl60015': 'spread(42; x,y.x) ;;\n'
}

wrap = {'nuprl60015': emit}

refs = {
    'nuprl60015': 'nuprl-web.cs.cornell.edu/book/Rules.html'
}


def register(reg):
    reg('nuprl60015', 'exp60015b', [], tests['nuprl60015'], refs['nuprl60015'])
