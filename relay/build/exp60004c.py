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

def _escape_ibex_str(s):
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
        parts.append('"' + _escape_ibex_str(left[i:i+8192]) + '"')
    parts.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        parts.append('"' + _escape_ibex_str(right[i:i+8192]) + '"')
    prog = '(ibex () (str-cat ' + ' '.join(parts) + '))\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'ibex60004': ['IBEX', 'Wellesley CS251 IBEX (integers, booleans, symbols, strict if, bind/let, def) / CPython WASI'],
}

wrap = {'ibex60004': emit}

tests = {
    'ibex60004': [
        (
            '(ibex () (bind x 6 (bind y 7 (* x y))))',
            '42',
        ),
        (
            '(ibex () (if (and (< 2 5) (sym=? (sym ok) \'ok)) "yes" "no"))',
            'yes',
        ),
        (
            '(ibex () (def (fib n) (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2))))) (fib 8))',
            '21',
        ),
        (
            '(ibex () (let ((a #t) (b "ib")) (if (and a (str? b)) (str-cat b "ex") "err")))',
            'ibex',
        ),
    ],
}

bad = {
    'ibex60004': '(ibex () (if 1 2 3))',
}

def register(reg):
    reg(
        'ibex60004',
        'python',
        ['-B', '/tools/exp60004c.py', 'ibex60004'],
        tests['ibex60004'],
        'cs.wellesley.edu/~cs251/spring02/ibex.pdf',
    )
