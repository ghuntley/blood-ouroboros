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
    t = Source('result "' + body + '".\n')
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
    'fel61029': ['FEL', 'Keller 1981 Function Equation Language lazy graph reduction / CPython WASI']
}

wrap = {'fel61029': emit}

bad = {
    'fel61029': 'result missing_fn[1].\n'
}

_tests = [
    (
        'DC[m, n] = if m >= n then m else DC[m, med] + DC[med + 1, n] where med = (m + n) div 2.\nresult DC[1, 10].\n',
        '55',
    ),
    (
        'nats[n] = cons[n, nats[n + 1]].\ntake[k, xs] = if k = 0 then [] else cons[hd[xs], take[k - 1, tl[xs]]].\nresult take[4, nats[10]].\n',
        '[10, 11, 12, 13]',
    ),
    (
        'result { a = 6; b = 7; sq[x] = x * x; RESULT sq[a] + b }.\n',
        '43',
    ),
    (
        'apply_twice[f, x] = f[f[x]].\ninc[n] = n + 3.\nresult cat["v=", str[apply_twice[inc, 5]]].\n',
        'v=11',
    ),
]

def register(reg):
    reg('fel61029', 'python', ['-B', '/tools/exp61029d.py', 'fel61029'], _tests, 'foldoc.org/FEL')
