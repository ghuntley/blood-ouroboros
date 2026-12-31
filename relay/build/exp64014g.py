import json

D = '__INSERT_TABLE__'
K = 'newlisp64014'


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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_newlisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunks(left):
        parts.append(f'(print "{_esc(ch)}")\n')
    parts.append(f'(print "{D}")\n')
    for ch in _chunks(right):
        parts.append(f'(print "{_esc(ch)}")\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['NewLisp', 'newLISP scripting dialect with ORO memory, flat let/letn, implicit indexing, and contexts / QuickJS'],
}

wrap = {K: emit_newlisp}

bad = {
    K: [
        '(print "unclosed"\n',
        '(+ 1 unknownSym)\n',
        '(/ 10 0)\n',
    ]
}


def register(reg):
    tests = [
        (
            '(define (fibonacci n)\n'
            '  (let (L \'(0 1))\n'
            '    (dotimes (i n)\n'
            '      (setq L (list (L 1) (apply + L))))\n'
            '    (L 1)))\n'
            '(println (fibonacci 10))\n',
            '89\n',
        ),
        (
            '(for (i 1 4)\n'
            '  (for (j 1 i)\n'
            '    (print "*"))\n'
            '  (print "\\n"))\n',
            '*\n**\n***\n****\n',
        ),
        (
            '(letn (xs \'(2 3 5 7) sq (map (fn (x) (* x x)) xs))\n'
            '  (print (apply + sq) ":" (first xs) ":" (last xs)))\n',
            '87:2:7',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014g_newlisp.js'], tests, 'https://pldb.io/concepts/newlisp.html')
