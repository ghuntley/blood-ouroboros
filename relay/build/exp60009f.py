import json

D = '__INSERT_TABLE__'
K = 'insight60009'
REF = 'pldb.io/concepts/insight.html'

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
    parts = []
    for i in range(0, len(s), 65536):
        parts.append('emit("' + _esc(s[i:i + 65536]) + '");')
    return parts

def emit_insight(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'emit(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('where declare s: integer sequence; relations s = 0; ' + ' '.join(stmts) + ' endwhere.\n')
    src.raw = raw
    return src

labels = {
    K: ['INSIGHT', 'Shapiro & Haralick 1983 Lucid-family relational dataflow language with fby and seqarray / C17 WASI'],
}

wrap = {K: emit_insight}

tests = [
    (
        'where\n'
        '  declare\n'
        '    n: integer sequence;\n'
        '    s: integer sequence;\n'
        '  relations\n'
        '    n = 1 fby n + 1;\n'
        '    s = n fby s + next n;\n'
        '    output s[0..4];\n'
        'endwhere.\n',
        '1 3 6 10 15\n',
    ),
    (
        'where\n'
        '  declare\n'
        '    stage[1:4]: integer seqarray;\n'
        '    k: translator integer;\n'
        '  relations\n'
        '    stage[1] = 1 fby stage[1] * 2;\n'
        '    foreach k = 2 to 4\n'
        '      stage[k] = stage[k - 1] + k;\n'
        '    endfor;\n'
        '    output stage[4][0..2];\n'
        'endwhere.\n',
        '10 11 13\n',
    ),
    (
        'where\n'
        '  declare\n'
        '    x: integer sequence;\n'
        '    m: integer sequence;\n'
        '  relations\n'
        '    x = 3 fby 7 fby 2 fby 9 fby 4;\n'
        '    m = x fby if next x > m then next x else m;\n'
        '    output m[0..4];\n'
        'endwhere.\n',
        '3 7 7 9 9\n',
    ),
]

bad = {
    K: [
        'where declare x: integer sequence; relations x = x + 1; output x[0..0]; endwhere.',
        'where declare x: integer sequence; relations x = 1; endwhere',
        'where declare x relations endwhere.',
    ]
}

def register(reg):
    reg(K, 'exp60009f', [], tests, REF)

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
