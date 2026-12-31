"""Builder module for Wave 770 Lane 59: OpenLisp (openlisp77059)."""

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


def _escape_lisp_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\r': out.append('\\r')
        elif o < 32 and c not in ('\n', '\t') or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = f'(write-string "{_escape_lisp_str(left)}{D}{_escape_lisp_str(right)}")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'openlisp77059': [
        'OpenLisp',
        'Christian Jullien OpenLisp (ISO/IEC 13816 ISLISP + rationals, defstruct, hash tables, format) / CPython WASI',
    ],
}

wrap = {'openlisp77059': emit}

tests = {
    'openlisp77059': [
        # 1. Recursive defun + if + format
        (
            '(defun fib (n)\n'
            '  (if (<= n 2) 1 (+ (fib (- n 1)) (fib (- n 2)))))\n'
            '(format (standard-output) "~d ~d~%" (fib 7) (fib 10))\n',
            '13 55\n',
        ),
        # 2. OpenLisp extensions: exact rationals + defstruct + let*
        (
            '(defstruct pair x y)\n'
            '(let* ((p (make-pair :x 1/3 :y 1/6))\n'
            '       (sum (+ (pair-x p) (pair-y p))))\n'
            '  (format t "~a:~a/~a~%" sum (numerator sum) (denominator sum)))\n',
            '1/2:1/2\n',
        ),
        # 3. Hash table + while loop + mapcar
        (
            '(defglobal ht (make-hash-table))\n'
            '(let ((i 0))\n'
            '  (while (< i 4)\n'
            '    (setf (gethash i ht) (* i i))\n'
            '    (setq i (1+ i))))\n'
            '(let ((xs (mapcar (lambda (k) (gethash k ht)) \'(0 1 2 3))))\n'
            '  (format t "~s~%" xs))\n',
            '(0 1 4 9)\n',
        ),
        # 4. labels + block/return-from + case
        (
            '(labels ((classify (n)\n'
            '           (block done\n'
            '             (case n\n'
            '               ((1 2) (return-from done "low"))\n'
            '               (3 "mid")\n'
            '               (t "high")))))\n'
            '  (format t "~a-~a-~a" (classify 2) (classify 3) (classify 9)))\n',
            'low-mid-high',
        ),
    ],
}

bad = {
    'openlisp77059': '(defun broken (x) (+ x undefined_symbol)\n',
}


def register(reg):
    reg(
        'openlisp77059',
        'python',
        ['-B', '/tools/exp77059a.py', 'openlisp77059'],
        tests['openlisp77059'],
        'https://pldb.io/concepts/openlisp.html',
    )
