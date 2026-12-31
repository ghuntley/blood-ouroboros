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
    t = Source('"' + body + '"\n')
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
    'slack63012': ['SLACK', 'Stevan Apter 2006 lazy combinator K array language / CPython WASI']
}

wrap = {'slack63012': emit}

bad = {
    'slack63012': 'undefined_sym 1 2\n'
}

_tests = [
    (
        'gcd a b is if b=0 then a else gcd b (a!b)\ngcd 48 18\n',
        '6',
    ),
    (
        'nats n is n:(nats (n+1))\n4#(nats 10)\n',
        '10 11 12 13',
    ),
    (
        'add x y is x+y\ninc is add 1\n+/((inc 0):[2;3;4])\n',
        '10',
    ),
    (
        '+\\!5\n',
        '0 1 3 6 10',
    ),
]

def register(reg):
    reg('slack63012', 'python', ['-B', '/tools/exp63012b.py', 'slack63012'], _tests, 'nsl.com/k/slack/slack.htm')
