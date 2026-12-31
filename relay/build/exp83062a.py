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


def emit_spqr(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'imprimire("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'spqr83062')


def emit_gdlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'gdlisp83062')


wrap = {
    'spqr83062': emit_spqr,
    'gdlisp83062': emit_gdlisp,
}


# --- SPQR Positive Controls ---

_SPQR_CTRL_1 = """\
# Hello world and Roman numeral si/aliud branch
imprimire("Salve mundi!\\n")
numerus a = I
numerus b = V
si b == a:
    imprimire("a aequalis b\\n")
aliud:
    imprimire("a non aequalis b\\n")
finis
"""

_SPQR_CTRL_2 = """\
// dum loop, Roman numerals, and nam for-loop
numerus acc = nullus
numerus i = I
dum i <= X:
    acc += i
    i += I
finis
imprimire("sum=" + acc + ":")

nam numerus k = nullus, k < III, k++:
    imprimire("Ave" + k + ";")
finis
imprimire("\\n")
"""

_SPQR_CTRL_3 = """\
// electio/casus switch and types (verbum, littera, booleanus, fluito)
numerus code = VII
electio code:
    casus V:
        imprimire("quinque")
    casus VII:
        imprimire("septem")
    aliud:
        imprimire("aliud")
finis

littera ch = 'S'
booleanus flag = verum
verbum tag = "ok"
imprimire(":" + ch + ":" + flag + ":" + tag + "\\n")
"""

_SPQR_CTRL_4 = """\
// Iterative Fibonacci and Euclidean GCD with Roman numerals
numerus a = nullus
numerus b = I
nam numerus n = nullus, n < VIII, n++:
    numerus nxt = a + b
    a = b
    b = nxt
finis

numerus p = LXXXIV
numerus q = XXX
dum q != nullus:
    numerus rem = p % q
    p = q
    q = rem
finis
imprimire("fib8=" + a + ",gcd=" + p + "\\n")
"""


# --- GDLisp Positive Controls ---

_GDLISP_CTRL_1 = """\
; Lambdas, recursion/iteration, and print from spec
(def double (lam [x] (+ x x)))
(if (< 1 2)
    (print "double=" (double 4) "\\n")
    (print "impossible\\n"))
"""

_GDLISP_CTRL_2 = """\
; While loop, variable update (=), and lexical do-block shadowing
(def x 0)
(def acc 0)
(while (<= x 5)
    (= acc (+ acc x))
    (= x (+ x 1)))
(def y 10)
(do
    (def y 99)
    (print "inner=" y ","))
(print "outer=" y ",acc=" acc "\\n")
"""

_GDLISP_CTRL_3 = """\
; Lists [...], tables {...}, get/set/len/append, and closures
(def items [1 2 3])
(append items 4)
(def tbl {"hello" "world" "n" (len items)})
(set tbl "sum" (+ (get items 0) (get items 3)))
(def make_adder (lam [k] (lam [v] (+ k v))))
(def add10 (make_adder 10))
(print (get tbl "hello") ":" (get tbl "n") ":" (get tbl "sum") ":" (add10 7) "\\n")
"""

_GDLISP_CTRL_4 = """\
; Fibonacci using while loop and lexical state
(def a 0)
(def b 1)
(def i 0)
(while (< i 9)
    (def nxt (+ a b))
    (= a b)
    (= b nxt)
    (= i (+ i 1)))
(print "fib9=" a "\\n")
"""


SPECS = {
    'spqr83062': (
        'SPQR',
        'Latin-based esoteric programming language (Roman numerals, numerus/verbum/littera/booleanus/fluito, imprimire, si/aliud/dum/electio/nam/finis) / CPython WASI',
        'https://github.com/leo-aa88/SPQR',
        [
            (_SPQR_CTRL_1, 'Salve mundi!\na non aequalis b\n'),
            (_SPQR_CTRL_2, 'sum=55:Ave0;Ave1;Ave2;\n'),
            (_SPQR_CTRL_3, 'septem:S:verum:ok\n'),
            (_SPQR_CTRL_4, 'fib8=21,gcd=6\n'),
        ],
        [
            'x = V\nimprimire(x)\n',
            'numerus x = X\ndum x > nullus:\n    imprimire(x)\n',
            'imprimire(X / nullus)\n',
            'imprimire("unterminated)\n',
        ],
    ),
    'gdlisp83062': (
        'gdlisp',
        'Lisp-style S-expression programming language (def/=/[...]/list/{...}/table/lam/if/while/do/print) / CPython WASI',
        'https://github.com/you-win/gdlisp',
        [
            (_GDLISP_CTRL_1, 'double=8\n'),
            (_GDLISP_CTRL_2, 'inner=99,outer=10,acc=15\n'),
            (_GDLISP_CTRL_3, 'world:4:5:17\n'),
            (_GDLISP_CTRL_4, 'fib9=34\n'),
        ],
        [
            '(= missing_var 42)\n',
            '(print (+ 1 2)\n',
            '(print (/ 10 0))\n',
            '(def bad_tbl {"k"})\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83062a.py', k], tests, ref)