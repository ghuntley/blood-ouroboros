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


def emit_gott(raw):
    parts = raw.split('\n')
    out = []
    for i, part in enumerate(parts):
        if part:
            out.append('print ' + part + '\n')
        if i < len(parts) - 1:
            out.append('newln\n')
    return _make_source(raw, ''.join(out), 'gott80016')


def emit_hq9sharp(raw):
    parts = raw.split('\n')
    out = []
    for i, part in enumerate(parts):
        if i < len(parts) - 1:
            out.append('"' + part + '\n')
        elif part:
            out.append('"' + part)
    return _make_source(raw, ''.join(out), 'hq9sharp80016')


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
    'gott80016': emit_gott,
    'hq9sharp80016': emit_hq9sharp,
}

SPECS = {
    'gott80016': (
        'Gott',
        'Array-only for-loop esolang with 4-byte integers, negative indexing, range, print/printnum and newln / CPython WASI',
        'esolangs.org/wiki/Gott',
        [
            (
                'def arr[5] 1, 0, 0, 0, 7\n'
                'arr[2] = 4*arr[0] + 1 # 1, 0, 5, 0, 7\n'
                'arr[-2] = arr[2] * 3 - arr[-1]\n'
                'print Sum=\n'
                'printnum arr[2] + arr[3]\n'
                'newln\n',
                'Sum=13\n',
            ),
            (
                'decl nums[4] range 4, 1\n'
                'for(n in nums):\n'
                '  printnum n\n'
                '  print  ok\n'
                '  newln\n'
                'def c 3\n'
                'for(c):\n'
                '  print *\n'
                'newln\n',
                '4 ok\n3 ok\n2 ok\n1 ok\n***\n',
            ),
            (
                'def sum 0\n'
                'decl row[3] range 10, 12\n'
                'for(x in row):\n'
                '  sum = sum + x\n'
                'printnum sum\n'
                'newln\n'
                'exit\n'
                'print NEVER\n',
                '33\n',
            ),
            (
                emit_gott('a"b\\c#\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c#\nd\nZ',
            ),
        ],
        [
            'for(missing):\n  print x\n',
            'def a[3] 1, 2\n',
        ],
    ),
    'hq9sharp80016': (
        'HQ9Sharp',
        'Accumulator arithmetic, /x conditional skip, X/Y branch and line output esolang / CPython WASI',
        'esolangs.org/wiki/HQ9Sharp',
        [
            (
                'Hw,!\n'
                '" -> \n'
                'QED\n'
                'hw',
                'Hello, world! -> \nQED\nhello world',
            ),
            (
                '++++*3/4+O/2++O-SO',
                '349',
            ),
            (
                '-/2+OY+++++++X\n'
                '"\n'
                '-9ism\n',
                '3\n'
                '2 bottles of beer on the wall, 2 bottles of beer.\n'
                'Take one down and pass it around, 1 bottle of beer on the wall.\n'
                '1 bottle of beer on the wall, 1 bottle of beer.\n'
                'Go to the store and buy some more, 2 bottles of beer on the wall.\n',
            ),
            (
                emit_hq9sharp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '++/0O',
            '+++Z',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80016a.py', k], tests, ref)
