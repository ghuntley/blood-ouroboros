"""Builder module for Wave 800 Lane 14 (exp80014): RinGy."""

D = '__INSERT_TABLE__'
K = 'ringy80014'


class Source(str):
    pass


def _emit_literal(s):
    parts = []
    prev = None
    for ch in s:
        o = ord(ch)
        if o <= 6:
            # Avoid literal \x00..\x06 in code so jump markers remain unique
            parts.append("'\x07" + ('-' * (7 - o)) + '.')
            prev = o
        elif prev == o:
            parts.append('.')
        else:
            parts.append("'" + ch + '.')
            prev = o
    return ''.join(parts)


def emit_ringy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_code = _emit_literal(left)
    right_code = _emit_literal(right)
    # Circular-memory layout:
    #   :\x02 <D>\x00\x02 <left_code>
    #   >> :\x05 + :\x06 \x05 :> \x03 > :\x04 + :\x01 \x04 . :\x03
    #   \x01 <right_code> q \x06 <right_code> q
    prog = (
        ':\x02'
        + D
        + '\x00\x02'
        + left_code
        + '>>:\x05+:\x06\x05:>\x03>:\x04+:\x01\x04.:\x03\x01'
        + right_code
        + 'q\x06'
        + right_code
        + 'q'
    )
    assert prog.isascii() and prog.count(D) == 1
    res = Source(prog)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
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
    K: ['RinGy', 'Self-modifying circular linked-list esolang (< > \'c + - _ :c . , q) / QuickJS'],
}

wrap = {K: emit_ringy}

bad = {
    K: [
        '',
        'x',
        "'H+!q",
    ],
}


def register(reg):
    tests = [
        # 1. Official Hello, world! from esolangs.org/wiki/RinGy
        ("'H.'e.'l..'o.',.'!-.'w.'o.'r.'l.'d.'!._++++++++++.q", 'Hello, world!\n'),
        # 2. Numeric output (,), memory insertion (_), and circular loop (:L / :-)
        ("__' >+++++:-L-,<.>:Lq", '5 4 3 2 1 0 '),
        # 3. Circular pointer wrap-around (< / >), self-modification, and conditional :c skip
        ("<'A.:a'B.a>'C.<:b'Z.b.qx", 'ACA'),
        # 4. Contiguous __INSERT_TABLE__ wrapper control
        (emit_ringy('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80014a_ringy.js'], tests, 'https://esolangs.org/wiki/RinGy')
