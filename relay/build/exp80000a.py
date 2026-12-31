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


def emit_ybc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ybc wrapper requires trailing LF')
    parts = ['Oh scrap, you\'re here today!\n']
    for line in raw[:-1].split('\n'):
        parts.append('No obense, but $' + line + '$\n')
    parts.append('Oh scrap!\n')
    return _make_source(raw, ''.join(parts), 'ybc80000')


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
    'ybc80000': emit_ybc,
}

# Control 1: Arithmetic (7 * 6 - 20 / 4 = 37) + conditional branch via YoonBinCho!
_YBC_ARITH = (
    "Oh scrap, you're here today!\n"
    "What is register, anyway?\n1\nWhat is value, anyway?\n7\n"
    "What is register, anyway?\n2\nWhat is value, anyway?\n6\n"
    "Scrap! Scrap! Scrap!\n"
    "What is register, anyway?\n10\nOh, hello there!\n"
    "What is register, anyway?\n1\nWhat is value, anyway?\n20\n"
    "What is register, anyway?\n2\nWhat is value, anyway?\n4\n"
    "Scrap! Scrap! Scrap! Scrap!\n"
    "What is register, anyway?\n2\nOh, hello there!\n"
    "What is register, anyway?\n10\nOh!\n"
    "What is register, anyway?\n2\nOh, hello!\n"
    "Scrap! Scrap!\n"
    "What is register, anyway?\n11\nOh, hello there!\n"
    "What is register, anyway?\n1\nOh!\n"
    "What is register, anyway?\n2\nWhat is value, anyway?\n0\n"
    "What is register, anyway?\n1\nWhat is value, anyway?\n37\n"
    "What is register, anyway?\n11\nOh!\n"
    "What is register, anyway?\n2\nWhat is value, anyway?\n37\n"
    "What is register, anyway?\n3\n"
    "What is equal, anyway?\n"
    "YoonBinCho!\n"
    "No obense, but $FAIL$\n"
    "Oh scrap!\n"
    "Yooon!\n"
    "What is register, anyway?\n11\n"
    "No obense, but...\n"
    "Oh scrap!\n"
)

# Control 2: Loop computing 5! = 120 using Yoon! / YoonBinCho! and What is greater, anyway?
# ram[10]=acc(1), ram[11]=i(1), ram[12]=limit(6), ram[13]=one(1)
_YBC_FACT = (
    "Oh scrap, you're here today!\n"
    "What is register, anyway?\n10\nWhat is value, anyway?\n1\n"
    "Bin!\nWhat is value, anyway?\n1\n"
    "Bin!\nWhat is value, anyway?\n6\n"
    "Bin!\nWhat is value, anyway?\n1\n"
    "Yoon!\n"
    "What is register, anyway?\n11\nOh!\n"
    "What is register, anyway?\n12\nOh, hello!\n"
    "What is register, anyway?\n4\n"
    "What is greater, anyway?\n"
    "YoonBinCho!\n"
    "What is register, anyway?\n10\nOh!\n"
    "What is register, anyway?\n11\nOh, hello!\n"
    "Scrap! Scrap! Scrap!\n"
    "What is register, anyway?\n10\nOh, hello there!\n"
    "What is register, anyway?\n11\nOh!\n"
    "What is register, anyway?\n13\nOh, hello!\n"
    "Scrap!\n"
    "What is register, anyway?\n11\nOh, hello there!\n"
    "What is register, anyway?\n2\n"
    "YoonBinCho!\n"
    "Yoooon!\n"
    "What is register, anyway?\n10\n"
    "No obense, but...\n"
    "Oh scrap!\n"
)

# Control 3: RAM string buffer construction + No obense...
_YBC_STR = (
    "Oh scrap, you're here today!\n"
    "What is register, anyway?\n20\n"
    "What is value, anyway?\n89\nBin!\n"
    "What is value, anyway?\n98\nBin!\n"
    "What is value, anyway?\n99\nBin!\n"
    "What is value, anyway?\n33\nBin!\n"
    "What is value, anyway?\n0\n"
    "What is register, anyway?\n20\n"
    "No obense...\n"
    "Oh scrap!\n"
)

SPECS = {
    'ybc80000': (
        'Ybc',
        'Register-and-RAM imperative esolang with Yoon! labels and No obense output / CPython WASI',
        'https://esolangs.org/wiki/Ybc',
        [
            (_YBC_ARITH, '37\n'),
            (_YBC_FACT, '120\n'),
            (_YBC_STR, 'Ybc!\n'),
            (
                emit_ybc('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            "No obense, but $NO_START$\nOh scrap!\n",
            "Oh scrap, you're here today!\nWhat is register, anyway?\n1\nWhat is value, anyway?\n10\nScrap! Scrap! Scrap! Scrap!\nOh scrap!\n",
            "Oh scrap, you're here today!\nWhat is register, anyway?\n4\nYoonBinCho!\nOh scrap!\n",
            "Oh scrap, you're here today!\nINVALID COMMAND\nOh scrap!\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80000a.py', k], tests, ref)
