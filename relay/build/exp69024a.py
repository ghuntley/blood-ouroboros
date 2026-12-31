import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    t = Source(text)
    t.raw = raw
    t.k = k
    return t


def _esc_c(s):
    if not s:
        return ''
    return (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_russell(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    return _make_source(raw, f'ChStr$puts["{_esc_c(a)}{D}{_esc_c(b)}"]\n', 'russell69024')


labels = {
    'russell69024': ['RUSSELL', 'Cornell 1979/1980 Demers & Boehm Russell language (func[], let..in..ni, guarded if/do, V[] cells) / CPython WASI'],
}

wrap = {
    'russell69024': emit_russell,
}

bad = {
    'russell69024': [
        'let x == 5 in x := 10 ni\n',
        'if 1 = 2 ==> put[1] fi\nput[missing]\n',
    ],
}

SPECS = {
    'russell69024': (
        [
            (
                'let\n'
                '  fact == func[n: val Short] {\n'
                '    if n <= 1 ==> 1 # n > 1 ==> n * fact[n - 1] fi\n'
                '  }\n'
                'in\n'
                '  put[fact[6]]\n'
                'ni\n',
                '720\n',
            ),
            (
                'let\n'
                '  i := Short$New[1];\n'
                '  sum := Short$New[0]\n'
                'in\n'
                '  do V[i] <= 5 ==>\n'
                '    if V[i] % 2 = 1 ==> sum := V[sum] + V[i] else sum := V[sum] fi;\n'
                '    i := V[i] + 1\n'
                '  od;\n'
                '  put[V[sum]]\n'
                'ni\n',
                '9\n',
            ),
            (
                '(* RUSSELL type-qualified string output *)\n'
                'ChStr$puts["R:"];\n'
                'put[42]\n',
                'R:42\n',
            ),
        ],
        'https://pldb.io/concepts/russell.html',
    ),
}


def register(reg):
    for k, (tests, ref) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp69024a.py', k], tests, ref)


def js_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'const a = ' + json.dumps(a_marker) + ';\n'
        'const d = "' + D + '";\n'
        'const b = ' + json.dumps(b_marker) + ';\n'
        'std.out.puts(a + d + b);\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and hasattr(t, 'raw') and t.count(D) == 1
    k = getattr(t, 'k', None)
    assert k in wrap, f'unknown wrap template key {k!r}'
    inner = wrap[k](t.raw)
    a_marker, b_marker = inner.split(D)
    return (
        'import sys\n'
        'a = ' + repr(a_marker) + '\n'
        'd = "' + D + '"\n'
        'b = ' + repr(b_marker) + '\n'
        '_ = sys.stdout.write(a + d + b)\n'
    )
