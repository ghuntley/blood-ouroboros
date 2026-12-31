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
    prog = '() = fputs("' + body + '", stdout);\n'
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
    'slang64021': ['S-Lang', 'John E. Davis stack/array scripting language / CPython WASI']
}

wrap = {'slang64021': emit}

bad = {
    'slang64021': '() = printf("%s", undeclared_sym);\n'
}

_tests = [
    (
        'define sq(x) { return x * x; }\n'
        'variable xs = [1:4];\n'
        'variable ys = array_map(Integer_Type, &sq, xs);\n'
        '() = printf("sum=%d\\n", sum(ys));\n',
        'sum=30\n',
    ),
    (
        'variable acc = "";\n'
        'variable item;\n'
        'foreach item (["SL", "ang"]) {\n'
        '   acc = strcat(acc, item);\n'
        '}\n'
        'message(sprintf("%s:%d", acc, strlen(acc)));\n',
        'SLang:5\n',
    ),
    (
        'variable k = 65;\n'
        'loop (3) {\n'
        '   () = fputs(char(k), stdout);\n'
        '   k++;\n'
        '}\n',
        'ABC',
    ),
]

def register(reg):
    reg('slang64021', 'python', ['-B', '/tools/exp64021c.py', 'slang64021'], _tests, 'https://en.wikipedia.org/wiki/S-Lang')
