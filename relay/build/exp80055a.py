D = '__INSERT_TABLE__'
K = 'kas80055'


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


def emit_kas(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('w("' + _esc_dq(ch) + '").\n')
    parts.append('w("' + D + '").\n')
    for ch in _chunk(right):
        parts.append('w("' + _esc_dq(ch) + '").\n')
    return _make_source(raw, ''.join(parts), K)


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
    assert res.count(D) == 1
    return res


labels = {
    K: [
        'Kas',
        'Minimalist imperative Turing-complete language (va, >>/<< while, br(), r(), w(), & || ! + - * / ==) / CPython WASI',
    ],
}

wrap = {K: emit_kas}

bad = {
    K: [
        'va x = 1\n',
        '>> 1.\nw(1).\n',
        'br().\n',
        'w(missing_var).\n',
        'w(1 / 0).\n',
    ],
}


def register(reg):
    tests = [
        (
            '-- @input 6 7 3\n'
            'va a = r().\n'
            'va b = r().\n'
            'va op = r().\n'
            '>> op == 1.\n'
            ' w(a+b).\n'
            ' br().\n'
            '<<.\n'
            '>> op == 2.\n'
            ' w(a-b).\n'
            ' br().\n'
            '<<.\n'
            '>> op == 3.\n'
            ' w(a*b).\n'
            ' br().\n'
            '<<.\n'
            '>> op == 4.\n'
            ' w(a/b).\n'
            ' br().\n'
            '<<.\n',
            '42',
        ),
        (
            'va i = 1.\n'
            'va f = 1.\n'
            '>> i <= 5.\n'
            ' f = f * i.\n'
            ' i = i + 1.\n'
            '<<.\n'
            'w("5!=", f, "\\n").\n',
            '5!=120\n',
        ),
        (
            'va x = 3.\n'
            'va y = 0.\n'
            '>> x > 0 & !y.\n'
            ' >> x == 2 || x == 3.\n'
            '  w("OK").\n'
            '  y = 1.\n'
            '  Br().\n'
            ' <<.\n'
            ' x = x - 1.\n'
            '<<.\n'
            'w(":", x).\n',
            'OK:2',
        ),
        (
            emit_kas('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\nd\nZ',
        ),
    ]
    reg(K, 'python', ['-B', '/tools/exp80055a.py', K], tests, 'https://esolangs.org/wiki/Kas')
