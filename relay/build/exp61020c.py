import json

D = '__INSERT_TABLE__'
K = 'fran61020'
REF = 'pldb.io/concepts/fran.html'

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

def emit_fran(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'emit <<<{D}>>>;'] + _emit_chunks(post)
    src = Source(' '.join(stmts) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['FRAN', 'Elliott & Hudak 1997 functional reactive animation with continuous behaviors, events and untilB / QuickJS'],
}

wrap = {K: emit_fran}

tests = [
    ('r = 10 + 5 * wiggle; sample r at [0, 0.5, 1, 1.5];', '10 15 10 5\n'),
    ('b = (time * 2) `untilB` (predicate (time >= 3) 0) --> (100 + time); sample b at [1, 2, 3, 4];', '2 4 103 104\n'),
    ('e1 = at 5; e2 = at 2; b = 1 `untilB` (e1 .|. e2) --> 9 `untilB` (at 4) --> 7; sample b at [1, 2, 3, 4, 5];', '1 9 9 7 7\n'),
]

bad = {
    K: [
        'sample missing at [0];',
        'b = 1 `untilB` 2;',
        'r = 1 / 0; sample r at [0];',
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
