D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_bobble(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)

    def _lit(s):
        if not s:
            return ''
        parts = s.split('"')
        out = []
        for i, p in enumerate(parts):
            if p:
                out.append('"' + p + '"')
            if i < len(parts) - 1:
                out.append('\'"\'')
        return ''.join(out)

    code = _lit(left) + '"' + D + '"' + _lit(right) + '^^^\n'
    return _make_source(raw, code, 'bobble80027')


def emit_ihisiangtui(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    lines = raw[:-1].split('\n')
    code = ''.join('say ' + line + '\n' for line in lines)
    return _make_source(raw, code, 'ihis80027')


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
    'bobble80027': emit_bobble,
    'ihis80027': emit_ihisiangtui,
}

SPECS = {
    'bobble80027': (
        'Bobble',
        'Stack/expression esolang with "..."/\'...\' strings, ^^^ output, ^, !!, !, >, <, <=, and >> / CPython WASI',
        'esolangs.org/wiki/Bobble',
        [
            ('2<=a 3<=b a^b^^^', '8'),
            ('"Hello, world!"^^^', 'Hello, world!'),
            ('2>1>>("yes"^^^) 2<1>>("no"^^^) !0!!1^^^', 'yes1'),
            (emit_bobble('a"b\'c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'), 'a"b\'c\nZ\nd\n'),
        ],
        ['"unterminated^^^', 'missing_var^^^', '1 <= 2 ^^^'],
    ),
    'ihis80027': (
        'IHISIANGTUI',
        'Line/block esolang with .. vars, .=/ .+=/.%=, to, note/BIO forever loops, functions, and say / CPython WASI',
        'esolangs.org/wiki/IHISIANGTUI',
        [
            (
                'var ..\n'
                'moved ..\n'
                'add hi\n'
                'forever [\n'
                '&var .+= 1\n'
                '&var to &moved\n'
                '&moved .%= 10\n'
                'say &moved\n'
                'note &var\n'
                'BIO 4\n'
                '] end loop\n'
                'say finish!!!\n'
                'go hi\n'
                'function hi [\n'
                'say hi\n'
                '] end function\n',
                '1\n2\n3\n4\n5\nfinish!!!\nhi\n',
            ),
            (
                'x ..\n'
                '&x .= 7.8\n'
                'note &x\n'
                'floor\n'
                '&x .*= 6\n'
                'when &x == 42 [\n'
                'say forty-two\n'
                ']\n'
                's ..\n'
                '&s .= abc\n'
                '&s .+= def\n'
                'say &s\n'
                'note &s\n'
                'letter-of 4\n'
                'say &s\n',
                'forty-two\nabcdef\nd\n',
            ),
            ('say Hello, world!\n', 'Hello, world!\n'),
            (emit_ihisiangtui('a"b\'c\n\t__INSERT_TABLE__\nd\n').replace(D, 'Z'), 'a"b\'c\n\tZ\nd\n'),
        ],
        ['go missing_fn\n', 'x .= 1\n', 'forever [\nsay loop\n'],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80027a.py', k], tests, ref)
