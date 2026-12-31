import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord("'")] = r"\'"
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and "'" not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    if b.endswith('\n'):
        body = _esc(a) + D + _esc(b[:-1])
        prog = "OUTPUT; ('" + body + "');\n"
    else:
        body = _esc(a) + D + _esc(b)
        prog = "OUTPUT; ('" + body + "', $);\n"
    t = Source(prog)
    t.raw = raw
    return t

def py_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"d={json.dumps(D)}\nprint({json.dumps(src)}.replace({json.dumps(m)},d),end='')\n"

def js_wrap(t):
    m = '@@TBL@@'
    while m in t:
        m = '@' + m + '@'
    src = t.replace(D, m)
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(src)}.split({json.dumps(m)}).join(d));\n"

labels = {
    'egs461029': ['EGS4', 'SLAC EGS4 / Mortran3 structured macro-Fortran simulator / CPython WASI']
}

wrap = {'egs461029': emit}

bad = {
    'egs461029': 'OUTPUT UNDECLARED; (I4);\n'
}

_tests = [
    (
        "REPLACE {$STEP(#)} WITH {INSIDE = INSIDE + (#);};\nNCASES = 4; INSIDE = 0;\nDO I = 1, NCASES [\n  IF (I * I .LE. 9) [\n    $STEP(1)\n  ]\n]\nOUTPUT INSIDE; ('COUNT=', I2);\n",
        'COUNT= 3\n',
    ),
    (
        "S = 0.0;\nDO K = 1, 4 [\n  S = S + 1.0 / FLOAT(K);\n]\nOUTPUT S; ('H4=', F6.3);\n",
        'H4= 2.083\n',
    ),
    (
        "X = 3.0; Y = 4.0; R = SQRT(X*X + Y*Y);\nOUTPUT R; (F4.1, $);\n",
        ' 5.0',
    ),
    (
        "A = 10; B = 3;\nIF (A .GT. B .AND. MOD(A, B) .EQ. 1) [\n  OUTPUT A - B; ('DIFF=', I1);\n] ELSE [\n  OUTPUT 0; (I1);\n]\n",
        'DIFF=7\n',
    ),
]

def register(reg):
    reg('egs461029', 'python', ['-B', '/tools/exp61029g.py', 'egs461029'], _tests, 'pldb.io/concepts/egs4.html')
