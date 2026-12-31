import re

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _sep_emit_text(s, leave_open=False, already_open=False):
    parts = []
    segs = re.split(r'(\n|\r)', s)
    # Remove empty splits at boundaries while tracking segments
    tokens = [seg for seg in segs if seg != '']
    open_q = already_open
    for idx, seg in enumerate(tokens):
        nxt = tokens[idx + 1] if idx + 1 < len(tokens) else None
        is_last = idx == len(tokens) - 1
        if seg == '\n':
            if open_q:
                parts.append('\n')  # closes open "..."
                open_q = False
            parts.append('\\n')
        elif seg == '\r':
            if open_q:
                # Inside open "...", \r is literal; only \n closes "..."
                parts.append('\r')
            else:
                parts.append('\\r')
        else:
            if open_q:
                parts.append(seg)
            elif nxt == '\n':
                parts.append('"' + seg)
                open_q = True
            elif is_last and leave_open:
                parts.append('"' + seg)
                open_q = True
            elif is_last and not leave_open:
                parts.append('"' + seg)
                open_q = True
            else:
                # Followed by \r without open quote: emit char-by-char
                for ch in seg:
                    parts.append("'" + ch)
    if leave_open and not open_q:
        parts.append('"')
    return ''.join(parts)


def emit_sep(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    left_code = _sep_emit_text(left, leave_open=True, already_open=False)
    right_code = _sep_emit_text(right, leave_open=False, already_open=True)
    return _make_source(raw, left_code + D + right_code, 'sep80032')


def _juice_byte(b):
    if b == 0:
        return 'spill swallow conv clean\n'
    parts = ['spill ']
    tens, rem = divmod(b, 10)
    if tens >= 3:
        parts.append(f'again {tens} flood\n')
    elif tens > 0:
        parts.append('flood ' * tens)
    if rem >= 2:
        parts.append('pour! ' * (rem // 2))
        rem %= 2
    if rem == 1:
        parts.append('pour ')
    parts.append('swallow conv clean\n')
    return ''.join(parts)


def _juice_emit_chunk(s):
    if not s:
        return ''
    out = []
    for seg in re.split(r'([\]\n\r])', s):
        if not seg:
            continue
        if seg in (']', '\n', '\r'):
            out.append(_juice_byte(ord(seg)))
        else:
            out.append(f'print [{seg}]\n')
    return ''.join(out)


def emit_juice(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    code = _juice_emit_chunk(left) + f'print [{D}]\n' + _juice_emit_chunk(right)
    return _make_source(raw, code, 'juice80032')


def _snusp_escape(s):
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


def emit_snuspext(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    grid = (
        '$>@\\!/<?\\!/>?\\#\n'
        '     \\==/ \\.=/\n'
        '   \\"' + _snusp_escape(left) + D + _snusp_escape(right) + '"+>#\n'
    )
    return _make_source(raw, grid, 'snuspext80032')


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
    'sep80032': emit_sep,
    'juice80032': emit_juice,
    'snuspext80032': emit_snuspext,
}

SPECS = {
    'sep80032': (
        'Sep',
        'Register, variable, escaped-output and piecewise interval-loop esolang / CPython WASI',
        'https://esolangs.org/wiki/Sep',
        'python',
        ['-B', '/tools/exp80032a.py', 'sep80032'],
        [
            (
                '=0=a=1=b\n'
                '{[0]=0+a+b=c=0+b=a=0+c=b<a\\s[5]}\n'
                '\\n',
                '1 1 2 3 5 \n',
            ),
            (
                '@input: 6 7\n'
                '>x>y=0+x+y=s"sum=\n'
                '<s\\n=0{[0]=r{[0]<r#2[3]}[4]}\n',
                'sum=13\n0',
            ),
            (
                '=10=n\n'
                '{2[0]=0+n-2=n<n\'-[8]}\n'
                '"done\n',
                '8-6-4-2-done',
            ),
            (
                emit_sep('A"B\\C\r\n__INSERT_TABLE__\nZ').replace(D, 'OK'),
                'A"B\\C\r\nOK\nZ',
            ),
        ],
        [
            '<missingVar\n',
            '{[0]=1\n',
            '#1\n',
        ],
    ),
    'juice80032': (
        'JUICE',
        'Accumulator, memory list, again-loop, conv and bracket-print esolang / CPython WASI',
        'https://esolangs.org/wiki/JUICE',
        'python',
        ['-B', '/tools/exp80032a.py', 'juice80032'],
        [
            (
                'print [hello, world]\n',
                'hello, world',
            ),
            (
                'pour! bring! bring! pour swallow\n'
                'spill flood flood flood pour swallow\n'
                'conv clean\n'
                'times 6 7 value\n',
                '\x11\x1f42',
            ),
            (
                '@input 3\n'
                'tell\n'
                '?\n'
                'acc == 0\n'
                '[zero]\n'
                '[nonzero]\n'
                '??\n'
                'print [:]\n'
                'showmemory\n',
                'zero:3',
            ),
            (
                'spill\n'
                'again 6 flood\n'
                'pour! pour! pour! pour swallow\n'
                'spill\n'
                'again 7 flood\n'
                'pour! pour swallow\n'
                'conv\n',
                'CI',
            ),
            (
                emit_juice('a]b\nc\r\n__INSERT_TABLE__\nd').replace(D, 'Z'),
                'a]b\nc\r\nZ\nd',
            ),
        ],
        [
            'print [unclosed\n',
            'divide 10 0\n',
            'nonexistentcmd\n',
        ],
    ),
    'snuspext80032': (
        'Extensions to SNUSP',
        'Modular, Full Literal, Rectangular, Toroidal and Forking 2D SNUSP / QuickJS WASI',
        'https://esolangs.org/wiki/Extensions_to_SNUSP',
        'qjs',
        ['--std', '--script', '/tools/exp80032a_snuspext80032.js'],
        [
            (
                '$++^++++^.#\n',
                '@',
            ),
            (
                '>$"Hello"+><!/=?\\#\n'
                '             \\<./\n',
                'olleH',
            ),
            (
                "$0x41+.>'B'+.>67+.#\n",
                'ABC',
            ),
            (
                '$Y?\\72+.33+.#\n'
                '   \\-?\\,+.,+.#\n'
                '      \\error#\n',
                'Ij',
            ),
            (
                emit_snuspext('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '$"unterminated\n',
            '$~{echo bad}#\n',
            "$'A\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
