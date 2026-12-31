D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag

def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"

def _escape_fox_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    stmts = []
    for i in range(0, len(left), 8192):
        stmts.append('print("' + _escape_fox_str(left[i:i+8192]) + '");')
    stmts.append('print("' + D + '");')
    for i in range(0, len(right), 8192):
        stmts.append('print("' + _escape_fox_str(right[i:i+8192]) + '");')
    prog = '\n'.join(stmts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'fox61014': ['fox', 'fox-lang.org statically-typed embeddable language (func, let : const, **, print) / QuickJS WASI'],
}

wrap = {'fox61014': emit}

tests = {
    'fox61014': [
        (
            'func squareArea(r : const &int) : int {\n    return 3 * r ** 2;\n}\nlet x : const int = 4;\nprint(squareArea(x));\n',
            '48',
        ),
        (
            'func fib(n : int) : int {\n    if n < 2 { return n; }\n    return fib(n - 1) + fib(n - 2);\n}\nfunc main() : void {\n    print(fib(9));\n}\n',
            '34',
        ),
        (
            'let i : int = 1;\nlet s : int = 0;\nwhile i <= 5 {\n    s = s + i;\n    i = i + 1;\n}\nprint(s);\n',
            '15',
        ),
    ],
}

bad = {
    'fox61014': 'let x : const int = 5;\nx = 6;\n',
}

def register(reg):
    reg(
        'fox61014',
        'qjs',
        ['--std', '--script', '/tools/exp61014g_fox61014.js'],
        tests['fox61014'],
        'pldb.io/concepts/fox.html',
    )
