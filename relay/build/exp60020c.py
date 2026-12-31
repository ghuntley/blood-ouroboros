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
    body = _esc(a) + D + _esc(b)
    t = Source('PROC Main() IS\n  PRINT("' + body + '")\nEND;\n')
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
    'juno60020': ['Juno', 'Greg Nelson 1985 constraint-based guarded-command language / CPython WASI']
}

wrap = {'juno60020': emit}

bad = {
    'juno60020': 'PROC Main() IS\n  VAR x := 1 IN x = 1 AND x = 2 -> PRINT(x) END\nEND;\n'
}

_tests = [
    (
        'PROC Main() IS\n  VAR x := 1, y := 1 IN\n    x + y = 10 AND x - y = 4 -> PRINT(x, ",", y)\n  END\nEND;\n',
        '7,3',
    ),
    (
        'PROC Main() IS\n  VAR p := (1, 1) IN\n    HOR((0, 0), p) AND Dist((0, 0), p) = 5 -> PRINT(p.x, ",", p.y)\n  END\nEND;\n',
        '5,0',
    ),
    (
        'PRED Radius5(p) IS\n  p.x * p.x + p.y * p.y = 25\nEND;\nPROC Pick(n) IS\n  IF n < 0 -> PRINT("neg")\n  [] n >= 0 -> PRINT("ok:", n)\n  FI\nEND;\nPROC Main() IS\n  VAR q := (2, 1) IN\n    VER((3, 0), q) AND Radius5(q) -> Pick(q.y)\n  END\nEND;\n',
        'ok:4',
    ),
    (
        'PROC Main() IS\n  VAR i := 1, s := 0 IN\n    DO i <= 4 -> s := s + i; i := i + 1 OD;\n    PRINT(s)\n  END\nEND;\n',
        '10',
    ),
]

def register(reg):
    reg('juno60020', 'python', ['-B', '/tools/exp60020c.py', 'juno60020'], _tests, 'pldb.io/concepts/juno.html')
