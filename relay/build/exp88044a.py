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


def _escape_lispc_segment(s):
    out = []
    buf = []

    def flush():
        if buf:
            out.append('  (@printf (str "%s") "' + ''.join(buf) + '")')
            buf.clear()

    for c in s:
        o = ord(c)
        if c == '\\':
            buf.append('\\\\\\\\')
        elif c == '"':
            buf.append('\\\\\\"')
        elif c == '\n':
            buf.append('\\\\n')
        elif c == '\r':
            buf.append('\\\\r')
        elif c == '\t':
            buf.append('\\\\t')
        elif o < 32 or o == 127:
            flush()
            out.append(f'  (@printf (str "%c") {o})')
        else:
            buf.append(c)
    flush()
    return out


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


def emit_lispc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    lines = ['(header stdio)', '(main']
    lines.extend(_escape_lispc_segment(left))
    lines.append('  (@printf (str "%s") "' + D + '")')
    lines.extend(_escape_lispc_segment(right))
    lines.append('  (return 0))')
    prog = '\n'.join(lines) + '\n'
    return _make_source(raw, prog, 'lispc88044')


wrap = {
    'lispc88044': emit_lispc,
}


_LISPC_CTRL_1 = """\
; Template, define, for-loop, cond, and prefix arithmetic
(header stdio)
(define !limit 5)
(template sq (x) (* x x))
(TEMPLATE Loop-N (n v maxv body)
  (block (
    (var v Integer 0)
    (var maxv Integer n)
    (for () (< v maxv) (++ v)
      body))))

(main
  (var sum int 0)
  (loop-n !limit i maxi
    (+= sum (sq i)))
  (@printf (str "sumsq=%d ") sum)
  (cond
    ((== sum 30) (@printf (str "ok\\n")))
    (t (@printf (str "fail\\n"))))
  (return 0))
"""

_LISPC_CTRL_2 = """\
; Recursive function, pointers (pt/addr/ptr), while loop, if/else
(header stdio)
(func fib int ((n int))
  (if (<= n 1)
    (return n)
    (return (+ (@fib (- n 1)) (@fib (- n 2))))))

(func add-to void (((pt acc) int) (delta int))
  (= (*acc) (+ (*acc) delta)))

(main
  (var total int 0)
  (var k int 1)
  (while (<= k 5)
    (@add-to (&total) k)
    (++ k))
  (@printf (str "fib7=%d total=%d\\n") (@fib 7) total)
  (return 0))
"""

_LISPC_CTRL_3 = """\
; Structs, enums, arrays, switch, do-while
(header stdio)
(enum mode (M-ZERO M-ONE M-TWO))
(typedef (struct point ((x int) (y int))) pt2d)

(main
  (var p pt2d (arr-decl 3 4))
  (var (arr nums 4) int)
  (var i int 0)
  (do-while (< i 4)
    (= ([]nums i) (* (+ i 1) 10))
    (++ i))
  (var tag int 0)
  (switch M-ONE
    (M-ZERO (= tag 100) t)
    (M-ONE (= tag 200) t)
    (M-TWO (= tag 300) t))
  (@printf (str "pt=(%d,%d) arr2=%d tag=%d\\n") (.> p x) (.> p y) ([]nums 2) tag)
  (return 0))
"""

_LISPC_CTRL_4 = """\
; Variadic f{}, str concatenation, char, ternary ?, and (comment ...)
(header stdio)
(comment s variadic sum and str join demo)
(f{} add-em-up int ((first int) ---)
  (var va-list args)
  (@va-start args first)
  (var sum first)
  (var cur first)
  (while (!= cur 0)
    (= cur (@va-arg args int))
    (+= sum cur))
  (return sum))

(main
  (var s int (@add-em-up 4 5 6 0))
  (var parity int (? (== (% s 2) 0) 0 1))
  (@printf (str "%s:%d:%d%c") (str a b "cDe") s parity (char \\n))
  (return 0))
"""


SPECS = {
    'lispc88044': (
        'lispc',
        'LISP/c (Lispsy) Lisp-to-C language ((header stdio), (main ...), (func/f{} ...), (var/const/vars/varlist ...), (define ...), (enum/struct/typedef ...), (if/cond/?/for/while/do-while/switch/progn/block), prefix ops, (call/@ ...), (nth/[] ...), (addr/& ...), (ptr/*/pt ...), (cast/^ ...), (template ...), (lispmacro ...), (str ...), (char ...)) / CPython WASI',
        'https://github.com/eratosthenesia/lispc',
        [
            (_LISPC_CTRL_1, 'sumsq=30 ok\n'),
            (_LISPC_CTRL_2, 'fib7=13 total=15\n'),
            (_LISPC_CTRL_3, 'pt=(3,4) arr2=30 tag=200\n'),
            (_LISPC_CTRL_4, 'a b cDe:15:1\n'),
        ],
        [
            '',
            '(header stdio) (main (@printf (str "%d") (/ 10 0)) (return 0))',
            '(header stdio) (main (@printf (str "unclosed"))',
            '(header stdio) (main (@printf "unterminated) (return 0))',
            '(header stdio) (func foo int ((x int)) (return x))',
            '(main (@printf (str "no header")) (return 0))',
            'int main() { return 0; }',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp88044a.py', k], tests, ref)
