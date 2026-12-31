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
        prog = 'start\n  display "' + body + '"\nstop\n'
    else:
        body = _esc(a) + D + _esc(b)
        prog = 'start\n  display "' + body + '";\nstop\n'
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
    'djprocode61029': ['DJPROCODE', 'Debojit Das English-like structured language / CPython WASI']
}

wrap = {'djprocode61029': emit}

bad = {
    'djprocode61029': 'start\n  display missing_var\nstop\n'
}

_tests = [
    (
        'start\n  set score to 10\n  if score > 5\n    display "Score=" + score\n  else\n    display "Low"\n  end\nstop\n',
        'Score=10\n',
    ),
    (
        'start\n  set sum to 0\n  set i to 1\n  repeat 4 times\n    set sum to sum + i\n    set i to i + 1\n  end\n  display sum\nstop\n',
        '10\n',
    ),
    (
        'function fact(n)\n  if n <= 1\n    return 1\n  end\n  return n * fact(n - 1)\nend\nstart\n  display fact(5)\nstop\n',
        '120\n',
    ),
    (
        'start\n  set x to 6\n  while x > 4\n    display x;\n    set x to x - 1\n  end\nstop\n',
        '65',
    ),
]

def register(reg):
    reg('djprocode61029', 'python', ['-B', '/tools/exp61029e.py', 'djprocode61029'], _tests, 'djprocode.in')
