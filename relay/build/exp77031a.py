"""Builder module for Wave 770 Lane 31 (exp77031): Pico Scheme."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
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


def _escape_scheme_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\r':
            out.append('\\r')
        elif o < 32 and c not in ('\n', '\t'):
            out.append('\\x%02x;' % o)
        elif o == 127:
            out.append('\\x7f;')
        else:
            out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '(display "' + _escape_scheme_str(left) + D + _escape_scheme_str(right) + '")'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'picoscheme77031': [
        'Pico Scheme',
        'Purely functional minimalist Scheme (lambda, define, let, apply, if, display, newline) / CPython WASI',
    ],
}

wrap = {'picoscheme77031': emit}

tests = {
    'picoscheme77031': [
        (
            "(display '(Hello World!))\n(newline)\n",
            '(Hello World!)\n',
        ),
        (
            "(display\n"
            "  (let ((Y (lambda (phi)\n"
            "             ((lambda (f) (f f))\n"
            "              (lambda (f)\n"
            "                 (phi (lambda x (apply (f f) x))))))))\n"
            "     (let ((fact\n"
            "            (Y (lambda (fact)\n"
            "                 (lambda (n)\n"
            "                   (if (< n 2) 1\n"
            "                   (* n (fact (- n 1)))))))))\n"
            "        (fact 5))))\n",
            '120',
        ),
        (
            "(define (make-adder k)\n"
            "  (define (step x) (+ x k))\n"
            "  step)\n"
            "(define add3 (make-adder 3))\n"
            "(define (sum-list xs)\n"
            "  (if (null? xs) 0\n"
            "      (+ (car xs) (sum-list (cdr xs)))))\n"
            "(display (sum-list (map add3 (filter (lambda (n) (= (modulo n 2) 0)) '(1 2 3 4 5 6)))))\n",
            '21',
        ),
        (
            "(display\n"
            "  (let loop ((i 0) (acc \"\"))\n"
            "    (if (= i 4) acc\n"
            "        (loop (+ i 1) (string-append acc (list->string (list (integer->char (+ 65 i)))))))))\n",
            'ABCD',
        ),
    ],
}

bad = {
    'picoscheme77031': "(define x 10)\n(set! x 20)\n(display x)\n",
}


def register(reg):
    reg(
        'picoscheme77031',
        'python',
        ['-B', '/tools/exp77031a.py', 'picoscheme77031'],
        tests['picoscheme77031'],
        'https://esolangs.org/wiki/Pico_Scheme',
    )
