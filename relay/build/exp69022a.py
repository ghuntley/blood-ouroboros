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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_magma(raw):
    left, right = raw.split(D, 1)
    parts = []
    for c in _chunk(left):
        parts.append(f'printf "%o", "{_esc_dq(c)}";\n')
    parts.append(f'printf "%o", "{D}";\n')
    for c in _chunk(right):
        parts.append(f'printf "%o", "{_esc_dq(c)}";\n')
    return _make_source(raw, ''.join(parts), 'magma69022')


def emit_txr(raw):
    left, right = raw.split(D, 1)
    parts = []
    for c in _chunk(left):
        parts.append(f'(put-string "{_esc_dq(c)}")\n')
    parts.append(f'(put-string "{D}")\n')
    for c in _chunk(right):
        parts.append(f'(put-string "{_esc_dq(c)}")\n')
    return _make_source(raw, ''.join(parts), 'txr69022')


wrap = {
    'magma69022': emit_magma,
    'txr69022': emit_txr,
}

labels = {
    'magma69022': [
        'MAGMA',
        'University of Sydney 1993 Magma computer algebra language (ZZ/QQ/GF(p), PolynomialRing, Matrix, functions, comprehensions, printf) / CPython WASI',
    ],
    'txr69022': [
        'TXR',
        'Kaz Kylheku 2009 TXR pattern-matching & TXR Lisp language (@(collect)/@(bind)/@(output), defun/let/mapcar/range/put-string) / CPython WASI',
    ],
}

SPECS = {
    'magma69022': (
        'magma.maths.usyd.edu.au',
        [
            (
                '// Polynomial ring and finite field arithmetic\n'
                'R<x> := PolynomialRing(ZZ);\n'
                'f := x^3 - 1;\n'
                'g := x^2 - 1;\n'
                'F := GF(7);\n'
                'a := F!10;\n'
                'print Gcd(f, g), Evaluate(Derivative(f), 2), (a^-1) * 2;\n',
                'x - 1 12 3\n',
            ),
            (
                'M := Matrix(ZZ, 2, 2, [2, 1, 5, 3]);\n'
                'print Determinant(M), Trace(M^2), IsPrime(97), Factorization(360);\n',
                '1 23 true [<2, 3>, <3, 2>, <5, 1>]\n',
            ),
            (
                'function fib(n)\n'
                '  if n le 1 then return n; end if;\n'
                '  return fib(n - 1) + fib(n - 2);\n'
                'end function;\n'
                'sq := [k^2 : k in [1..5] | k mod 2 eq 1];\n'
                'printf "fib=%d sum=%o\\n", fib(8), &+ sq;\n',
                'fib=21 sum=35\n',
            ),
        ],
        [
            'print undeclared_symbol;\n',
            'if true then print 1;\n',
            'print GF(7)!1 / GF(7)!0;\n',
        ],
    ),
    'txr69022': (
        'www.nongnu.org/txr/',
        [
            (
                '@(next :list ("alpha=10" "skip" "beta=32"))\n'
                '@(collect)\n'
                '@k=@v\n'
                '@(end)\n'
                '@(bind total (reduce-left + (mapcar toint v) 0))\n'
                '@(output)\n'
                'keys=@{cat-str k ","} sum=@total\n'
                '@(end)\n',
                'keys=alpha,beta sum=42\n',
            ),
            (
                '; TXR Lisp functional pipeline\n'
                '(defun sq (x) (* x x))\n'
                '(let ((nums (range 1 6)))\n'
                '  (prinl (reduce-left + (mapcar sq (keep-if (lambda (n) (= (mod n 2) 0)) nums)) 0)))\n',
                '56\n',
            ),
            (
                '(let* ((parts (split-str "red:green:blue" ":"))\n'
                '       (tbl (hash :equal-based)))\n'
                '  (inhash tbl "count" (length parts))\n'
                '  (put-line (cat-str (list (upcase-str (first parts)) (tostring (gethash tbl "count"))) "-")))\n',
                'RED-3\n',
            ),
        ],
        [
            '(+ 1 2\n',
            '(unknown-txr-fn 1 2)\n',
            '(error "txr failure")\n',
        ],
    ),
}

bad = {k: b for k, (_, _, b) in SPECS.items()}


def register(reg):
    for k, (ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp69022a.py', k], tests, ref)


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count('\n') == 1 and res.count(D) == 1
    return res
