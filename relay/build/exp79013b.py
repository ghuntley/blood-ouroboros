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


def _escape_gosch_str(s):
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
        elif o == 0:
            out.append('\\0')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'(display "{_escape_gosch_str(left)}{D}{_escape_gosch_str(right)}")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'gosch79013': [
        'gosch',
        'Minimal tail-recursive Scheme in Go (define, lambda, let/let*, cond, do, quasiquote/eval, display) / QuickJS WASI',
    ],
}

wrap = {'gosch79013': emit}

tests = {
    'gosch79013': [
        (
            ';; Lexical closure and tail-recursive loop\n'
            '(define (sum-to n acc)\n'
            '  (if (= n 0) acc (sum-to (- n 1) (+ acc n))))\n'
            '(display (sum-to 100 0))\n'
            '(newline)\n',
            '5050\n',
        ),
        (
            '(define (make-adder x) (lambda (y) (+ x y)))\n'
            '(define add5 (make-adder 5))\n'
            '(let* ((a (add5 10)) (b (// a 3)) (c (% a 3)))\n'
            '  (display `(,a ,b ,c ,(eval \'(+ 2 2)))))\n',
            '(15 5 0 4)',
        ),
        (
            '(define msg "scheme")\n'
            '(cond\n'
            '  ((null? \'(1)) (display "no"))\n'
            '  ((and (string? msg) (integer? 7) (float? (/ 7 2)))\n'
            '   (display (substring msg 1 4) "-" (string-length msg)))\n'
            '  (else (display "fallback")))\n',
            'che-6',
        ),
        (
            '(do ((i 0 (+ i 1)) (acc 1 (* acc 2)))\n'
            '    ((= i 5) (display acc)))\n',
            '32',
        ),
    ],
}

bad = {
    'gosch79013': '(let ((x 3)) (+ x missing_symbol))\n',
}


def register(reg):
    reg(
        'gosch79013',
        'qjs',
        ['--std', '--script', '/tools/exp79013b_gosch79013.js'],
        tests['gosch79013'],
        'github.com/twolodzko/gosch',
    )
