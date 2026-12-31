import re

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


def _emit_literal_segment(s):
    if not s:
        return ''
    parts = []
    for seg in re.split(r'([\[\]])', s):
        if not seg:
            continue
        if seg == '[':
            parts.append('[91]o#!')
        elif seg == ']':
            parts.append('[93]o#!')
        else:
            parts.append(f'[{seg}]#!')
    return ''.join(parts)


def emit_brainyay(raw):
    left, right = raw.split(D)
    text = (
        _emit_literal_segment(left)
        + f'[{D}]#!'
        + _emit_literal_segment(right)
    )
    return _make_source(raw, text, 'brainyay80053')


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
    'brainyay80053': emit_brainyay,
}

SPECS = {
    'brainyay80053': (
        'Brainyay reloaded',
        'Brainfuck superset with unbounded integer tape, string/numeric stack, functions and pointer ops / CPython WASI',
        'https://esolangs.org/wiki/Brainyay_reloaded',
        [
            (
                '[add]{!$+ S!S!}!\n'
                '[19][23][add]@#c\n',
                '42',
            ),
            (
                '++++++(>++++++++++<-)>+++++.:',
                'A65',
            ),
            (
                '[eq]{! $= *}!\n'
                '[not]{! ^` *}!\n'
                '[alpha][alpha][eq]@ ([Match!]#c\')\n'
                '[not]@ ([Mismatch]#c\')\n',
                'Match!',
            ),
            (
                emit_brainyay('a[b]c\n__INSERT_TABLE__').replace(D, 'Z'),
                'a[b]c\nZ',
            ),
        ],
        [
            '[unterminated',
            '[missing]@',
            '#',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80053a.py', k], tests, ref)
