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


def emit_sheepda(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('SheepDa wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = '(print "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'sheepda83019')


def emit_matrix(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Matrix Lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    return _make_source(raw, prog, 'matrixint83019')


wrap = {
    'sheepda83019': emit_sheepda,
    'matrixint83019': emit_matrix,
}


_SHEEPDA_CTRL_1 = """\
x = (\\ x y . (+ x y))
(print (x 10 20))
(print (\\ x y . (+ x y) 15 25))
p = print
(p "Hello")
"""

_SHEEPDA_CTRL_2 = """\
x = [ 1 2 3 4 5 ]
y = (range 1 6)
(print (head x))
(print (tail x))
(print (map * x y))
(print (fold - 0 [ 1 2 3 4 5 ]))
(print (reverse (filter (\\ n . (> n 2)) x)))
l = [ (* 8 8) 3 (/ 1 0) ]
(print (head l))
"""

_SHEEPDA_CTRL_3 = """\
s = (- "a1b2c1d" 1)
(print (+ s "-" 99))
(print (type s))
i = 1
acc = 0
(while (< i 5) ((\\ a b . b) (if (eq (% i 2) 0) (set acc (+ acc i)) 0) (set i (+ i 1))))
(print acc)
fact = (\\ n . (if (< n 2) 1 (* n (fact (- n 1)))))
(print (fact 5))
"""

_MATRIX_CTRL_1 = """\
for i = 1:4 print "*" * i;
"""

_MATRIX_CTRL_2 = """\
A = [[1, 2, 3],
     [4, 5, 6],
     [6, 7, 8],
     [9, 10, 11]];
B = eye(3);
C = A @ B;
print C[0];
print C[3];
print C[0][1] == C[0, 1];
"""

_MATRIX_CTRL_3 = """\
for n = 2:20 {
    p = 1;
    for d = 2:n-1 {
        nc = n;
        while (nc > 0) nc -= d;
        if (nc == 0) {
            p = 0;
            break;
        }
    }
    if (p == 1) print n;
}
"""


SPECS = {
    'sheepda83019': (
        'SheepDa',
        'SheepDa soft functional Lisp/lambda-calculus scripting language (id=expr, (\\ args . expr), lazy lists, if/set/while, soft typing, range/head/tail/reverse/filter/fold/map, print) / CPython WASI',
        'https://github.com/138paulmiller/SheepDa',
        [
            (_SHEEPDA_CTRL_1, '30\n40\nHello\n'),
            (_SHEEPDA_CTRL_2, '1\n[2 3 4 5]\n[1 4 9 16 25]\n3\n[5 4 3]\n64\n'),
            (_SHEEPDA_CTRL_3, 'ab2cd-99\nstring\n6\n120\n'),
        ],
        [
            '(print missing_var)\n',
            '(print (/ 10 0))\n',
            'x = [ 1 2 3\n',
        ],
    ),
    'matrixint83019': (
        'matrix-lang-intepreter',
        'Matrix Lang imperative matrix language (for i = a:b, while, if/else/break, =/+=/ -=, 2D matrices [[...]], eye(n), @ matmul, C[i][j]/C[i,j], string repetition, print) / CPython WASI',
        'https://github.com/pczarnik/matrix-lang-intepreter',
        [
            (_MATRIX_CTRL_1, '*\n**\n***\n****\n'),
            (_MATRIX_CTRL_2, '[1, 2, 3]\n[9, 10, 11]\nTrue\n'),
            (_MATRIX_CTRL_3, '2\n3\n5\n7\n11\n13\n17\n19\n'),
        ],
        [
            'print missing_var;\n',
            'print [[1, 2]] @ [[1, 2]];\n',
            'break;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp83019a.py', k], tests, ref)
