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


def _escape_donkey(s):
    out = []
    for c in s:
        if c == '\0':
            raise ValueError('NUL byte not supported in donkey-lisp string literal')
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\t':
            out.append('\\t')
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


def emit_nooblang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('NOOBLANG wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'oof "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'nooblang86022')


def emit_donkeylisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '(print "' + _escape_donkey(left) + D + _escape_donkey(right) + '")\n'
    return _make_source(raw, prog, 'donkeylisp86022')


wrap = {
    'nooblang86022': emit_nooblang,
    'donkeylisp86022': emit_donkeylisp,
}


# --- Positive controls ---

_NOOBLANG_CTRL_1 = """\
// Variables, arithmetic, right-associative pow, and string concatenation
x be 2 pow 3 pow 2
y be -4 add x mul 2
z be num "42" sub 2
oof "x=" add x add ",y=" add y add ",z=" add z
"""

_NOOBLANG_CTRL_2 = """\
// eef/elz/lol conditionals, comparisons, and boolean negation
n be 15
eef n mor 10
    oof 'gt10'
elz
    oof 'le10'
lol
c1 be 10 laq 10
c2 be 3 nq 4
eef not true eq false
    oof str true add ":" add c1 add ":" add c2
lol
"""

_NOOBLANG_CTRL_3 = """\
// for [var in] [start to] end loops and inc/dec
sum be 0
for i in 1 to 6
    sum be sum add i
lol
cnt be 0
for 4
    inc cnt
lol
dec cnt
oof sum add ":" add cnt
"""

_NOOBLANG_CTRL_4 = """\
// wow loop computing Fibonacci numbers
a be 0
b be 1
k be 0
wow k las 8
    tmp be a add b
    a be b
    b be tmp
    inc k
lol
oof "fib8=" add a
"""

_DONKEY_CTRL_1 = """\
; Recursive Fibonacci and string repeat
(define fib (-> n
    (if (<= n 1) n
        (+ (fib (- n 1)) (fib (- n 2))))))
(define repeat (-> src n
    (if (= 0 n) ""
        (append (repeat src (- n 1)) src))))
(print (fib 9) ":" (repeat "ok" 3) "\\n")
"""

_DONKEY_CTRL_2 = """\
; Dynamic scoping and locals
(define x 3)
(define f1 (-> x))
(define f2 (-> x (f1)))
(define first-plus-last (-> nums
    (locals
        start (head nums)
        end (last nums))
    (+ start end)))
(print (f1) "," (f2 42) "," (first-plus-last (list 3 1 2 6)) "\\n")
"""

_DONKEY_CTRL_3 = """\
; Higher-order list/string library functions and deep equality
(define sq (range 0 5 (-> x (* x x))))
(define evens (filter (-> n (= (% n 2) 0)) sq))
(define clean (filter (-> c (not (= c "m"))) "lorem ipsum"))
(define total (reduce (-> acc v (+ acc v)) evens 0))
(print sq " | " clean " | " total " | " (equal? (list 1 (list 2 3)) (list 1 (list 2 3))) "\\n")
"""

_DONKEY_CTRL_4 = """\
; Short-circuit boolean ops, type predicates, and mixed comparisons
(define a (and 1 2 3))
(define b (or 0 0 7 9))
(define c (not (none)))
(print a ":" b ":" c ":" (int? 5) (str? "s") (none? (none)) (list? (list)) (function? (-> x x)) ":" (< 1 "foo") (find "foobar" "o") "\\n")
"""


SPECS = {
    'nooblang86022': (
        'NOOBLANG',
        'NOOBLANG symbol-averse imperative esolang (be, oof, noob, eef/elz/lol, for..in..to, wow, inc/dec, add/sub/mul/div/pow, eq/nq/las/mor/laq/moq/not, num/str) / CPython WASI',
        'https://github.com/Arkadyax/NOOBLANG',
        [
            (_NOOBLANG_CTRL_1, 'x=512,y=1020,z=40\n'),
            (_NOOBLANG_CTRL_2, 'gt10\ntrue:true:true\n'),
            (_NOOBLANG_CTRL_3, '15:3\n'),
            (_NOOBLANG_CTRL_4, 'fib8=21\n'),
        ],
        [
            'oof missing_var\n',
            'oof 10 div 0\n',
            'eef true\n    oof 1\n',
        ],
    ),
    'donkeylisp86022': (
        'donkey-lisp',
        'donkey-lisp dynamically-scoped Lisp-like language (define, ->/locals, if/and/or/not, =/</>/<=/>=, +-*/%, head/tail/last/init/empty?/cons/append, variadic print, stdlib) / CPython WASI',
        'https://github.com/charbugs/donkey-lisp',
        [
            (_DONKEY_CTRL_1, '34:okokok\n'),
            (_DONKEY_CTRL_2, '3,42,9\n'),
            (_DONKEY_CTRL_3, '(0, 1, 4, 9, 16) | lore ipsu | 20 | 1\n'),
            (_DONKEY_CTRL_4, '3:7:1:11111:01\n'),
        ],
        [
            '(print unknown_sym)\n',
            '(print (/ 10 0))\n',
            '(print "bad\\q")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86022a.py', k], tests, ref)
