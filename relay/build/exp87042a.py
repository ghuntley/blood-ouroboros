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


def _escape_outlet_str(s):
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


def emit_outlet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(display "' + _escape_outlet_str(left) + D + _escape_outlet_str(right) + '")\n'
    return _make_source(raw, prog, 'outlet87042')


wrap = {
    'outlet87042': emit_outlet,
}


# --- Positive controls & negative checks ---

_OUTLET_CTRL_1 = """\
; Variables, arithmetic, cond/else, and display
(define foo 5)
(define (bar x)
  (+ x 1))
(define (print-n n)
  (cond
   ((> n 0) (display "positive"))
   ((< n 0) (display "negative"))
   ((= n 0) (display "0"))
   (else (display "wait, what?"))))

(display (bar foo))
(display " ")
(print-n 7)
(display " ")
(print-n -3)
(display " ")
(print-n 0)
(newline)
"""

_OUTLET_CTRL_2 = """\
; Recursion (fib), let bindings, and tail-recursive named let
(define (buz x y)
  (let ((z 5))
    (+ x y z)))

(define (fib n)
  (if (= n 0)
      n
      (if (= n 1)
          1
          (+ (fib (- n 1)) (fib (- n 2))))))

(define sum-to
  (let loop ((i 1) (acc 0))
    (if (> i 10)
        acc
        (loop (+ i 1) (+ acc i)))))

(display (buz 10 20))
(display ",")
(display (fib 8))
(display ",")
(display sum-to)
(newline)
"""

_OUTLET_CTRL_3 = """\
; Maps, vectors, rest parameters, pp, and eval_outlet
(define obj {:foo 1 :bar 2}) ; maps
(define vec [1 2 3 4])       ; vectors
(define (baz one two . three)
  (pp three))

(baz "a" "b" "c" "d" "e" "f")
(pp (eval_outlet '(+ 10 20 12)))
(pp obj)
(pp vec)
"""

_OUTLET_CTRL_4 = """\
; define-macro with quasiquote, unquote, unquote-splicing, eq?, and begin
(define-macro (when cond . body)
  `(if ,cond
       (begin
         ,@body)))

(define tag 'ok)
(when (eq? tag 'ok)
  (display "macro:")
  (display "active"))
(when (eq? tag 'quit)
  (display "never"))
(newline)
"""


SPECS = {
    'outlet87042': (
        'outlet',
        'Outlet Lisp-to-JS language (define/lambda/let/named-let/if/cond/begin/define-macro/quote/quasiquote/{:k v}/[...]/display/pp/eval_outlet) / CPython WASI',
        'https://github.com/jlongster/outlet',
        [
            (_OUTLET_CTRL_1, '6 positive negative 0\n'),
            (_OUTLET_CTRL_2, '35,21,55\n'),
            (_OUTLET_CTRL_3, '("c" "d" "e" "f")\n42\n{:foo 1 :bar 2}\n[1 2 3 4]\n'),
            (_OUTLET_CTRL_4, 'macro:active\n'),
        ],
        [
            '(define x 5\n',
            '(define (me) (+ undefined_var 1))\n(me)\n',
            '(display "unterminated)\n',
            '(define (pair a b) (+ a b))\n(pair 1)\n',
            '(define bad {:one 1 :two})\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87042a.py', k], tests, ref)
