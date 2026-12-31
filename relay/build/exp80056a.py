D = '__INSERT_TABLE__'
K = 'vts80056'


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


def emit_vts(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['sys>>$l\n']
    for ch in _chunk(left):
        parts.append('%sys.stdout.write["' + _esc_dq(ch) + '"]\n')
    parts.append('%sys.stdout.write["' + D + '"]\n')
    for ch in _chunk(right):
        parts.append('%sys.stdout.write["' + _esc_dq(ch) + '"]\n')
    text = ''.join(parts)
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = K
    return res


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
    K: ['VTS', 'Reverse-assignment Python-based esolang (>>/+>/- >/*>/>/!>/^>/%>, ?cond:, $i/$o, lists, RLE/Base64/ord) / CPython WASI'],
}

wrap = {K: emit_vts}

bad = {
    K: [
        'print("not VTS")\n',
        'missing_var >> $o\n',
        '-5 !> x\n',
        '"unterminated >> $o\n',
    ],
}


def register(reg):
    tests = [
        (
            "'%r>>s;s%%s>>$o'>>s;s%s>>$o\n",
            "'%r>>s;s%%s>>$o'>>s;s%s>>$o\n",
        ),
        (
            '5 !> f\n'
            '10 +> f\n'
            '3 -> f\n'
            '2 *> f\n'
            '?f<<254:\n'
            '    f >> $o\n'
            '0 >> a\n'
            '1 >> b\n'
            '?a<=10:\n'
            '    a >> $o\n'
            '    a+b >> nxt\n'
            '    b >> a\n'
            '    nxt >> b\n'
            '    ?a<=10:\n'
            '        a >> $o\n'
            '        a+b >> nxt\n'
            '        b >> a\n'
            '        nxt >> b\n'
            '        ?a<=10:\n'
            '            a >> $o\n'
            '            a+b >> nxt\n'
            '            b >> a\n'
            '            nxt >> b\n'
            '            ?a<=10:\n'
            '                a >> $o\n'
            '                a+b >> nxt\n'
            '                b >> a\n'
            '                nxt >> b\n',
            '254\n0\n1\n1\n2\n',
        ),
        (
            'arr #> [10, 20, 20]\n'
            '30>>arr\n'
            '20/cnt@arr\n'
            'ln/arr\n'
            'top@arr\n'
            'rle *# "2A3B"\n'
            'b64 *$ rle\n'
            'dec *% b64\n'
            'code @> "Z"\n'
            'rnd ~> 3.6\n'
            '("%s:%s:%s:%s:%s:%s:%s" % (cnt, ln, top, b64, dec, code, rnd)) >> $o\n',
            '2:4:30:QUFCQkI=:AABBB:90:4\n',
        ),
        (
            emit_vts('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\nd\nZ',
        ),
    ]
    reg(K, 'python', ['-B', '/tools/exp80056a.py', K], tests, 'https://esolangs.org/wiki/VTS')
