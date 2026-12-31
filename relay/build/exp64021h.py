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
    prog = 'main: func {\n    "' + body + '" print()\n}\n'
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
    'ooc64021': ['ooc', 'Out-of-class object-oriented language (rock compiler) / CPython WASI']
}

wrap = {'ooc64021': emit}

bad = {
    'ooc64021': 'main: func {\n    missing_ooc_var toString() println()\n}\n'
}

_tests = [
    (
        'Point: class {\n'
        '    x, y: Int\n'
        '    init: func (=x, =y) {}\n'
        '    norm2: func -> Int { x * x + y * y }\n'
        '}\n'
        'main: func {\n'
        '    p := Point new(3, 4)\n'
        '    "norm2=%d" printfln(p norm2())\n'
        '}\n',
        'norm2=25\n',
    ),
    (
        'sumRange: func (n: Int) -> Int {\n'
        '    acc := 0\n'
        '    for (i in 1..n) {\n'
        '        acc += i\n'
        '    }\n'
        '    acc\n'
        '}\n'
        'main: func {\n'
        '    "sum=%d" printfln(sumRange(6))\n'
        '}\n',
        'sum=15\n',
    ),
    (
        'main: func {\n'
        '    name := "ooc"\n'
        '    name print()\n'
        '    ":" print()\n'
        '    name length() toString() print()\n'
        '}\n',
        'ooc:3',
    ),
]

def register(reg):
    reg('ooc64021', 'python', ['-B', '/tools/exp64021h.py', 'ooc64021'], _tests, 'https://github.com/ooc-lang/rock')
