"""Builder module for Wave 760 Lane 03 (exp76003): Deadfish 3."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _emit_segment(seg):
    # Deadfish 3 copies "..." to clipboard and outputs via O.
    # For '"' (ASCII 34), compute 6^2 - 2 = 34 via niiiiiiisddcn -> wait: 6^2=36, -2=34!
    # Check: n (0), iiiiii (6), s (36), dd (34), c (chr(34)), n (0) = 12 bytes.
    if '"' not in seg:
        return f'"{seg}"O' if seg else ''
    q_code = 'n' + 'i' * 6 + 'sddcn'
    parts = seg.split('"')
    out = []
    for idx, p in enumerate(parts):
        if p:
            out.append(f'"{p}"O')
        if idx + 1 < len(parts):
            out.append(q_code)
    return ''.join(out)


def emit_deadfish3(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    q_code = 'n' + 'i' * 6 + 'sddcn'
    # Since D ('__INSERT_TABLE__') contains no '"', wrap around D cleanly:
    # - if a ends with a non-empty quote-free piece and b starts with one,
    #   or wrap D inside its own "..."O
    parts = []
    if '"' not in a:
        parts.append(f'"{a}{D}')
    else:
        ap = a.split('"')
        for idx, p in enumerate(ap[:-1]):
            if p:
                parts.append(f'"{p}"O')
            parts.append(q_code)
        parts.append(f'"{ap[-1]}{D}')

    if '"' not in b:
        parts.append(f'{b}"O')
    else:
        bp = b.split('"')
        parts.append(f'{bp[0]}"O')
        for p in bp[1:]:
            parts.append(q_code)
            if p:
                parts.append(f'"{p}"O')

    parts.append('h')
    code = ''.join(parts)
    assert code.isascii() and code.count(D) == 1
    res = Source(code)
    res.raw = raw
    res.k = 'deadfish376003'
    return res


wrap = {'deadfish376003': emit_deadfish3}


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

    return encode_half(left) + D + encode_half(right), marker, ctrl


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
    'deadfish376003': [
        'Deadfish 3',
        'Deadfish 2 superset with string clipboard ("xx"/O), macro paste (@), conditional (:) and subprogram halt (h) / CPython WASI',
    ]
}

bad = {
    'deadfish376003': '"unterminated string without closing quote',
}

_tests = [
    # 1. Accumulator arithmetic, 256 Deadfish reset, integer & char output
    ('iiiisoniiiissioh', '161'),
    # 2. Conditional ':' + clipboard '"xx"' + O
    ('i:"NO""OK"O n:"YES"Oh', 'OKYES'),
    # 3. Macro paste '@' + nested 'h' halt returning to caller
    ('"iihd" @ oh', '2'),
    # 4. Official Hello world! example from spec
    (
        'iisiiiisiiiiiiiiciiiiiiiiiiiiiiiiiiiiiiiiiiiiiciiiiiiicciiic'
        'dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddc'
        'dddddddddddddddddddddsddcddddddddciiicddddddcddddddddch',
        'Hello world',
    ),
    # 5. Wrap round-trip with quotes & newlines
    (emit_deadfish3('a"b\nc\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\nc\nZ'),
]


def register(reg):
    reg(
        'deadfish376003',
        'python',
        ['-B', '/tools/exp76003a.py', 'deadfish376003'],
        _tests,
        'https://esolangs.org/wiki/Deadfish_3',
    )
