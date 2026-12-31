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
            out.append('\\x%02x' % o)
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


def _ss_emit_segment(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('str ' + ''.join(buf) + '\n')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == ' ':
            buf.append('\\s')
        elif ch == '\n':
            buf.append('\\n')
        elif ch == '\t':
            buf.append('\\t')
        elif ch == '\\' or ch == '\r' or o < 32 or o >= 127:
            flush()
            parts.append(f'set {o}\nout\n')
            continue
        else:
            buf.append(ch)
        if len(buf) >= 32768:
            flush()
    flush()
    return ''.join(parts)


def emit_sscatlooks(raw):
    left, right = raw.split(D)
    parts = [
        _ss_emit_segment(left),
        'str ' + D + '\n',
        _ss_emit_segment(right),
        'end\n',
    ]
    return _make_source(raw, ''.join(parts), 'sscatlooks80028')


def emit_walkson(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('"' + _esc_dq(ch) + '" print\n')
    parts.append('"' + D + '" print\n')
    for ch in _chunk(right):
        parts.append('"' + _esc_dq(ch) + '" print\n')
    return _make_source(raw, ''.join(parts), 'walkson80028')


def emit_symmetry(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    parts.append('print("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('print("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'symmetry80028')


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
            s = s.replace(chr(o), '%sx%02x' % (marker, o))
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
    'sscatlooks80028': emit_sscatlooks,
    'walkson80028': emit_walkson,
    'symmetry80028': emit_symmetry,
}

SPECS = {
    'sscatlooks80028': (
        'SS (CatLooks)',
        'Two-register (data/buffer) and 256-byte shelf assembly with mov/pop/rol/ror, arithmetic/bitwise ops, conditional/subroutine jumps, and out/int/str / CPython WASI',
        'esolangs.org/wiki/SS_%28CatLooks%29',
        [
            (
                'set 42\n'
                'rec\n'
                'add 8\n'
                'int 10\n'
                'str \\s\n'
                'res\n'
                'int 16\n'
                'str \\n\n'
                'end\n',
                '50 2a\n',
            ),
            (
                'set 0\n'
                'rec\n'
                'set 3\n'
                'lab loop\n'
                'jsr emit\n'
                'dec\n'
                'neq loop\n'
                'end\n'
                'lab emit\n'
                'mov\n'
                'add 48\n'
                'out\n'
                'pop\n'
                'rts\n',
                '321',
            ),
            (
                'set 15\n'
                'orb 48\n'
                'xor 6\n'
                'inc\n'
                'int 10\n'
                'str \\t\n'
                'set 66\n'
                'out\n'
                'str \\n\n'
                'end\n',
                '58\tB\n',
            ),
            (
                emit_sscatlooks('a"b\\c\r\nd\t __INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\r\nd\t Z',
            ),
        ],
        'jmp missing_label\n',
    ),
    'walkson80028': (
        'Walkson',
        'Three-stack (Primary/Name/Type) scripting language with numeric/string literals, [...] code blocks, let/get/index/copy/while/call, String.split/parse_int, and print / CPython WASI',
        'esolangs.org/wiki/Walkson',
        [
            (
                '"10,20,12" "," String.split call nums let\n'
                'nums 0 index String.parse_int call\n'
                'nums 2 index String.parse_int call\n'
                'add\n'
                'nums 1 index String.parse_int call\n'
                'add\n'
                'print\n',
                '42',
            ),
            (
                '[ "!" print ] bang let\n'
                '3 copy\n'
                '[\n'
                '  copy print\n'
                '  1 sub\n'
                '  copy\n'
                '] while\n'
                'pop\n'
                'bang call\n',
                '321!',
            ),
            (
                '$stdin get len 0 == [ "empty:" print ] if\n'
                '17 5 % 2 == [ 10 3 * 1 + print ] if\n',
                'empty:31',
            ),
            (
                emit_walkson('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '[ 1 2 print\n',
    ),
    'symmetry80028': (
        'Symmetry',
        'Bidirectional-map (bm[k]=v <-> bm[v]=k) imperative language with IF/ELSE/WHILE, arithmetic/bitwise/relational ops, and print/println/get/has / CPython WASI',
        'esolangs.org/wiki/Symmetry',
        [
            (
                '"alpha" = 100\n'
                '200 = "beta"\n'
                'println(get("alpha"), ",", get(100), ",", get(200), ",", get("beta"))\n'
                '"alpha" = 300\n'
                'println(has(100), ",", get(300))\n',
                '100,alpha,beta,200\n0,alpha\n',
            ),
            (
                '"i" = 1\n'
                '"sum" = 100\n'
                'WHILE get("i") <= 5 {\n'
                '  IF (get("i") % 2) == 0 {\n'
                '    "sum" = get("sum") + get("i") * 10\n'
                '  } ELSE {\n'
                '    "sum" = get("sum") + get("i")\n'
                '  }\n'
                '  "i" = get("i") + 1\n'
                '}\n'
                'println(get("sum") - 100)\n',
                '69\n',
            ),
            (
                '"mask" = (12 & 10) | (1 ^ 3)\n'
                'println("M=" + str(get("mask")) + ",L=" + str(len("symmetry")))\n',
                'M=10,L=8\n',
            ),
            (
                emit_symmetry('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        'x = 1\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp80028a.py', k], tests, ref)
