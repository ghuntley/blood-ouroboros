import json

D = '__INSERT_TABLE__'
K = 'gcl61020'
REF = 'en.wikipedia.org/wiki/Guarded_Command_Language'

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
    return [f'write("{_esc(s[i:i + 65536])}");' for i in range(0, len(s), 65536)]

def emit_gcl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'write(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ["Dijkstra's guarded command language", 'Dijkstra 1975 GCL with if..fi, do..od, abort and simultaneous assignment / QuickJS'],
}

wrap = {K: emit_gcl}

tests = [
    ('x := 48; y := 18; do x > y -> x := x - y [] y > x -> y := y - x od; print(x)', '6'),
    ('a, b, n := 0, 1, 7; do n > 0 -> a, b, n := b, a + b, n - 1 od; print(a)', '13'),
    ('x := 10; y := 25; if x >= y -> m := x [] y >= x -> m := y fi; skip; print(m)', '25'),
]

bad = {
    K: [
        'x := 5; if x > 10 -> x := 1 [] x < 0 -> x := 2 fi',
        'abort',
        'if true -> x := 1',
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
