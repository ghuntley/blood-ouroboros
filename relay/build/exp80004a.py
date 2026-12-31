D = '__INSERT_TABLE__'

class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _escape_qg_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for i in range(0, len(left), 8192):
        parts.append('"' + _escape_qg_str(left[i:i + 8192]) + '"')
    parts.append('"' + D + '"')
    for i in range(0, len(right), 8192):
        parts.append('"' + _escape_qg_str(right[i:i + 8192]) + '"')
    prog = '"".join([' + ','.join(parts) + '])\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'quantumgolf80004': [
        'QuantumGolf',
        'QuantumGolf (QOO-OOKALAN golf extension: implicit output, ~n/`n/^n, s~b,c, a#b|c, =>, # reverse) / CPython WASI',
    ],
}

wrap = {'quantumgolf80004': emit}

tests = {
    'quantumgolf80004': [
        (
            'x = 4\ny = (z = 5) + 3x\n~y + `z + ^7\n',
            '23',
        ),
        (
            's = 0\nfor i @ 1..10:\n    if i%%3 or i%%5:\n        s += i\nout s\n14#5|7&"none"\n',
            '23\n7',
        ),
        (
            'def tag(s, prefix):\n    if prefix == !:\n        prefix = "QG:"\n    return prefix + s~2,5\nf = n => ~n * 2\narr = [10, f 4, 30]\n# out tag "Quantum", "!"; out arr\\1\n',
            '10\n!uant\n',
        ),
        (
            '|math\n=5\nout +7\n10*k; r = 2k + math.factorial 4\n~r += 6~\nr\n',
            '12\n50',
        ),
    ],
}

bad = {
    'quantumgolf80004': [
        'x = undeclared_ident + 1\n',
        'out "unterminated\n',
        '=5\n="wrong_type"\n',
    ],
}


def register(reg):
    reg(
        'quantumgolf80004',
        'python',
        ['-B', '/tools/exp80004a.py', 'quantumgolf80004'],
        tests['quantumgolf80004'],
        'https://esolangs.org/wiki/QuantumGolf',
    )
