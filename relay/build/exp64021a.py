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
    prog = 'void main() {\n    stdout.puts("' + body + '");\n}\n'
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
    'vala64021': ['Vala', 'GNOME GObject C#-style OOP language / CPython WASI']
}

wrap = {'vala64021': emit}

bad = {
    'vala64021': 'void main() {\n    stdout.printf("%s", missing_sym);\n}\n'
}

_tests = [
    (
        'class Greeter {\n'
        '    private string tag;\n'
        '    public Greeter(string t) {\n'
        '        this.tag = t;\n'
        '    }\n'
        '    public string greet(string who) {\n'
        '        return @"$(this.tag):$who";\n'
        '    }\n'
        '}\n'
        'void main() {\n'
        '    var g = new Greeter("HI");\n'
        '    stdout.printf("%s\\n", g.greet("Vala"));\n'
        '}\n',
        'HI:Vala\n',
    ),
    (
        'int sum_sq(int[] nums) {\n'
        '    int total = 0;\n'
        '    foreach (var x in nums) {\n'
        '        total += x * x;\n'
        '    }\n'
        '    return total;\n'
        '}\n'
        'void main() {\n'
        '    int[] xs = {2, 3, 4};\n'
        '    stdout.printf("sum=%d,len=%d\\n", sum_sq(xs), xs.length);\n'
        '}\n',
        'sum=29,len=3\n',
    ),
    (
        'void main() {\n'
        '    var sb = new StringBuilder();\n'
        '    for (int i = 0; i < 4; i++) {\n'
        '        if (i > 0) sb.append("-");\n'
        '        sb.append("k");\n'
        '    }\n'
        '    print("%s", sb.to_string());\n'
        '}\n',
        'k-k-k-k',
    ),
]

def register(reg):
    reg('vala64021', 'python', ['-B', '/tools/exp64021a.py', 'vala64021'], _tests, 'https://wiki.gnome.org/Projects/Vala')
