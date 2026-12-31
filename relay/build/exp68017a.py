D = '__INSERT_TABLE__'


class Source(str):
    pass


def _emit_segment(seg):
    out = []
    i = 0
    n = len(seg)
    while i < n:
        ch = seg[i]
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            out.append(f'WRT {o}\n')
            i += 1
        else:
            start = i
            while i < n and seg[i] != '"' and 32 <= ord(seg[i]) < 127:
                i += 1
            chunk = seg[start:i]
            for j in range(0, len(chunk), 65536):
                out.append('OUT "' + chunk[j:j + 65536] + '"\n')
    return ''.join(out)


def emit_masqualia(raw):
    left, right = raw.split(D)
    text = _emit_segment(left) + f'OUT "{D}"\n' + _emit_segment(right)
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = 'masqualia68017'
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


wrap = {
    'masqualia68017': emit_masqualia,
}

SPECS = {
    'masqualia68017': (
        'Masqualia',
        'PSTF assembled tape/stack/register language with CURCELL/STACKTOP, DCL/SET, DO/RUN and HXD/SAY/WRT / CPython WASI',
        'esolangs.org/wiki/Masqualia',
        [
            (
                'ADD CURCELL 17\n'
                'FWD\n'
                'ADD CURCELL 25\n'
                'LOOP\n'
                'SUB CURCELL 1\n'
                'BKD\n'
                'ADD CURCELL 1\n'
                'FWD\n'
                'END\n'
                'BKD\n'
                'SAY CURCELL\n'
                'WRT 10\n',
                '42\n',
            ),
            (
                'DO muladd a b\n'
                'MUL a b\n'
                'PUSH a\n'
                'END\n'
                'DCL x INT 6\n'
                'DCL y INT 7\n'
                'RUN muladd x y\n'
                'HXD\n'
                'SAY STACKTOP\n'
                'WRT 10\n',
                '2A\n',
            ),
            (
                'DCL msg STR "auqsaM"\n'
                'REV msg\n'
                'OUT msg\n'
                'OUT "lia"\n'
                'WRT 10\n',
                'Masqualia\n',
            ),
            (
                emit_masqualia('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'ADD CURCELL 1\nDIV CURCELL 0\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _ref, _tests, _bad) in SPECS.items()}
bad = {k: _bad for k, (_name, _desc, _ref, _tests, _bad) in SPECS.items()}


def register(reg):
    for k, (_name, _desc, ref, tests, _bad) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp68017a.py', k], tests, ref)
