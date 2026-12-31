D = '__INSERT_TABLE__'
K = 'dwelv80026'


class Source(str):
    pass


def _esc_dwelv(s):
    out = []
    for ch in s:
        if ch == '\n':
            out.append('`n')
        elif ch in '"`\'[]{}|()#?':
            out.append('`' + ch)
        else:
            out.append(ch)
    return ''.join(out)


def emit_dwelv(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = '\nEmit: "" -> "' + _esc_dwelv(left) + D + _esc_dwelv(right) + '"; Halt\n'
    res = Source(body)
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


wrap = {K: emit_dwelv}

SPECS = {
    K: (
        'Dwelv',
        'String-rewriting esolang with named states, comma/semicolon control flow, captures, and edges / CPython WASI',
        'https://esolangs.org/wiki/Dwelv',
        [
            (
                '1011@\n'
                'Carry: "1@" -> "@0", Clear; Carry\n'
                'Clear: "0@" -> "1", "#@" -> "1"; Halt\n',
                '1100',
            ),
            (
                'abXc\n'
                'Move: "(c)X" -> "X(c)", Halt; Move\n',
                'Xabc',
            ),
            (
                'bnn\n'
                ': ""  -> "a"; "#ab" -> "b"; Halt\n'
                ';Should become "banana"\n',
                'banana',
            ),
            (
                'Not\n'
                'Test: "Not" -> "Code\n',
                'Not',
            ),
            (
                emit_dwelv('a"b\'c\\d\ne\tf[1]{x}|(y)#?\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\tf[1]{x}|(y)#?\nZ',
            ),
        ],
        [
            '',
            'a\nLoop: "a" -> "aa"\n',
            'x\nLoop: "x" -> "x"\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80026a.py', k], tests, ref)
