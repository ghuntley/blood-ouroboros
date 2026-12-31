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
    prog = 'class Program {\n    static void Main() {\n        Console.Write("' + body + '");\n    }\n}\n'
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
    'ecsharp64021': ['ecsharp', 'Enhanced C# (EC# / LeMP lexical macros, tuples, match) / CPython WASI']
}

wrap = {'ecsharp64021': emit}

bad = {
    'ecsharp64021': 'class Program {\n    static void Main() {\n        Console.WriteLine(undeclared_var);\n    }\n}\n'
}

_tests = [
    (
        'define sq($x) => (($x) * ($x));\n'
        'class Program {\n'
        '    static void Main() {\n'
        '        var (a, b) = (3, 4);\n'
        '        Console.WriteLine("sum=" + (sq(a) + sq(b)));\n'
        '    }\n'
        '}\n',
        'sum=25\n',
    ),
    (
        'class Program {\n'
        '    static void Main() {\n'
        '        for (int i = 0; i < 3; i++) {\n'
        '            match (i) {\n'
        '                case 0: Console.Write("z"); break;\n'
        '                case 1: Console.Write("o"); break;\n'
        '                default: Console.Write("n"); break;\n'
        '            }\n'
        '        }\n'
        '        Console.WriteLine();\n'
        '    }\n'
        '}\n',
        'zon\n',
    ),
    (
        'static string tag() { return "ec#"; }\n'
        'static void Main() {\n'
        '    Console.Write(tag() + ":" + tag().Length);\n'
        '}\n',
        'ec#:3',
    ),
]

def register(reg):
    reg('ecsharp64021', 'python', ['-B', '/tools/exp64021l.py', 'ecsharp64021'], _tests, 'https://github.com/qwertie/ecsharp')
