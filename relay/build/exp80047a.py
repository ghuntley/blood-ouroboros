D = '__INSERT_TABLE__'
K = 'recursor80047'


class Source(str):
    pass


def _encode_recursor_text(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if 33 <= o <= 126 and ch not in ('"', '\\'):
            buf.append(ch)
        else:
            flush()
            parts.append(f'{o}:chr()')
    flush()
    return parts


def emit_recursor(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    parts.extend(_encode_recursor_text(left))
    parts.append('"' + D + '"')
    parts.extend(_encode_recursor_text(right))
    body = '@@' + ','.join(parts) + '\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


labels = {
    K: ['Recursor', 'Recursion-based functional language with seed arrays, range calls, ternary &/|/|| and suffixes / QuickJS'],
}

wrap = {K: emit_recursor}

bad = {
    K: [
        '@unknownVar\n',
        'f(x) = x + 1\n@f(1, 2)\n',
        '@"unterminated\n',
    ]
}


def register(reg):
    tests = [
        (
            'f(x) = f(x-1) + f(x-2) ; [1,1]\n'
            '@f(*8):[3,7]:rev():join(",")\n'
            '@@"Hello","\\","World"\n',
            '21,13,8,5,3\nHello World',
        ),
        (
            'H(n) = n-H(H(H(n-1))); [0]\n'
            'F(x) = x % 2 == 0 | x > 30 ? x - F(x-1) ; F(x-1) + x ; [0]\n'
            '@H(*7):join(" ")\n'
            '@F(*5):join(" ")\n',
            '0 1 1 2 3 4 4 5\n0 1 1 4 0 5\n',
        ),
        (
            'g = [3,1,2] : 1\n'
            's = "ab:cd:ab":split(":"):del("ab"):join("-"):up():down()\n'
            'X(a, b) = (a > 0) || (b > 0) ? 1 ; 0\n'
            'A(a, b) = (a > 0) & (b > 0) ? 1 ; 0\n'
            '@g:sort():rev():join(","),"|",s,"|",(-12):abs(),"|",12:gcd(18),"|",4:lcm(6),"|",7:odd(),"|",0:zero(),"|",[]:null,"|","abc":len(),"|","A":ord(),"|",g:[2],"|",g:count(1),"|",X(1,0),"|",X(1,1),"|",A(1,1)\n',
            '3,2,1,1|cd|12|6|12|true|true|true|3|65|2|2|1|0|1\n',
        ),
        (
            emit_recursor('a"b\\c\nd\t\r __INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\nd\t\r Z',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80047a_recursor.js'], tests, 'https://esolangs.org/wiki/Recursor')
