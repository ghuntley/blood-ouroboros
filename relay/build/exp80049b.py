import json

D = '__INSERT_TABLE__'
K = 'qooookalan80049'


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
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def emit_qoo(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'out "{_esc(left)}{D}{_esc(right)}", end=""\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@QOO_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        "const esc = d.replace(/\\\\/g, '\\\\\\\\').replace(/\"/g, '\\\\\"')"
        ".replace(/\\n/g, '\\\\n').replace(/\\r/g, '\\\\r').replace(/\\t/g, '\\\\t');\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"')"
        ".replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({body!r}.replace({slot!r}, esc), end='')\n"
    )


labels = {
    K: [
        'QOO-OOKALAN',
        'Python-derived symbolic esolang (# reverse line, a..b/a>b, %%, @, ~b,c, out, =reg, !, ~/`/^, arr\\i, paren-free calls) / Python WASI',
    ]
}

wrap = {K: emit_qoo}

bad = {
    K: [
        '',
        '=5\n="wrong_type"\n',
        '3*x\nout x\n',
        'out undefined_var_xyz\n',
    ]
}


def register(reg):
    tests = [
        (
            '=5\n'
            'out +5\n'
            '=!\n'
            '="ab"\n'
            'out +"c"\n'
            'out ~10, `10, ^7\n',
            '10\nabc\n11 9 1\n',
        ),
        (
            '# out total; total = sum(i for i @ 1..10 if i%%2)\n'
            's = "abcdef"\n'
            'out s~2,4\n',
            '20\nbcd\n',
        ),
        (
            'arr = [10, 20, 30, 40]\n'
            '3*x; out 2x + arr\\1\n'
            '15#4|5&out "div5"\n',
            '26\ndiv5\n',
        ),
        (
            '|math\n'
            'for k @ 2>5:\n'
            '    out k, math.factorial(k)\n',
            '2 2\n3 6\n4 24\n',
        ),
    ]
    reg(
        K,
        'python',
        ['-B', '/tools/exp80049b_qooookalan.py'],
        tests,
        'https://esolangs.org/wiki/QOO-OOKALAN',
    )
