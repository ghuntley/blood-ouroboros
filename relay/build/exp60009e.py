import json

D = '__INSERT_TABLE__'
K = 'tranquil60009'
REF = 'pldb.io/concepts/tranquil.html'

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
        parts.append('WRITE("' + _esc(s[i:i + 65536]) + '");')
    return parts

def emit_tranquil(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    pre, post = raw.split(D)
    stmts = _emit_chunks(pre) + [f'WRITE(<<<{D}>>>);'] + _emit_chunks(post)
    src = Source('BEGIN ' + ' '.join(stmts) + ' END;\n')
    src.raw = raw
    return src

labels = {
    K: ['TRANQUIL', 'Abel & Kuck 1969 ILLIAC IV SIMD array-parallel language with sets and FOR ALL masking / C17 WASI'],
}

wrap = {K: emit_tranquil}

tests = [
    (
        'BEGIN\n'
        '  INTEGER ARRAY A[1:6];\n'
        '  SET S;\n'
        '  INTEGER I, SUM;\n'
        '  FOR ALL I IN [1:6] DO A[I] := I;\n'
        '  S := {2, 4, 6};\n'
        '  FOR ALL I IN S DO A[I] := A[I] * 10;\n'
        '  SUM := 0;\n'
        '  FOR I := 1 STEP 1 UNTIL 6 DO SUM := SUM + A[I];\n'
        '  PRINT(SUM);\n'
        'END;\n',
        '129\n',
    ),
    (
        'BEGIN\n'
        '  INTEGER ARRAY M[1:3, 1:3];\n'
        '  INTEGER I, J, TR;\n'
        '  FOR ALL I IN [1:3], J IN [1:3] DO M[I, J] := 0;\n'
        '  FOR ALL I IN [1:3], J IN [1:3] WITH I = J DO M[I, J] := I * 5;\n'
        '  TR := M[1, 1] + M[2, 2] + M[3, 3];\n'
        '  PRINT(TR);\n'
        'END;\n',
        '30\n',
    ),
    (
        'BEGIN\n'
        '  INTEGER ARRAY X[1:4];\n'
        '  SET A, B, U;\n'
        '  INTEGER I;\n'
        '  A := {1, 2};\n'
        '  B := {2, 4};\n'
        '  U := A UNION B;\n'
        '  FOR ALL I IN [1:4] DO X[I] := I * 10;\n'
        '  FOR ALL I IN [1:3] DO X[I] := X[I + 1];\n'
        '  IF 4 IN U THEN PRINT(X[1] + X[2] + X[3] + X[4]);\n'
        'END;\n',
        '130\n',
    ),
]

bad = {
    K: [
        'BEGIN SET S; S := {1, 2; END;',
        'BEGIN INTEGER ARRAY A[1:2]; PRINT(A[99]); END;',
        'BEGIN X := 1; END;',
    ]
}

def register(reg):
    reg(K, 'exp60009e', [], tests, REF)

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
