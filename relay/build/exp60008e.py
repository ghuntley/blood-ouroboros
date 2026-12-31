# SPDX-License-Identifier: 0BSD
import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o == 0:
            out.append('\\0')
        elif 32 <= o < 127:
            out.append(ch)
        else:
            out.append('\\x%02x' % o)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = (
        '(princ "' + _esc(a) + '")\n'
        '(princ "' + D + '")\n'
        '(princ "' + _esc(b) + '")\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def _tag(a, b):
    i = 0
    while True:
        t = '__TBL%d__' % i
        if t not in a and t not in b:
            return t
        i += 1


def js_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'std.out.puts(' + json.dumps(a + tag + b) + '.split(' + json.dumps(tag) + ').join(d));\n'
    )


def py_wrap(t):
    s = str(t)
    assert s.isascii() and s.count(D) == 1
    a, b = s.split(D)
    tag = _tag(a, b)
    return (
        "d = '__INSERT_TABLE__'\n"
        'print(' + ascii(a + tag + b) + '.replace(' + ascii(tag) + ', d), end=\'\')\n'
    )


labels = {
    'littleb60008': ['Little b', 'Lisp-based modular biological modeling DSL / C17 WASI'],
}

wrap = {
    'littleb60008': emit,
}

tests = [
    (
        '(defcompartment Cytosol (:volume 2))\n'
        '(defspecies A (:location Cytosol) (:concentration 4))\n'
        '(defspecies B (:location Cytosol) (:concentration 3))\n'
        '(defspecies AB (:location Cytosol) (:concentration 0))\n'
        '(defreaction Bind (:reactants (A B)) (:products (AB)) (:rate-constant 0.5))\n'
        '(step-reaction Bind 0.5)\n'
        '(format t "V=~A R=~A AB=~A~%" (compartment-volume Cytosol) (reaction-rate Bind) (species-concentration AB))\n',
        'V=2 R=0 AB=3\n',
    ),
    (
        '(defun fact (n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n'
        '(princ (fact 5))\n',
        '120',
    ),
    (
        '(let ((x 6) (y 7)) (princ (* x y)) (terpri))\n',
        '42\n',
    ),
    (
        emit('mod\n\t"__INSERT_TABLE__"\n').replace(D, 'c3X'),
        'mod\n\t"c3X"\n',
    ),
]

bad = [
    '(princ "unterminated)\n',
    '(princ unknown-var)\n',
    '(/ 1 0)\n',
]


def register(reg):
    reg('littleb60008', 'exp60008e', [], tests, 'en.wikipedia.org/wiki/Little_b_(programming_language)')
