import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    if b.endswith('\n'):
        body = _esc(a) + D + _esc(b[:-1])
        prog = 'PROCEDURE MAIN\nWRITE "' + body + '"\nEND\n'
    else:
        body = _esc(a) + D + _esc(b)
        prog = "PROCEDURE MAIN\nWRITE (6, '$') \"" + body + '"\nEND\n'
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
    'altran60020': ['ALTRAN', 'Bell Labs symbolic rational-function and polynomial algebra / CPython WASI']
}

wrap = {'altran60020': emit}

bad = {
    'altran60020': 'PROCEDURE MAIN\nALGEBRAIC (X:5) F\nF = (X + 1) / 0\nWRITE F\nEND\n'
}

_tests = [
    (
        'PROCEDURE MAIN\nLONG ALGEBRAIC (X:10, Y:10) F\nF = EXPAND((X + 2*Y)**2)\nWRITE F\nEND\n',
        'X**2 + 4*X*Y + 4*Y**2\n',
    ),
    (
        'PROCEDURE MAIN\nALGEBRAIC (X:5) F\nF = (X**2 - 1) / (X - 1)\nWRITE F\nEND\n',
        'X + 1\n',
    ),
    (
        'PROCEDURE MAIN\nALGEBRAIC (X:5) ARRAY(0:3) T\nINTEGER I\nT(0) = 1\nT(1) = X\nDO I = 2, 3\nT(I) = 2*X*T(I - 1) - T(I - 2)\nEND\nWRITE T(3)\nEND\n',
        '4*X**3 - 3*X\n',
    ),
    (
        'PROCEDURE MAIN\nALGEBRAIC (X:5) F, V\nINTEGER K\nK = 2\nF = X**3 + 2*X + 1\nV = SUBST(F, X, K)\nIF (V .GT. 10) DO\nWRITE (25) "VAL=", V\nEND\nEND\n',
        'VAL=13\n',
    ),
]

def register(reg):
    reg('altran60020', 'python', ['-B', '/tools/exp60020a.py', 'altran60020'], _tests, 'en.wikipedia.org/wiki/ALTRAN')
