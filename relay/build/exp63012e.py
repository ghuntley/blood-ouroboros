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
    t = Source('LET start() BE {\n  writes("' + body + '")\n}\n')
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
    'vspl63012': ['VSPL', 'Martin Richards Cambridge Very Simple Programming Language / CPython WASI']
}

wrap = {'vspl63012': emit}

bad = {
    'vspl63012': 'LET start() BE {\n  writen(missing)\n}\n'
}

_tests = [
    (
        'LET start() BE {\n  FOR i = 2 TO 10 DO {\n    IF isprime(i) THEN {\n      writen(i); writes(" ")\n    }\n  }\n  newline()\n}\nLET isprime(x) = VALOF {\n  IF x < 2 THEN RESULTIS 0\n  FOR d = 2 TO x - 1 DO {\n    IF x MOD d = 0 THEN RESULTIS 0\n  }\n  RESULTIS 1\n}\n',
        '2 3 5 7 \n',
    ),
    (
        'LET fact(n) = VALOF {\n  IF n <= 1 THEN RESULTIS 1\n  RESULTIS n * fact(n - 1)\n}\nLET start() BE {\n  writen(fact(6)); newline()\n}\n',
        '720\n',
    ),
    (
        'LET start() BE {\n  LET s = 0\n  LET i = 1\n  WHILE i <= 5 DO {\n    s := s + i\n    i := i + 1\n  }\n  writes("sum="); writen(s)\n}\n',
        'sum=15',
    ),
    (
        'LET start() BE {\n  writes("VSPL"); newline()\n}\n',
        'VSPL\n',
    ),
]

def register(reg):
    reg('vspl63012', 'python', ['-B', '/tools/exp63012e.py', 'vspl63012'], _tests, 'pldb.io/concepts/vspl.html')
