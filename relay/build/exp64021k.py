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
    prog = 'io.write("' + body + '")\n'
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
    'cosmos64021': ['Cosmos', 'Functional-logic relational programming language / CPython WASI']
}

wrap = {'cosmos64021': emit}

bad = {
    'cosmos64021': 'io.writeln(missing_cosmos_sym)\n'
}

_tests = [
    (
        'rel pick(x) {\n'
        '  x = 2 or x = 7\n'
        '}\n'
        'rel dbl(x) = x * 2\n'
        'pick(n)\n'
        'n > 5\n'
        'io.writeln(dbl(n))\n',
        '14\n',
    ),
    (
        'l = [1, 2, 3]\n'
        'l2 = list.push(l, 55)\n'
        'io.writeln(list.join(l2, "-"))\n',
        '1-2-3-55\n',
    ),
    (
        'rel pair_sum(a, b, s) {\n'
        '  s = a + b\n'
        '}\n'
        'pair_sum(19, 23, total)\n'
        'io.write("sum=" + total)\n',
        'sum=42',
    ),
]

def register(reg):
    reg('cosmos64021', 'python', ['-B', '/tools/exp64021k.py', 'cosmos64021'], _tests, 'https://github.com/mcsoto/cosmos')
