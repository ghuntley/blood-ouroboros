import json

D = '__INSERT_TABLE__'
K = 'lamedh81042'


class Source(str):
    pass


def _esc(s):
    if not s:
        return s
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s:
        if all(32 <= ord(c) < 127 for c in s):
            return s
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def emit_lamedh(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'(princ "{_esc(left)}{D}{_esc(right)}")\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@LAMEDH_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'let enc = "";\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const c = d.charCodeAt(i);\n'
        '  if (c === 92) enc += "\\\\\\\\";\n'
        '  else if (c === 34) enc += "\\\\\\"";\n'
        '  else if (c === 10) enc += "\\\\n";\n'
        '  else if (c === 13) enc += "\\\\r";\n'
        '  else if (c === 9) enc += "\\\\t";\n'
        '  else if (c < 32 || c >= 127) enc += "\\\\x" + c.toString(16).padStart(2, "0");\n'
        '  else {\n'
        '    let j = i + 1;\n'
        '    while (j < d.length) {\n'
        '      const cc = d.charCodeAt(j);\n'
        '      if (cc === 92 || cc === 34 || cc === 10 || cc === 13 || cc === 9 || cc < 32 || cc >= 127) break;\n'
        '      j++;\n'
        '    }\n'
        '    enc += d.slice(i, j);\n'
        '    i = j - 1;\n'
        '  }\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "def _esc(s):\n"
        "    if '\\\\' not in s and '\"' not in s and '\\n' not in s and '\\r' not in s and '\\t' not in s and all(32 <= ord(c) < 127 for c in s):\n"
        "        return s\n"
        "    out = []\n"
        "    for ch in s:\n"
        "        o = ord(ch)\n"
        "        if ch == '\\\\': out.append('\\\\\\\\')\n"
        "        elif ch == '\"': out.append('\\\\\"')\n"
        "        elif ch == '\\n': out.append('\\\\n')\n"
        "        elif ch == '\\r': out.append('\\\\r')\n"
        "        elif ch == '\\t': out.append('\\\\t')\n"
        "        elif o < 32 or o >= 127: out.append(f'\\\\x{o:02x}')\n"
        "        else: out.append(ch)\n"
        "    return ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, _esc(d)), end='')\n"
    )


labels = {
    K: ['lamedh', 'Lamedh Lisp 1.5 with defexpr fexprs, Kernel vau/$vau operatives, eval, defun-typed, defrecord, check-type, mapcar / QuickJS'],
}

wrap = {K: emit_lamedh}

bad = {
    K: [
        '(+ 1 2',
        '(defun-typed (f int64) ((x int64)) "bad")\n(f 1)\n',
        '(/ 10 0)',
    ]
}


def register(reg):
    t1 = (
        ';; Fexpr + VAU operatives\n'
        '(defexpr quote-args (args) args)\n'
        '(def inspect (vau (ops env) (list ops (eval (car ops) env))))\n'
        '(def $unless ($vau (ops env) (if (eval (car ops) env) nil (eval (car (cdr ops)) env))))\n'
        '(let ((x 10))\n'
        '  (print (quote-args (+ 1 2) "hi"))\n'
        '  (print (inspect (+ x 5)))\n'
        '  (princ ($unless nil "ran"))\n'
        '  (terpri))\n'
    )
    t2 = (
        '(defrecord Foo (n int64))\n'
        '(defun-typed (foo-n-plus-one int64) ((x Foo))\n'
        '  (let-typed ((local Foo x))\n'
        '    (+ (foo-n local) 1)))\n'
        '(defun-typed (fib int64) ((n int64))\n'
        '  (if (< n 2) n (+ (fib (- n 1)) (fib (- n 2)))))\n'
        '(princ (foo-n-plus-one (make-foo 41)))\n'
        '(princ ":")\n'
        '(princ (fib 10))\n'
        '(terpri)\n'
    )
    t3 = (
        '(print (mapcar (lambda (x) (* x x)) \'(1 2 3 4 5)))\n'
        '(defun inc (n) (+ n 1))\n'
        '(princ (check-type inc))\n'
        '(terpri)\n'
    )
    tests = [
        (t1, '((+ 1 2) "hi")\n(((+ X 5)) 15)\nran\n'),
        (t2, '42:55\n'),
        (t3, '(1 4 9 16 25)\nINC : ((N int64)) -> int64 [compiled]\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042f_lamedh.js'], tests, 'https://github.com/pnathan/lamedh')
