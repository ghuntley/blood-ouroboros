"""Wave 690 Lane 23 language stage (ICI)."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_dq_hex(s):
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


def emit_ici(raw):
    left, right = raw.split(D)
    calls = []
    for ch in _chunk(left):
        calls.append('printf("%s","' + _esc_dq_hex(ch) + '");')
    calls.append('printf("%s","' + D + '");')
    for ch in _chunk(right):
        calls.append('printf("%s","' + _esc_dq_hex(ch) + '");')
    return _make_source(raw, ''.join(calls) + '\n', 'ici69023')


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


wrap = {
    'ici69023': emit_ici,
}

SPECS = {
    'ici69023': (
        'ICI',
        'Tim Long Interactive C Interpreter (dynamic C syntax, [array]/[struct]/[set], forall, printf) / CPython WASI',
        'https://en.wikipedia.org/wiki/ICI_(programming_language)',
        [
            (
                'static sum_even(xs) {\n'
                '    auto acc = 0, x;\n'
                '    forall (x in xs) {\n'
                '        if (x % 2 == 0) acc += x;\n'
                '    }\n'
                '    return acc;\n'
                '}\n'
                'auto a = [array 1, 2, 3, 4, 6];\n'
                'auto m = [struct name = "ici", total = sum_even(a)];\n'
                'printf("%s=%d:%s\\n", m.name, m["total"], typeof(a));\n',
                'ici=12:array\n',
            ),
            (
                'auto s = [set "alpha", "beta"];\n'
                'auto i, out = "";\n'
                'for (i = 0; i < 3; i++) {\n'
                '    out = out + sprintf("%d", i);\n'
                '}\n'
                'printf("%s|%d|%d", out, s["beta"], nels(s));\n',
                '012|1|2',
            ),
            (
                'static fact(n) { return n <= 1 ? 1 : n * fact(n - 1); }\n'
                'auto arr = [array];\n'
                'push(arr, fact(5));\n'
                'put(sprintf("f5=%d", pop(arr)));\n',
                'f5=120',
            ),
        ],
        [
            'printf("%s", unclosed;\n',
            'auto x = 1 / 0;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp69023a.py', k], tests, ref)
