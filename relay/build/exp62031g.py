import json

D = '__INSERT_TABLE__'
K = 'musicsp62031'
REF = 'pldb.io/concepts/music-sp.html'

class Source(str):
    pass

def _emit_chunks(s):
    return [f'PRINTSTR {json.dumps(s[i:i + 65536])}' for i in range(0, len(s), 65536)]

def emit_musicsp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    lines = _emit_chunks(pre) + [f'PRINTRAW <<<{D}>>>'] + _emit_chunks(post)
    src = Source('\n'.join(lines) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['MUSIC/SP', 'McGill University 1972 interactive mainframe command/job language (/SYS, /FILE, /DATA, /LOAD, /IF) / CPython WASI'],
}

wrap = {K: emit_musicsp}

tests = [
    (
        '/SYS REGION=4096K\n'
        '/FILE NUMS\n'
        '/DATA\n'
        '10\n25\n7\n'
        '/ENDDATA\n'
        '/LOAD SUM NUMS\n',
        '42\n',
    ),
    (
        '/FILE NAMES\n'
        '/DATA\n'
        'Zoe\nAda\nBob\n'
        '/ENDDATA\n'
        '/LOAD SORT NAMES\n',
        'Ada\nBob\nZoe\n',
    ),
    (
        '/SET X = 6\n'
        '/SET Y = $X * 7\n'
        '/IF $Y = 42 /THEN PRINT "OK"\n',
        'OK\n',
    ),
]

bad = {
    K: [
        '/LOAD SUM MISSING',
        '/UNKNOWNCMD',
        '/DATA\nunterminated',
    ]
}

def register(reg):
    reg(K, 'python', ['-B', '/tools/exp62031b.py', K], tests, REF)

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
