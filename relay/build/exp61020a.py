import json

D = '__INSERT_TABLE__'
K = 'gpm61020'
REF = 'en.wikipedia.org/wiki/General_Purpose_Macrogenerator'

class Source(str):
    pass

def _enc_gpm(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch in '$<>,;~' or o < 32 or o == 127:
            out.append(f'$BIN,{o};')
        else:
            out.append(ch)
    return ''.join(out)

def emit_gpm(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    src = Source(_enc_gpm(pre) + f'$LIT,<<<{D}>>>;' + _enc_gpm(post))
    src.raw = raw
    return src

labels = {
    K: ['GPM', 'Strachey 1965 General Purpose Macrogenerator with DEF/VAL/UPDATE/BAR/BIN/EQ / QuickJS'],
}

wrap = {K: emit_gpm}

tests = [
    ('$DEF,WRAP,<[~1:~2]>;$WRAP,A,B; $WRAP,1,2;', '[A:B] [1:2]'),
    ('$DEF,N,5;$UPDATE,N,$SUC,$VAL,N;;;N=$VAL,N; SUM=$BAR,+,$VAL,N;,4;', 'N=6 SUM=10'),
    ('$DEF,FACT,<$EQ,~1,0,1,<$BAR,*,~1,$FACT,$BAR,-,~1,1;;;>;>;$FACT,5;', '120'),
    ('$DEF,OPEN,<$BIN,60;>;$OPEN;tag$BIN,62;', '<tag>'),
]

bad = {
    K: [
        '$UNDEF;',
        '$VAL,MISSING;',
        '$DEF,A,<unterminated;',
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
