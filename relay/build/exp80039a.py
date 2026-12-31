D = '__INSERT_TABLE__'
K = 'putlines80039'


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


def emit_putlines(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print "' + _esc_dq(left) + '"\n')
    parts.append('print "' + D + '"\n')
    if right:
        parts.append('print "' + _esc_dq(right) + '"\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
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


labels = {
    K: ['Putlines', 'Line-indexed self-modifying imperative esolang (Runlines, Swaplines, Setline, print) / QuickJS'],
}

wrap = {K: emit_putlines}

bad = {
    K: [
        'print "unterminated\n',
        'Runlines 1 to 99\n',
        'Setline 1 to print "hi"\n',
        'unknown_command 42\n',
    ]
}


def register(reg):
    tests = [
        (
            'not:\n'
            'out = 1-a\n'
            'nnot:\n'
            'and:\n'
            'out = a*b\n'
            'nand:\n'
            'input1 = 1\n'
            'input2 = 0\n'
            'a = input1\n'
            'Runlines not to nnot\n'
            'not1 = out\n'
            'a = input2\n'
            'Runlines not to nnot\n'
            'not2 = out\n'
            'a = not1\n'
            'b = not2\n'
            'Runlines and to nand\n'
            'last = out\n'
            'a = last\n'
            'Runlines not to nnot\n'
            'print out\n',
            '1',
        ),
        (
            'Swaplines 2 and 5\n'
            'print a\n'
            'a = a+1 #run second, caused by Swap line\n'
            'a = 10 #run first, caused by Swap line\n'
            'Swaplines 4 and 3\n'
            'Setline 7 to { print "!" }\n'
            'print "?"\n',
            '11!',
        ),
        (
            'a = 4\n'
            'loop:\n'
            'print a; print "-"\n'
            'a = a - 1\n'
            'Runlines loop+(1-(a/a)) to 2+3*(a/a)\n'
            'print "go"\n',
            '4-3-2-1-go',
        ),
        (
            emit_putlines('a"b\\c\td#e;f\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\td#e;f\nZ',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80039a_putlines.js'], tests, 'https://esolangs.org/wiki/Putlines')
