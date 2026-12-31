D = '__INSERT_TABLE__'
K = 'kadence81010'


class Source(str):
    pass


def _esc_kadence(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '{':
            out.append('\\{')
        elif ch == '}':
            out.append('\\}')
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


def emit_kadence(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n'), 'Kadence say emits trailing newline; raw must end with LF'
    lines = raw[:-1].split('\n')
    parts = []
    for ln in lines:
        if D in ln:
            lpart, rpart = ln.split(D)
            parts.append(f'say "{_esc_kadence(lpart)}{D}{_esc_kadence(rpart)}"\n')
        else:
            parts.append(f'say "{_esc_kadence(ln)}"\n')
    text = ''.join(parts)
    assert text.count(D) == 1 and text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = K
    return res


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


labels = {
    K: ['Kadence-lang', 'Poetic English-like language with let..be, say "{...}", if..more than..end, match..when and map..with / QuickJS'],
}

wrap = {K: emit_kadence}

bad = {
    K: [
        'if 1 more than 0\n    say "unclosed"\n',
        'say missing_ident\n',
        'let x be "unterminated\n',
    ]
}


def register(reg):
    tests = [
        (
            'let name be "Kadence"\n'
            'let numbers be list 1 2 3 4 5\n'
            'let avg = average of numbers\n'
            'if avg more than 2\n'
            '    say "Welcome to {name}! avg={avg}"\n'
            'else\n'
            '    say "low"\n'
            'end\n'
            'let doubled = map numbers with (x) => x * 2\n'
            'say "Doubled: {doubled}"\n',
            'Welcome to Kadence! avg=3\nDoubled: [2, 4, 6, 8, 10]\n',
        ),
        (
            'class Manager\n'
            '    function constructor name\n'
            '        this.name = name\n'
            '    end\n'
            '    function greet\n'
            '        say "Manager {this.name} reports!"\n'
            '    end\n'
            'end\n'
            'let boss = new Manager "Alice"\n'
            'run boss.greet\n',
            'Manager Alice reports!\n',
        ),
        (
            'let status_code be 404\n'
            'match status_code\n'
            '    when 200 then say "Success"\n'
            '    when 404 then say "Not Found"\n'
            '    else say "Unknown"\n'
            'end\n',
            'Not Found\n',
        ),
        (
            emit_kadence('a{x}b"c\\d\n__INSERT_TABLE__\n').replace(D, 'Z'),
            'a{x}b"c\\d\nZ\n',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81010c_kadence.js'], tests, 'https://github.com/Down2EarthGG/Kadence-lang')
