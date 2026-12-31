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
    prog = 'io.write("' + body + '");\n'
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
    'dao75009': ['Dao', 'Limin Fu optionally-typed scripting language (daoscript.org) / CPython WASI']
}

wrap = {'dao75009': emit}

bad = {
    'dao75009': 'io.writeln(missing_dao_symbol);\n'
}

_tests = [
    (
        'class Vec {\n'
        '  var x = 0\n'
        '  var y = 0\n'
        '  routine Vec(a = 0, b = 0) {\n'
        '    self.x = a\n'
        '    self.y = b\n'
        '  }\n'
        '  routine dot(o) => int { return self.x * o.x + self.y * o.y }\n'
        '}\n'
        'var u = Vec(3, 4)\n'
        'var v = Vec(2, 5)\n'
        'io.writef("dot=%d\\n", u.dot(v))\n',
        'dot=26\n',
    ),
    (
        'var xs = { 10, 20, 30 }\n'
        'xs.append(40)\n'
        'var acc = 0\n'
        'for (var x in xs) { acc += x }\n'
        'io.writeln("sum", acc, "len", %xs)\n',
        'sum 100 len 4\n',
    ),
    (
        'routine fact(n: int) -> int {\n'
        '  if (n <= 1) { return 1 }\n'
        '  return n * fact(n - 1)\n'
        '}\n'
        'var m = { "dao" => fact(5) }\n'
        'io.write("dao:", m["dao"])\n',
        'dao:120',
    ),
]

def register(reg):
    reg('dao75009', 'python', ['-B', '/tools/exp75009a.py', 'dao75009'], _tests, 'https://github.com/daokoder/dao')
