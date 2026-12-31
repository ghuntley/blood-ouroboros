import json

D = '__INSERT_TABLE__'
K = 'clover61020'
REF = 'pldb.io/concepts/clover.html'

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
        elif 32 <= o <= 126:
            out.append(ch)
        else:
            out.append(f'\\x{o:02x}')
    return ''.join(out)

def _emit_chunks(s):
    return [f'emit "{_esc(s[i:i + 65536])}";' for i in range(0, len(s), 65536)]

def emit_clover(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'emit <<<{D}>>>;'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['CLOVER', 'Braine & Clack 1996 UCL object-oriented functional language with immutable classes and HOFs / QuickJS'],
}

wrap = {K: emit_clover}

tests = [
    ('class Counter(val) { method inc(n) = Counter(val + n); method get() = val; } print Counter(10).inc(5).inc(20).get();', '35\n'),
    (
        'class Shape() { method area() = 0; } '
        'class Rect(w, h) extends Shape() { method area() = w * h; } '
        'class Sq(s) extends Rect(s, s) {} '
        'fun total(xs) = fold(fn (a, x) -> a + x.area(), 0, xs); '
        'print total([Rect(3, 4), Sq(5)]);',
        '37\n',
    ),
    (
        'fun fact(n) = if n <= 1 then 1 else n * fact(n - 1); '
        'print (let xs = filter(fn x -> x > 2, [1, 2, 3, 4]) in map(fact, xs));',
        '[6, 24]\n',
    ),
]

bad = {
    K: [
        'print Unknown(1);',
        'class A(x) {} print A(1).missing();',
        'fun f(x) = ;',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp61020a_{K}.js'], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.replaceAll({json.dumps(mark)}, d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
