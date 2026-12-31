import json

D = '__INSERT_TABLE__'
K = 'brainjuice68015'
REF = 'esolangs.org/wiki/BrainJuice'

class Source(str):
    pass

def _emit_str(s):
    parts = s.split('"')
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append(f'"{p}"')
        if idx < len(parts) - 1:
            out.append(';".')
    return ''.join(out)

def emit_brainjuice(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    code = _emit_str(pre) + f'"{D}"' + _emit_str(post)
    src = Source(code)
    src.raw = raw
    return src

labels = {
    K: ['BrainJuice', 'Turing-complete cell language with :num:, * / ^ % ~ math, ; immediate, $ @ & { } _ | memory, ( ) if, # ` \\ self-exec, and "..." strings / QuickJS'],
}

wrap = {K: emit_brainjuice}

tests = [
    (
        '"Fact=">:1:>:5:[<*>-]<.',
        'Fact=x',
    ),
    (
        ':6:>:7:<*.>:2:>:66:<_.',
        '*B',
    ),
    (
        ':5:(>:72:.>:43:`0+:101:.>:43:`>:119:+.$>:42:.)',
        'Hex*',
    ),
]

bad = {
    K: [
        '"unterminated',
        ':10:>:0:</',
        '[unclosed',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp68015a_{K}.js'], tests, REF)

def js_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"const d = '{D}';\nstd.out.puts({body}.split({json.dumps(mark)}).join(d));\n"

def py_wrap(t):
    assert t.count(D) == 1
    left, right = t.split(D)
    mark = '__TABLE_SLOT__'
    while mark in left or mark in right:
        mark = '_' + mark + '_'
    body = json.dumps(left + mark + right)
    return f"d = '{D}'\nprint({body}.replace({json.dumps(mark)}, d), end='')\n"
