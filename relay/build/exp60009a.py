import json

D = '__INSERT_TABLE__'
K = 'pl36060009'
REF = 'en.wikipedia.org/wiki/PL360'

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
        parts.append('SOUT("' + _esc(s[i:i + 65536]) + '");')
    return parts

def emit_pl360(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'SOUT(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('BEGIN ' + ' '.join(stmts) + ' END.\n')
    src.raw = raw
    return src

labels = {
    K: ['PL360', 'Wirth 1968 IBM S/360 structured assembly with registers and left-to-right evaluation / C17 WASI'],
}

wrap = {K: emit_pl360}

tests = [
    ('BEGIN R1 := 2 + 3 * 4; WRITE(R1); END.', '20\n'),
    (
        'BEGIN INTEGER ARRAY 4 A; INTEGER SUM; '
        'PROCEDURE FILL(R14); BEGIN FOR R1 := 0 STEP 1 UNTIL 3 DO A(R1) := R1 + 1 * 2; END; '
        'FILL; SUM := 0; FOR R1 := 0 STEP 1 UNTIL 3 DO SUM := SUM + A(R1); WRITE(SUM); END.',
        '20\n',
    ),
    (
        'BEGIN BYTE C; INTEGER I; C := 65; I := 0; '
        'WHILE I < 3 DO BEGIN IF I = 1 THEN COUT(C + 1) ELSE COUT(C); I := I + 1; END; END.',
        'ABA',
    ),
    ('BEGIN INTEGER REGISTER N SYN R2; N := 5 SHLL 2 + 1; WRITE(N); END.', '21\n'),
]
# Ensure distinct outputs across all controls
tests[1] = (
    'BEGIN INTEGER ARRAY 4 A; INTEGER SUM; '
    'PROCEDURE FILL(R14); BEGIN FOR R1 := 0 STEP 1 UNTIL 3 DO A(R1) := R1 + 1 * 3; END; '
    'FILL; SUM := 0; FOR R1 := 0 STEP 1 UNTIL 3 DO SUM := SUM + A(R1); WRITE(SUM); END.',
    '30\n',
)

bad = {
    K: [
        'BEGIN R1 := ; END.',
        'BEGIN R1 := 1; END',
        'BEGIN UNKNOWN := 1; END.',
    ]
}

def register(reg):
    reg(K, 'exp60009a', [], tests, REF)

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
