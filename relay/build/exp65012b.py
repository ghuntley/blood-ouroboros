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


def emit_observable(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = ['{\n']
    for ch in _chunk(left):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('  puts("' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  puts("' + _esc_dq(ch) + '");\n')
    parts.append('}\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = 'observable65012'
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d, k='observable65012'):
    assert d.isascii()
    return _esc_dq(d)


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


labels = {
    'observable65012': [
        'Observable',
        'Observable reactive notebook dataflow DAG (mutable, viewof, generator yield cells) / QuickJS WASI',
    ]
}
wrap = {'observable65012': emit_observable}

TESTS = [
    (
        "c = a + b\n\n"
        "a = 10\n\n"
        "b = a * 2\n\n"
        "{\n  println(\"C=\" + c);\n}\n",
        "C=30\n",
    ),
    (
        "viewof speed = Inputs.range([1, 10], {value: 3})\n\n"
        "function* tick() {\n"
        "  yield speed;\n"
        "  yield speed * 2;\n"
        "  yield speed * 3;\n"
        "}\n\n"
        "{\n  println(\"T=\" + tick);\n}\n",
        "T=3\nT=6\nT=9\n",
    ),
    (
        "mutable count = 5\n\n"
        "{\n  mutable count = count + 7;\n}\n\n"
        "{\n  println(count);\n}\n",
        "12\n",
    ),
    (
        emit_observable('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]

bad = {
    'observable65012': [
        "a = b + 1\n\nb = a + 1\n",
        "x = 1\n\nx = 2\n",
        "{\n  puts(undeclared_cell);\n}\n",
        "{\n  puts(\"unclosed);\n}\n",
    ]
}


def register(reg):
    reg(
        'observable65012',
        'qjs',
        ['--std', '--script', '/tools/exp65012b_observable65012.js'],
        TESTS,
        'github.com/observablehq/runtime',
    )
