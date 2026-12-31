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
    prog = 'fprintf(stdout, "' + body + '");\n'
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
    'hyphy64021': ['HyPhy', 'HyPhy Batch Language for phylogenetics and matrix scripting / CPython WASI']
}

wrap = {'hyphy64021': emit}

bad = {
    'hyphy64021': 'fprintf(stdout, missing_hbl_var);\n'
}

_tests = [
    (
        'm = {4, 1};\n'
        'total = 0;\n'
        'for (i = 0; i < Rows(m); i += 1) {\n'
        '    m[i] = (i + 1) * 10;\n'
        '    total += m[i];\n'
        '}\n'
        'fprintf(stdout, "rows=" & Rows(m) & ",sum=" & total, LF);\n',
        'rows=4,sum=100\n',
    ),
    (
        'function fact(k) {\n'
        '    if (k <= 1) { return 1; }\n'
        '    return k * fact(k - 1);\n'
        '}\n'
        'fprintf(stdout, "fact=" & fact(6) & LF);\n',
        'fact=720\n',
    ),
    (
        'tbl = {};\n'
        'tbl["alpha"] = "A";\n'
        'tbl["beta"] = "B";\n'
        'fprintf(stdout, tbl["alpha"] & ":" & tbl["beta"] & ":" & Abs(tbl));\n',
        'A:B:2',
    ),
]

def register(reg):
    reg('hyphy64021', 'python', ['-B', '/tools/exp64021g.py', 'hyphy64021'], _tests, 'https://github.com/veg/hyphy')
