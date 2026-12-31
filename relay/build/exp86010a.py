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
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_vicinal(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('System.PrintString("' + _esc_dq(ch) + '")\n')
    parts.append('System.PrintString("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('System.PrintString("' + _esc_dq(ch) + '")\n')
    return _make_source(raw, ''.join(parts), 'vicinal86010')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '@'
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'vicinal86010': emit_vicinal,
}

SPECS = {
    'vicinal86010': (
        'Vicinal-A-Programming-Language',
        'Function-call programming language with System/Number/String/Boolean namespaces and typed variables / CPython WASI',
        'https://github.com/AayushMainali-Github/Vicinal-A-Programming-Language',
        [
            (
                'System.MakeNumber(a, 6)\n'
                'System.MakeNumber(b, 7)\n'
                'System.MakeNumber(res, 0)\n'
                'Number.Multiply(a, b, res)\n'
                'Number.Add(res, 3, res)\n'
                'Number.ToString(res)\n'
                'System.PrintString(res)\n',
                '45',
            ),
            (
                '  System.MakeString(s1, "hello")\n'
                'System.MakeString(s2, " world")\n'
                'System.MakeString(out, "")\n'
                'String.Concat(s1, s2, out)\n'
                'String.UpperCase(out, out)\n'
                'String.At(out, 6, s1)\n'
                'System.MakeNumber(n, 0)\n'
                'String.Length(out, n)\n'
                'System.PrintString(s1)\n'
                'System.PrintString(":")\n'
                'System.PrintNumber(n)\n',
                'W:11',
            ),
            (
                '\nSystem.MakeNumber(x, 10)\n'
                'System.MakeNumber(y, 20)\n'
                'System.MakeBoolean(lt, false)\n'
                'Number.LessThan(x, y, lt)\n'
                'System.MakeBoolean(nlt, false)\n'
                'Boolean.Not(lt, nlt)\n'
                'System.MakeString(msg, "lt=A,not=B")\n'
                'String.AllReplace(msg, "A", "true")\n'
                'String.AllReplace(msg, "B", "false")\n'
                'System.PrintBoolean(lt)\n'
                'System.PrintString("|")\n'
                'System.PrintBoolean(nlt)\n'
                'System.PrintString("|")\n'
                'System.PrintString(msg)\n',
                'true|false|lt=true,not=false',
            ),
            (
                emit_vicinal('a"b\\c\nd\te\rf\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\te\rf\nZ',
            ),
        ],
        [
            'System.UnknownFunc(a)\n',
            'System.MakeNumber(1bad, 5)\n',
            'System.MakeNumber(a, 1)\nSystem.MakeNumber(a, 2)\n',
            'System.PrintString("unterminated)\n',
            'System.MakeNumber(out, 0)\nNumber.Divide(10, 0, out)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86010.py', k], tests, ref)
