import json

D = '__INSERT_TABLE__'
K = 'ocl62031'
REF = 'pldb.io/concepts/operational-control-language.html'

class Source(str):
    pass

def _esc_sq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == "'":
            out.append("\\'")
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
    return [f"// PRINT '{_esc_sq(s[i:i + 65536])}'" for i in range(0, len(s), 65536)]

def emit_ocl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    lines = _emit_chunks(pre) + [f'// PRINTRAW <<<{D}>>>'] + _emit_chunks(post)
    src = Source('\n'.join(lines) + '\n')
    src.raw = raw
    return src

labels = {
    K: ['Operational Control Language', 'IBM System/34 and System/36 OCL procedure language with // TAG, // IF, // IFF, // EVALUATE / QuickJS'],
}

wrap = {K: emit_ocl}

tests = [
    (
        '// LOCAL ?N? = 1\n'
        '// LOCAL ?SUM? = 0\n'
        '// TAG LOOP\n'
        '// IF ?N? > 4 GOTO DONE\n'
        '// EVALUATE ?SUM? = ?SUM? + ?N?\n'
        '// EVALUATE ?N? = ?N? + 1\n'
        '// GOTO LOOP\n'
        '// TAG DONE\n'
        "// PRINT 'SUM=?SUM?'\n",
        'SUM=10',
    ),
    (
        '// LOAD BILLING\n'
        "// IFF ACTIVE-'PAYROLL,LEDGER' GOTO OKAY\n"
        '// CANCEL\n'
        '// TAG OKAY\n'
        "// PRINT 'CLEAR'\n",
        'CLEAR',
    ),
    (
        "// EVALUATE ?PARM5? = 'LAZCPK'\n"
        "// IF ?PARM5? = 'LAZCPK' GOTO MATCH\n"
        "// PRINT 'MISS'\n"
        '// GOTO END\n'
        '// TAG MATCH\n'
        "// PRINT 'HIT:?PARM5?'\n"
        '// TAG END\n',
        'HIT:LAZCPK',
    ),
]

bad = {
    K: [
        'NO_SLASHES',
        '// CANCEL',
        '// GOTO MISSING',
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
