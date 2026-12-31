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
    t = Source('(?- (write "' + body + '"))\n')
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
    'uranus63012': ['Uranus', 'Nakashima ETL Lisp-syntax Prolog with multiple worlds and term descriptions / CPython WASI']
}

wrap = {'uranus63012': emit}

bad = {
    'uranus63012': '(?- (undefined_goal 1))\n'
}

_tests = [
    (
        '(assert (parent alice bob))\n(assert (parent bob carol))\n(assert (grand *X *Z) (parent *X *Y) (parent *Y *Z))\n(?- (grand alice *W) (writeln *W))\n',
        'carol\n',
    ),
    (
        '(assert (color sky blue))\n(world night base)\n(in-world night (assert (color sky black)))\n(?- (color sky *A) (with-world night (color sky *B)) (writeln *A "," *B))\n',
        'blue,black\n',
    ),
    (
        '(assert (father alice bob))\n(assert (age bob 42))\n(?- (write [age [father alice]]))\n',
        '42',
    ),
    (
        '(assert (fact 0 1))\n(assert (fact *N *R) (> *N 0) (is *N1 (- *N 1)) (fact *N1 *R1) (is *R (* *N *R1)))\n(?- (fact 5 *Ans) (writeln *Ans))\n',
        '120\n',
    ),
]

def register(reg):
    reg('uranus63012', 'python', ['-B', '/tools/exp63012d.py', 'uranus63012'], _tests, 'foldoc.org/Uranus')
