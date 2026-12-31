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

def _escape_gnu_dq(s):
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
    parts = []
    for i in range(0, len(left), 8192):
        parts.append('printf("%s", "' + _escape_gnu_dq(left[i:i+8192]) + '")')
    parts.append('printf("%s", "' + D + '")')
    for i in range(0, len(right), 8192):
        parts.append('printf("%s", "' + _escape_gnu_dq(right[i:i+8192]) + '")')
    prog = '\n'.join(parts) + '\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'gnuplot64016': ['Gnuplot', 'Gnuplot scripting language (functions, do for, while, if/else, array, sprintf, print) / CPython WASI'],
}

wrap = {'gnuplot64016': emit}

tests = {
    'gnuplot64016': [
        (
            'f(x) = x**2 + 2*x + 1\nsum = 0\ndo for [i=1:4] {\n  sum = sum + f(i)\n}\nprint sprintf("sum=%d", sum)\n',
            'sum=54\n',
        ),
        (
            'fact(n) = (n <= 1) ? 1 : n * fact(n - 1)\nprint "6!=", fact(6)\n',
            '6!=720\n',
        ),
        (
            'array A[3]\nA[1] = "alpha"; A[2] = "beta"; A[3] = "gamma"\nres = ""\ni = 1\nwhile (i <= 3) {\n  res = (i == 1) ? A[i] : res . ":" . A[i]\n  i = i + 1\n}\nprint res\n',
            'alpha:beta:gamma\n',
        ),
    ],
}

bad = {
    'gnuplot64016': 'print undefined_var + 1\n',
}

def register(reg):
    reg(
        'gnuplot64016',
        'python',
        ['-B', '/tools/exp64016a.py', 'gnuplot64016'],
        tests['gnuplot64016'],
        'pldb.io/concepts/gnuplot.html',
    )
