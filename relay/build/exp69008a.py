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


def emit_psalgol(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('write "' + _esc_dq(ch) + '"\n')
    parts.append('write "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('write "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'psalgol69008')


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
    'psalgol69008': emit_psalgol,
}


SPECS = {
    'psalgol69008': (
        'PS-ALGOL',
        'University of St Andrews / Glasgow PS-algol persistent programming language (structure, pntr, is/isnt, let :=/=, table/s.enter/s.lookup/open.database/commit, write) / CPython WASI',
        'en.wikipedia.org/wiki/PS-algol',
        [
            (
                'structure Node(int val; pntr next)\n'
                'let n2 = Node(20, nil)\n'
                'let n1 = Node(10, n2)\n'
                'n1(val) := n1(val) + 5\n'
                'let cur := n1\n'
                'let sum := 0\n'
                'while cur ~= nil and cur is Node do\n'
                'begin\n'
                '  sum := sum + cur(val)\n'
                '  cur := cur(next)\n'
                'end\n'
                'write "sum=", sum, "\\n"\n',
                'sum=35\n',
            ),
            (
                'structure Entry(string tag; int score)\n'
                'let db = open.database("roster", "write")\n'
                's.enter("alpha", db, Entry("ok", 99))\n'
                'commit()\n'
                'let ro = open.database("roster", "read")\n'
                'let got = s.lookup("alpha", ro)\n'
                'write got(tag), ":", got(score), "\\n"\n',
                'ok:99\n',
            ),
            (
                'procedure fact(int n -> int)\n'
                '  if n <= 1 then 1 else n * fact(n - 1)\n'
                'let tot := 0\n'
                'for i = 1 to 4 do\n'
                '  tot := tot + fact(i)\n'
                'write "tot=", tot, "\\n"\n',
                'tot=33\n',
            ),
            (
                emit_psalgol('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'let x = 10\nx := 20\n',
            'write 1 div 0\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp69008a.py', k], tests, ref)
