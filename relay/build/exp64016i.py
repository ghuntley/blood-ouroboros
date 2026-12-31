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

def _escape_arret_str(s):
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
    args = []
    for i in range(0, len(left), 8192):
        args.append('"' + _escape_arret_str(left[i:i+8192]) + '"')
    args.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        args.append('"' + _escape_arret_str(right[i:i+8192]) + '"')
    prog = '(import [stdlib base])\n(defn! main! ()\n  (print! ' + ' '.join(args) + '))\n'
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'arret64016': ['arret', 'etaoins Arret statically-typed functional Lisp (import, defn/defn!, let, fn, -> types, println!) / QuickJS WASI'],
}

wrap = {'arret64016': emit}

tests = {
    'arret64016': [
        (
            '(import [stdlib base])\n(defn fact ([n Int]) -> Int\n  (if (<= n 1) 1 (* n (fact (- n 1)))))\n(defn! main! ()\n  (println! (fact 6)))\n',
            '720\n',
        ),
        (
            '(import [stdlib base])\n(defn! main! ()\n  (let ([xs (list 1 2 3 4)]\n        [sq (map (fn (x) (* x x)) xs)])\n    (print! (fold + 0 sq))))\n',
            '30',
        ),
        (
            '(import [stdlib base])\n(defn classify ([n Int]) -> Str\n  (cond [(< n 0) "neg"] [(= n 0) "zero"] [:else "pos"]))\n(defn! main! ()\n  (print! (str (classify -3) ":" (classify 5))))\n',
            'neg:pos',
        ),
    ],
}

bad = {
    'arret64016': '(import [stdlib base])\n(defn! main! () (println! undefined_symbol))\n',
}

def register(reg):
    reg(
        'arret64016',
        'qjs',
        ['--std', '--script', '/tools/exp64016i_arret64016.js'],
        tests['arret64016'],
        'pldb.io/concepts/arret.html',
    )
