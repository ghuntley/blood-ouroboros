D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_jubalisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('jubalisp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'jubalisp85039')


wrap = {
    'jubalisp85039': emit_jubalisp,
}


# --- Positive controls & negative checks ---

_JUBALISP_CTRL_1 = """\
; Overview example from README: print, curried arithmetic, and lazy if
(print "Hello world! I'm Juba and I'm never late.")
(print (+ 1 2))
(print ((+ 1) 2))
(if
  (< 1 2)
  (print "lower")
  (print "greater"))
"""

_JUBALISP_CTRL_2 = """\
; Recursive factorial and unary lambda functions
(define dec (lambda x (- x 1)))
(print (dec 5))

(define jubafact
    (lambda n
        (if
            (<= n 1)
            n
            (* n (jubafact (dec n))))))
(print (jubafact 5))
(print (jubafact 6))
"""

_JUBALISP_CTRL_3 = """\
; Closures and partial macro application (define iffalse (if false))
(define make-inc (lambda x (+ x)))
(define inc-by-one (make-inc 1))
(define inc-by-two (make-inc 2))
(print (inc-by-one 5))
(print (inc-by-two 5))

(define iffalse (if false))
(iffalse (print "ok") (print "ko"))
"""

_JUBALISP_CTRL_4 = """\
; Higher-order function composition, short-circuit logic, and arithmetic
(define compose (lambda f g x (f (g x))))
(define double (lambda x (* 2 x)))
(define add3 (lambda x (+ x 3)))
(define h (compose double add3))
(print (h 7))
(print (and true (not (= 4 5))))
(print (/ 29 5))
(print (% 29 5))
"""


SPECS = {
    'jubalisp85039': (
        'jubalisp',
        'Jubalisp curried-unary Lisp toy language (define/lambda/closures/lazy if-and-or macros/curried builtins/print) / CPython WASI',
        'https://github.com/d33d33l4bs/jubalisp',
        [
            (_JUBALISP_CTRL_1, "Hello world! I'm Juba and I'm never late.\n3\n3\nlower\n"),
            (_JUBALISP_CTRL_2, '4\n120\n720\n'),
            (_JUBALISP_CTRL_3, '6\n7\nko\n'),
            (_JUBALISP_CTRL_4, '20\ntrue\n5\n4\n'),
        ],
        [
            '(print missing_symbol)\n',
            '(print (+ 1 2)\n',
            '(define 123 45)\n',
            '(if 42 (print "a") (print "b"))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp85039a.py', k], tests, ref)
