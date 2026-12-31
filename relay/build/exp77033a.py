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


def _escape_awl_dq(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif c == '\a': out.append('\\a')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit_awl(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '(print "' + _escape_awl_dq(left) + D + _escape_awl_dq(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'awl77033': [
        'awl',
        'Zaven Muradyan Awl Lisp-family language (Q-expr {}, E-expr \\, C-expr @, partial application, dicts, closures) / QuickJS WASI',
    ],
}

wrap = {'awl77033': emit_awl}

tests = {
    'awl77033': [
        (
            '; Math and partial application\n'
            '(func (mean l) (/ (sum l) (len l)))\n'
            '(define xs {1 2 3 4 5 6})\n'
            '(define square (map (fn (x) (* x x))))\n'
            '(println (mean xs))\n'
            '(println (square {1 2 3 4}))\n',
            '3.5\n{1 4 9 16}\n',
        ),
        (
            '; Merge sort from spec\n'
            '(func (merge-sort l)\n'
            '    (if (<= (len l) 1)\n'
            '        l\n'
            '        (let ((middle (// (len l) 2))\n'
            '              (left (slice l 0 middle))\n'
            '              (right (slice l middle))\n'
            '              (left-sorted (merge-sort left))\n'
            '              (right-sorted (merge-sort right)))\n'
            '            (merge left-sorted right-sorted))))\n'
            '(func (merge l r)\n'
            '    (if (nil? l)\n'
            '        r\n'
            '        (if (nil? r)\n'
            '            l\n'
            '            (let ((hl (head l))\n'
            '                  (hr (head r)))\n'
            '                (if (< hl hr)\n'
            '                    (cons hl (merge (tail l) r))\n'
            '                    (cons hr (merge l (tail r))))))))\n'
            '(println (merge-sort {54 83 1274 83 74 218 9}))\n',
            '{9 54 74 83 83 218 1274}\n',
        ),
        (
            '; E-expressions, C-expressions, and Dictionaries\n'
            '(define d [:foo 12 :bar 43])\n'
            '(println {1 2 \\(+ 2 1) @{4 5}})\n'
            '(print (dict-get (dict-set d :z 99) :z))\n',
            '{1 2 3 4 5}\n99',
        ),
    ],
}

bad = {
    'awl77033': '(println (+ 1 unknown_symbol)\n',
}


def register(reg):
    reg(
        'awl77033',
        'qjs',
        ['--std', '--script', '/tools/exp77033a_awl77033.js'],
        tests['awl77033'],
        'https://github.com/voithos/awl',
    )
