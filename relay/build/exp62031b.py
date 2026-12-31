import json

D = '__INSERT_TABLE__'
K = 'paralation62031'
REF = 'en.wikipedia.org/wiki/Paralation_Lisp'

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
    return [f'(princ "{_esc(s[i:i + 65536])}")' for i in range(0, len(s), 65536)]

def emit_paralation(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    forms = _emit_chunks(pre) + [f'(emitraw <<<{D}>>>)'] + _emit_chunks(post)
    src = Source(' '.join(forms) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['Paralation', 'Sabot 1988 Paralation Lisp data-parallel model with make-paralation, elwise, match and move (<-) / QuickJS'],
}

wrap = {K: emit_paralation}

tests = [
    (
        '(setq p (make-paralation 4))\n'
        '(setq sq (elwise (p) (* p p)))\n'
        '(print sq)\n',
        '#F(0 1 4 9)\n',
    ),
    (
        '(setq src (make-paralation 4))\n'
        '(setq vals (elwise (src) (* (+ src 1) 10)))\n'
        '(setq key (elwise (src) (mod src 2)))\n'
        '(setq dst (make-paralation 2))\n'
        '(setq out (<- dst vals (match dst key) +))\n'
        '(print out)\n',
        '#F(40 60)\n',
    ),
    (
        '(setq s (make-paralation 1))\n'
        '(setq a (make-paralation 5))\n'
        '(setq f (elwise (a) (+ a 1)))\n'
        '(print (elt (<- s f (match s (elwise (a) 0)) +) 0))\n',
        '15\n',
    ),
]

bad = {
    K: [
        '(make-paralation -1)',
        '(elwise (missing) missing)',
        '(+ 1 2',
    ]
}

def register(reg):
    reg(K, 'qjs', ['--std', '--script', f'/tools/exp62031a_{K}.js'], tests, REF)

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
