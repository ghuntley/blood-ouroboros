import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'\x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('\\')] = r'\\'
_ESC_MAP[ord('"')] = r'\"'
_ESC_MAP[ord('#')] = r'\#'
_ESC_MAP[ord('\n')] = r'\n'
_ESC_MAP[ord('\r')] = r'\r'
_ESC_MAP[ord('\t')] = r'\t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '\\' not in s and '"' not in s and '#' not in s and '\n' not in s and '\r' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    prog = 'print "' + body + '"\n'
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
    'brat64021': ['Brat', 'Ruby-inspired function-first programming language / CPython WASI']
}

wrap = {'brat64021': emit}

bad = {
    'brat64021': 'p undefined_identifier\n'
}

_tests = [
    (
        'sq = { x | x * x }\n'
        'vals = [1, 2, 3, 4].map { n | sq(n) }\n'
        'p "vals=#{vals.join("-")}"\n',
        'vals=1-4-9-16\n',
    ),
    (
        'acc = 0\n'
        '5.times { i |\n'
        '  true? i % 2 == 0, { acc += i }, { acc += 1 }\n'
        '}\n'
        'p acc\n',
        '8\n',
    ),
    (
        'cfg = [lang: "Brat", ver: 1]\n'
        'print "#{cfg.lang}:#{cfg.ver}"\n',
        'Brat:1',
    ),
]

def register(reg):
    reg('brat64021', 'python', ['-B', '/tools/exp64021d.py', 'brat64021'], _tests, 'https://github.com/presidentbeef/brat')
