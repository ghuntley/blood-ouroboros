import json

D = '__INSERT_TABLE__'
K = 'human8180050'


class Source(str):
    pass


def _esc(s):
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


def emit_human81(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['Start, "Main".\n']
    if left:
        parts.append(f'Print, "{_esc(left)}"\n')
    parts.append(f'Print, "{D}"\n')
    if right:
        parts.append(f'Print, "{_esc(right)}"\n')
    parts.append('End.\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@H81_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )


labels = {
    K: [
        'Human-81',
        'Structured imperative/functional esolang (Start/End, Print, When, While, Set, Add, Subtract, Return, do) / QuickJS',
    ],
}

wrap = {K: emit_human81}

bad = {
    K: [
        'Start, "Main".\nPrint, "unterminated\nEnd.\n',
        'Start, "Main".\nAdd 1 to missing.\nEnd.\n',
        'Start, "Main".\nBogus statement.\nEnd.\n',
        'Start, "Main".\nPrint, "no end"\n',
    ]
}


def register(reg):
    tests = [
        (
            'Start, "Main".\n'
            ' Set a to 1.\n'
            ' Set b to 0.\n'
            ' When a isn\'t b and a xor b,\n'
            '  Print, "OK\\n"\n'
            ' End.\n'
            ' When a nor b,\n'
            '  Print, "BAD"\n'
            ' End.\n'
            'End.\n',
            'OK\n',
        ),
        (
            'Start, "Main".\n'
            ' Set a to 6.\n'
            ' Set b to 7.\n'
            ' Set result to 0.\n'
            ' While b isn\'t 0,\n'
            '  subtract 1 from b.\n'
            '  Add a to result.\n'
            ' End.\n'
            ' Print, result\n'
            'End.\n',
            '42',
        ),
        (
            'Start, "Main".\n'
            ' Start,"Fractorial" with n.\n'
            '  When n is 1,\n'
            '   return 1.\n'
            '  End.\n'
            '  # n * Frac(n-1)\n'
            '  set local n2 to n\n'
            '  subtract 1 from n2\n'
            '  return do Multiplication with n, do Fractorial with n2.\n'
            ' End.\n'
            ' Start, "Multiplication" with a,b.\n'
            '  Set local result to 0.\n'
            '  While b isn\'t 0,\n'
            '   subtract 1 from b.\n'
            '   Add a to result.\n'
            '  End.\n'
            '  Return result.\n'
            ' End.\n'
            ' Print, do Fractorial with 5\n'
            'End.\n',
            '120',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp80050a_human81.js'], tests, 'https://esolangs.org/wiki/Human-81')
