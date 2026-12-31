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


# Backjump streaming cat loop over inline @ data (211-byte prefix, <= 7.81x on 31-byte synthetic, ~1.00x at 3.8M):
# Setup computes Cell 3 = 7 * 20 = 140 via a 7-iteration Backjump loop, clears scratch Cell 2, and enters Main Loop.
# Main Loop: Cell 1 = 0 (parity scratch), Cell 2 = input byte (1..127 or 0 on EOF), Cell 3 = 140 (EOF & loop-back offset).
_CAT_PREFIX = (
    '>***+>' + ('*' * 13) + '>>' + ('*' * 15)
    + '<<<;>?' + (';' * 7) + '<;>->>' + ('*' * 10) + '>!'
    + ':>'
    + '<:::,;>?' + (';' * 127) + '<;>.>!@'
)


def emit_backjump(raw):
    assert '\x00' not in raw, 'Backjump inline input uses 0 as EOF sentinel'
    left, right = raw.split(D)
    text = _CAT_PREFIX + left + D + right
    return _make_source(raw, text, 'backjump80019')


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
    'backjump80019': emit_backjump,
}

# Control 1: Multiply 6 * 7 = 42 via loop with ; ? ! - * + > < and numeric # output.
# Cell 0=0 (parity), Cell 1=6 (cnt), Cell 2=19 (exit jump), Cell 3=0 (acc), Cell 4=23 (loop back).
_CTRL_MUL = (
    '>***' + '>' + ('*' * 9) + '+' + '>>' + ('*' * 11) + '+'
    + '<<<;>?' + (';' * 6) + '<;>->>***+>!>#'
)

# Control 2: Countdown 5 4 3 2 1 using #, ., :, *, -, ?, ;, ! (with ? skipping dead code).
# Cell 0=0 (parity), Cell 1=5 (cnt), Cell 2=16 (exit), Cell 3=32 (' '), Cell 4=20 (loop back).
_CTRL_COUNTDOWN = (
    '**+?----:'  # 5 -> ? skips the 4 '-' ops, ':' resets Cell 0 to 0
    '>**+>' + ('*' * 8) + '>' + ('*' * 16) + '>' + ('*' * 10)
    + '<<<;>?' + (';' * 5) + '<;>#->>.>!<'
)

# Control 3: Inline @ input + , + ; + ? + ! + + (Caesar +1 shift on input bytes).
_CTRL_CAESAR = (
    '>>' + ('*' * 140) + '>' + ('*' * 134) + '+'
    + '<<:,;>?' + (';' * 255) + '<;>+.>>!@Abc'
)

SPECS = {
    'backjump80019': (
        'Backjump',
        'Brainfuck derivative with relative jumps (!/?), conditional skip (;), reset (:), numeric out (#), double-inc (*), and inline input (@) / CPython WASI',
        'esolangs.org/wiki/Backjump',
        [
            (_CTRL_MUL, '42'),
            (_CTRL_COUNTDOWN, '5 4 3 2 1 '),
            (_CTRL_CAESAR, 'Bcd'),
            (emit_backjump('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'), 'a"b\\c\nd\nZ'),
        ],
        [
            '<',
            '++++++++++!',
            ':!',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80019a.py', k], tests, ref)
