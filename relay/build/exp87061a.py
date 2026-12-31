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


def _escape_c_str(s):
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


def emit_grimlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('grimlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        '(defn main (fn <unit> (io/println "'
        + _escape_c_str(left)
        + D
        + _escape_c_str(right)
        + '")))\n'
    )
    return _make_source(raw, prog, 'grimlang87061')


def emit_theorylisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('theory-lisp wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(println "' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n'
    return _make_source(raw, prog, 'theorylisp87061')


wrap = {
    'grimlang87061': emit_grimlang,
    'theorylisp87061': emit_theorylisp,
}


# --- Positive controls & negative checks ---

_GRIM_CTRL_1 = """\
(defc factor 6)
(defn main (fn <unit> {
    (def base 7)
    (def prod (* base factor))
    (io/println (++ "Hello, " "Grimlang! " (ints/toString prod)))
}))
"""

_GRIM_CTRL_2 = """\
(defn classify (fn [n:int] string
    (cond
        (case (< 2 n 5) "mid")
        (case (<= n 2) "low")
        "high"
    )
))
(defn main (fn <unit> {
    (io/println (classify 1))
    (io/println (classify 3))
    (io/println (classify 9))
}))
"""

_GRIM_CTRL_3 = """\
(defn main (fn <unit> {
    (var lst = list<int>{1 2})
    (set lst = (list/append lst 3))
    (def sqs (range [x : lst] (* x x)))
    (range [s : sqs] (io/println (ints/toString s)))
    (def evens (for [i = 0 : 6 : 2] i))
    (range [e : evens] (io/println (++ "e=" (ints/toString e))))
    ()
}))
"""

_GRIM_CTRL_4 = """\
(defr point x:float y:float)
(defn printer
    (fn <unit> (io/println "unit-call"))
    (fn [msg:string] <unit> (io/println msg))
    (fn [n:int] <unit> (printer (++ "int:" (ints/toString n))))
)
(defn main (fn <unit> {
    (def p (point 1.5 2.5))
    (printer)
    (printer 42)
    ((fn [m:string] <unit> (io/println m)) "lambda-ok")
    ()
}))
"""

_THEORY_CTRL_1 = """\
; Mod-2 summation automaton over a binary tape
(include "util.tl")
(include "automata.tl")

(define mod2sum
  (automaton\\1
    (q0:R {(set! result 0)}
      ({= 0} . q0)
      ({= 1} . q1)
      ({= blank} . halt))
    (q1:R {(set! result 1)}
      ({= 0} . q1)
      ({= 1} . q0)
      ({= blank} . halt))))

(let ((result -1))
  (begin
    (mod2sum (make-tape 1 1 0 1))
    (println "Result:" result)))
(let ((result -1))
  (begin
    (mod2sum (make-tape 1 0 1 0))
    (println "Even:" result)))
"""

_THEORY_CTRL_2 = """\
; Markov chain with 2 states and infix/prefix brace stop predicate
(include "automata.tl")
(include "util.tl")

(define STEPS 20)
(define A 0)
(define B 0)
(define done? {= STEPS + A B})

(define MarkovChain
  (automaton\\0
    (qA:P {(set! A (+ A 1))}
      (done? accept)
      ({p 0.3} qA)
      ({p 0.7} qB))
    (qB:P {(set! B (+ B 1))}
      (done? reject)
      ({p 0.2} qB)
      ({p 0.8} qA))))

(let ((res (MarkovChain)))
  (begin
    (println "Total:" (+ A B))
    (println "Decision:" (get-decision res))))
"""

_THEORY_CTRL_3 = """\
; Recursive functions, lambda, cond, and list manipulation
(define (fact n)
  (if (<= n 1) 1 (* n (fact (- n 1)))))

(define (sum-list xs)
  (cond
    ((null? xs) 0)
    (else (+ (car xs) (sum-list (cdr xs))))))

(define make-adder (lambda (k) (lambda (x) (+ x k))))
(define add10 (make-adder 10))

(println "5!=" (fact 5) " sum=" (sum-list (list 3 4 5)) " add=" (add10 7))
"""

_THEORY_CTRL_4 = """\
; String append, arithmetic division, and boolean logic
(define (check x)
  (if (and (> x 0) (< x 10)) "in-range" "out"))

(println (string-append "tag:" (check 5) ":" (check 12)) " div=" (/ 42 6))
"""


SPECS = {
    'grimlang87061': (
        'grimlang',
        'Grimlang strongly-typed Lisp-syntax imperative language (defc/defr/defn/fn/<unit>/def/var/set/cond/while/range/for/list<T>/io/println) / CPython WASI',
        'https://github.com/SpectralJager/grimlang',
        [
            (_GRIM_CTRL_1, 'Hello, Grimlang! 42\n'),
            (_GRIM_CTRL_2, 'low\nmid\nhigh\n'),
            (_GRIM_CTRL_3, '1\n4\n9\ne=0\ne=2\ne=4\n'),
            (_GRIM_CTRL_4, 'unit-call\nint:42\nlambda-ok\n'),
        ],
        [
            '(defn helper (fn <unit> (io/println "no main")))\n',
            '(defn main (fn <unit> (io/println (+ 1 "bad"))))\n',
            '(defn main (fn <unit> { (def c 1) (set c = 2) () }))\n',
            '(defn main (fn <unit> (io/println undefined_sym)))\n',
            '(defn main (fn <unit> (io/println "unclosed)))\n',
        ],
    ),
    'theorylisp87061': (
        'theory-lisp',
        'Theory Lisp Scheme-like language with automaton\\1 DFA, automaton\\0 Markov chain, {...} forms, make-tape, get-decision / CPython WASI',
        'https://github.com/kocatepedogu/theory-lisp',
        [
            (_THEORY_CTRL_1, 'Result:1\nEven:0\n'),
            (_THEORY_CTRL_2, 'Total:20\nDecision:accept\n'),
            (_THEORY_CTRL_3, '5!=120 sum=12 add=17\n'),
            (_THEORY_CTRL_4, 'tag:in-range:out div=7\n'),
        ],
        [
            '(println undefined_symbol)\n',
            '(set! missing 1)\n',
            '(println (/ 10 0))\n',
            '(include "nonexistent.tl")\n',
            '(println "unclosed\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87061a.py', k], tests, ref)
