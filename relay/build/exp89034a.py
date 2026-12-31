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


def emit_pureli(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(module main)\n(define main (print! "' + _escape_c_double(left) + D + _escape_c_double(right) + '"))\n'
    return _make_source(raw, prog, 'pureli89034')


wrap = {
    'pureli89034': emit_pureli,
}


_PURELI_CTRL_1 = """\
; Factorial via letrec + do!/let!/pure
(module main)

(define main
  (do!
    [let! r5 (pure (factorial 5))]
    [let! r7 (pure (factorial 7))]
    [println! "factorial 5 is:"]
    [println! r5]
    [println! r7]))

(define factorial [n]
  (letrec ((go (lambda (n prod)
    (if (zero? n)
      prod
      (go (- n 1) (* prod n))))))
    (go n 1)))
"""

_PURELI_CTRL_2 = """\
; Unevaluated ~params, try, eval/read-str, arithmetic
(module main)

(define unless (test ~true-branch ~false-branch)
  (if test
    false-branch
    true-branch))

(define main
  (do!
    (println! (unless #t (error "not thrown") (+ 1 1)))
    (println! (unless #f (mod 29 6) (error "not thrown")))
    (println! (round (+ (/ 9.0 2.0) 1.25)))
    (println! (eval (read-str "(+ 10 (* 3 4))")))
    (println! (try (error "boom") "recovered"))))
"""

_PURELI_CTRL_3 = """\
; Intra-file module exports/require, lists, predicates
(module math-util (sum-list elem?))

(define sum-list (xs)
  (if (empty? xs)
    0
    (+ (car xs) (sum-list (cdr xs)))))

(define elem? (x xs)
  (if (empty? xs)
    #f
    (if (= x (car xs))
      #t
      (elem? x (cdr xs)))))

(module main)
(require math-util (sum-list elem?) mu)

(define main
  (do!
    (let! nums (pure (++ (list 1 2) (list 3 4 5))))
    (println! (mu/sum-list nums))
    (println! (mu/elem? 4 nums))
    (println! (mu/elem? 9 nums))
    (println! (slice nums 1 4))
    (println! (list (integer? 7) (real? 2.5) (keyword? :ok) (symbol? (quote abc)) (nil? ()) (procedure? +)))))
"""

_PURELI_CTRL_4 = """\
; String operations, escapes, print! vs println!
(module main)

(define main
  (do!
    (let! ws (pure (str->words "  pureli   lisp   lang  ")))
    (print! (to-upper (words->str ws)))
    (print! "|")
    (println! (to-lower (slice "ABCDef" 0 4)))
    (println! (lines->str (str->lines "one\\ntwo")))
    (println! (show (list 10 "hi\\t\\"q\\"" :k)))))
"""


SPECS = {
    'pureli89034': (
        'pureli',
        'Pureli functional Lisp-like language (module/require, define/~unevaluated params, let/letrec/lambda, quote/eval/read-str, list/string ops, monadic do!/let!/pure/print!/println!) / CPython WASI',
        'https://github.com/soupi/pureli',
        [
            (_PURELI_CTRL_1, 'factorial 5 is:\n120\n5040\n'),
            (_PURELI_CTRL_2, '2\n5\n6\n22\nrecovered\n'),
            (_PURELI_CTRL_3, '15\n#t\n#f\n(2 3 4)\n(#t #t #t #t #t #t)\n'),
            (_PURELI_CTRL_4, 'PURELI LISP LANG|abcd\none\ntwo\n(10 "hi\\t\\"q\\"" :k)\n'),
        ],
        [
            '(define x 10)\n',
            '(module main)\n(define x 10)\n',
            '(module main)\n(define main (println! (error "boom")))\n',
            '(module main)\n(define main 42)\n',
            '(module main]\n(define main (println! "x"))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp89034a.py', k], tests, ref)
