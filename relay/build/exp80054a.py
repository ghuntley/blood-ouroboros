D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_indigo_str(s):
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


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_indigo(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = ['(']
    if left:
        parts.append('pri "' + _esc_indigo_str(left) + '" ')
    parts.append('pri "' + D + '"')
    if right:
        parts.append(' pri "' + _esc_indigo_str(right) + '"')
    parts.append(' hal 0)')
    return _make_source(raw, ''.join(parts), 'indigo80054')


def _emit_bfppp_literal_half(s):
    if not s:
        return ''
    parts = []
    for idx, chunk in enumerate(s.split('"')):
        if idx > 0:
            parts.append('=".')
        if chunk:
            parts.append('"' + chunk + '"')
    return ''.join(parts)


def emit_bfppp(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = _emit_bfppp_literal_half(left) + '"' + D + '"' + _emit_bfppp_literal_half(right)
    return _make_source(raw, prog, 'bfppp80054')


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
    'indigo80054': [
        'INDIGO',
        'Bracketed prefix imperative language with loops, conditionals, functions, arrays, and pri / CPython WASI',
    ],
    'bfppp80054': [
        'Bfppp',
        'Brainfuck extension with parameterized functions, immediate char literals, numeric output, and string literals / CPython WASI',
    ],
}

wrap = {
    'indigo80054': emit_indigo,
    'bfppp80054': emit_bfppp,
}

SPECS = {
    'indigo80054': (
        'INDIGO',
        'esolangs.org/wiki/INDIGO',
        [
            (
                '(pri "Hello world!"\n'
                'hal 0)\n',
                'Hello world!',
            ),
            (
                '(set x 1\n'
                'whi (< x 16) (\n'
                '   con (= (% x 3) 0) (\n'
                '     pri "Fizz")\n'
                '   con (= (% x 5) 0) (\n'
                '     pri "Buzz")\n'
                '   con (= | (= (% x 5) 0) (= (% x 3) 0) F) (\n'
                '     pri x)\n'
                '   con (< x 15) (\n'
                '     pri " ")\n'
                '   nex x)\n'
                'hal x)\n',
                '1 2 Fizz 4 Buzz Fizz 7 8 Fizz Buzz 11 Fizz 13 14 FizzBuzz',
            ),
            (
                '(set ans 1\n'
                'def fact (n) (\n'
                '  con (> n 1) (\n'
                '    mul ans n\n'
                '    got fact (- n 1)))\n'
                'got fact 6\n'
                'pri ans\n'
                'hal 0)\n',
                '720',
            ),
            (
                '(set a [10 20 30]\n'
                'set s 0\n'
                'set i 2\n'
                'whi (>= i 0) (\n'
                '  add s a[i]\n'
                '  nex i)\n'
                'inc s\n'
                'pri s\n'
                'hal 0)\n',
                '61',
            ),
        ],
    ),
    'bfppp80054': (
        'Bfppp',
        'esolangs.org/wiki/Bfppp',
        [
            (
                '# Multiply 5 * 5 via BF loop and print decimal + immediate char\n'
                '+++++[>+++++<-]>$>@=A.\n',
                '25A',
            ),
            (
                '%emit2{a,b}(=a.=b.)\n'
                '?emit2{H,i}\n',
                'Hi',
            ),
            (
                '!stdlib/io.bfppp\n'
                '?printStr{Bfppp-}?printChar{O}?printChar{K}\n',
                'Bfppp-OK',
            ),
            (
                '=A>+++++[<+.>-]\n',
                'BCDEF',
            ),
        ],
    ),
}

bad = {
    'indigo80054': 'print("Hello")\n',
    'bfppp80054': '[+++\n',
}


def register(reg):
    for k, (name, ref, tests) in SPECS.items():
        assert labels[k][0] == name
        reg(k, 'python', ['-B', '/tools/exp80054a.py', k], tests, ref)
