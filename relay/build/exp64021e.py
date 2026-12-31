import json

D = '__INSERT_TABLE__'

_ESC_MAP = {i: (r'*x%02x' % i if i < 32 or i == 127 else chr(i)) for i in range(128)}
_ESC_MAP[ord('*')] = r'**'
_ESC_MAP[ord('"')] = r'*"'
_ESC_MAP[ord('\n')] = r'*n'
_ESC_MAP[ord('\t')] = r'*t'

class Source(str):
    pass

def _esc(s):
    assert s.isascii()
    if '*' not in s and '"' not in s and '\n' not in s and '\t' not in s and s.isprintable():
        return s
    return s.translate(_ESC_MAP)

def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    body = _esc(a) + D + _esc(b)
    prog = 'main() {\n  printf("%s", "' + body + '");\n}\n'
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
    'bybc64021': ['B (ybc)', 'Ken Thompson B word-oriented language / CPython WASI']
}

wrap = {'bybc64021': emit}

bad = {
    'bybc64021': 'main() {\n  extrn missing_global;\n  putchar(missing_global);\n}\n'
}

_tests = [
    (
        'fact(n) {\n'
        '  if (n <= 1) return(1);\n'
        '  return(n * fact(n - 1));\n'
        '}\n'
        'main() {\n'
        '  printf("5!=%d*n", fact(5));\n'
        '}\n',
        '5!=120\n',
    ),
    (
        'scale 3;\n'
        'v[4] 2, 4, 6, 8;\n'
        'main() {\n'
        '  extrn scale, v;\n'
        '  auto i, acc;\n'
        '  acc = 0;\n'
        '  i = 0;\n'
        '  while (i < 4) {\n'
        '    acc =+ v[i] * scale;\n'
        '    i++;\n'
        '  }\n'
        '  printf("acc=%d*n", acc);\n'
        '}\n',
        'acc=60\n',
    ),
    (
        'main() {\n'
        '  auto a;\n'
        '  a = \'YBC!\';\n'
        '  putchar(a);\n'
        '}\n',
        'YBC!',
    ),
]

def register(reg):
    reg('bybc64021', 'python', ['-B', '/tools/exp64021e.py', 'bybc64021'], _tests, 'https://github.com/Leushenko/ybc')
