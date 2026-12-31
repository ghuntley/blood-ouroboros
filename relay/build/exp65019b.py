import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq(s):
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunks(s, step=65536):
    return [s[i:i + step] for i in range(0, len(s), step)]


def emit_asp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)

    def esc_tpl(part):
        # Preserve printable text verbatim except '<%' and NUL/control chars (<32 not \n\r\t)
        out = []
        cur = []
        i = 0
        while i < len(part):
            if part.startswith('<%', i):
                if cur:
                    out.append(''.join(cur))
                    cur = []
                out.append('<%="<%"%>')
                i += 2
                continue
            ch = part[i]
            o = ord(ch)
            if (o < 32 and ch not in '\n\r\t') or o >= 127:
                if cur:
                    out.append(''.join(cur))
                    cur = []
                out.append(f'<%=Chr({o})%>')
            else:
                cur.append(ch)
            i += 1
        if cur:
            out.append(''.join(cur))
        return ''.join(out)

    code = esc_tpl(a) + f'<%="{D}"%>' + esc_tpl(b)
    res = Source(code)
    res.raw = raw
    return res


def emit_lll(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ['(seq']
    parts.append("  (def 'cur 0)")
    for c in _chunks(a):
        parts.append(f'  (def \'cur (add cur (lit cur "{_esc_dq(c)}")))')
    parts.append(f'  (def \'cur (add cur (lit cur "{D}")))')
    for c in _chunks(b):
        parts.append(f'  (def \'cur (add cur (lit cur "{_esc_dq(c)}")))')
    parts.append('  (return 0 cur)')
    parts.append(')')
    res = Source('\n'.join(parts) + '\n')
    res.raw = raw
    return res


def emit_threelisp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ['(begin']
    for c in _chunks(a):
        parts.append(f'  (write-string "{_esc_dq(c)}")')
    parts.append(f'  (write-string "{D}")')
    for c in _chunks(b):
        parts.append(f'  (write-string "{_esc_dq(c)}")')
    parts.append(')')
    res = Source('\n'.join(parts) + '\n')
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"const d='{D}';std.out.puts("
        + json.dumps(t.replace(D, m))
        + f".split({json.dumps(m)}).join(d));"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__M__'
    while m in t:
        m = '_' + m + '_'
    return (
        f"d='{D}';print("
        + json.dumps(t.replace(D, m))
        + f".replace({json.dumps(m)},d),end='')"
    )


SPECS = {
    'asp65019': (
        'ASP',
        'Active Server Pages <% ... %> / <%= ... %> templates, VBScript loops and Response.Write / CPython WASI',
        'en.wikipedia.org/wiki/Active_Server_Pages',
        [
            ('<% Dim s, i\ns = 0\nFor i = 1 To 5\n  s = s + i\nNext %>sum=<%= s %>', 'sum=15'),
            (
                '<%\nFunction MulAdd(a, b)\n  MulAdd = a * b + 2\nEnd Function\nResponse.Write(MulAdd(5, 8))\n%>',
                '42',
            ),
            ('<% If 3 < 5 Then Response.Write UCase("asp") Else Response.Write "no" %>', 'ASP'),
            ('<% Dim w\nw = "hello"\nResponse.Write Mid(w, 2, 3) & Len(w) %>', 'ell5'),
        ],
        '<% Response.Write "unclosed',
    ),
    'lll65019': (
        'LLL',
        'Ethereum Low-level Lisp-like Language (seq, def, lit, mstore/mload, 256-bit EVM words and return) / CPython WASI',
        'lll-docs.readthedocs.io/en/latest/lll_introduction.html',
        [
            ('(return 0 (lit 0 "Hello, LLL!"))', 'Hello, LLL!'),
            (
                '(seq (mstore 0 6) (mstore 32 7) (mul (mload 0) (mload 32)))',
                '42\n',
            ),
            (
                '(seq\n'
                "  (def 'i 1)\n"
                "  (def 'sum 0)\n"
                '  (for (seq) (lt i 6) (def \'i (add i 1))\n'
                "    (def 'sum (add sum i)))\n"
                '  sum)',
                '15\n',
            ),
            (
                "(seq (def 'sq (x) (mul x x)) (sq 9))",
                '81\n',
            ),
        ],
        '(seq (panic))',
    ),
    'threelisp65019': (
        '3-LISP',
        'Brian Cantwell Smith reflective tower Lisp with lambda simple/reflect, reified env/cont and up/down / CPython WASI',
        'pldb.io/concepts/3-lisp.html',
        [
            (
                '(define fact (lambda simple (n) (if (= n 0) 1 (* n (fact (- n 1))))))\n'
                '(display (fact 6))',
                '720',
            ),
            (
                '(define my-if (lambda reflect (args env cont)\n'
                '  (cont (eval (if (eval (car args) env) (car (cdr args)) (car (cdr (cdr args)))) env))))\n'
                '(display (my-if (= 2 2) "yes" "no"))',
                'yes',
            ),
            (
                '(define abort-print (lambda reflect (args env cont)\n'
                '  (display (eval (car args) env))))\n'
                '(display (+ 10 (abort-print 42)))',
                '42',
            ),
            (
                '(define add-one (lambda reflect (args env cont)\n'
                '  (cont (+ 1 (eval (car args) env)))))\n'
                '(display (* 3 (add-one 6)))',
                '21',
            ),
        ],
        '(display unknown-sym)',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
wrap = {
    'asp65019': emit_asp,
    'lll65019': emit_lll,
    'threelisp65019': emit_threelisp,
}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp65019b.py', k], tests, ref)
