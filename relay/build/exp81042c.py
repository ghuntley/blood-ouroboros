import json

D = '__INSERT_TABLE__'
K = 'samosacjvm81042'


class Source(str):
    pass


def _esc(s):
    if not s:
        return s
    if '\\' not in s and '"' not in s and '\n' not in s and '\r' not in s and '\t' not in s:
        if all(32 <= ord(c) < 127 for c in s):
            return s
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


def dyn(d, k=K):
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def emit_samosa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Samosa putout requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'<samosa>\n("{_esc(left)}{D}{_esc(right)}") -> putout.\n</samosa>\n'
    res = Source(body)
    res.raw = raw
    res.k = K
    return res


def _slot(t):
    m = '@@SAMOSA_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        'let enc = "";\n'
        'for (let i = 0; i < d.length; i++) {\n'
        '  const c = d.charCodeAt(i);\n'
        '  if (c === 92) enc += "\\\\\\\\";\n'
        '  else if (c === 34) enc += "\\\\\\"";\n'
        '  else if (c === 10) enc += "\\\\n";\n'
        '  else if (c === 13) enc += "\\\\r";\n'
        '  else if (c === 9) enc += "\\\\t";\n'
        '  else if (c < 32 || c >= 127) enc += "\\\\x" + c.toString(16).padStart(2, "0");\n'
        '  else {\n'
        '    let j = i + 1;\n'
        '    while (j < d.length) {\n'
        '      const cc = d.charCodeAt(j);\n'
        '      if (cc === 92 || cc === 34 || cc === 10 || cc === 13 || cc === 9 || cc < 32 || cc >= 127) break;\n'
        '      j++;\n'
        '    }\n'
        '    enc += d.slice(i, j);\n'
        '    i = j - 1;\n'
        '  }\n'
        '}\n'
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n'
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        "def _esc(s):\n"
        "    if '\\\\' not in s and '\"' not in s and '\\n' not in s and '\\r' not in s and '\\t' not in s and all(32 <= ord(c) < 127 for c in s):\n"
        "        return s\n"
        "    out = []\n"
        "    for ch in s:\n"
        "        o = ord(ch)\n"
        "        if ch == '\\\\': out.append('\\\\\\\\')\n"
        "        elif ch == '\"': out.append('\\\\\"')\n"
        "        elif ch == '\\n': out.append('\\\\n')\n"
        "        elif ch == '\\r': out.append('\\\\r')\n"
        "        elif ch == '\\t': out.append('\\\\t')\n"
        "        elif o < 32 or o >= 127: out.append(f'\\\\x{o:02x}')\n"
        "        else: out.append(ch)\n"
        "    return ''.join(out)\n"
        f"print({body!r}.replace({slot!r}, _esc(d)), end='')\n"
    )


labels = {
    K: ['samosac-jvm', 'Samosa JVM language (<samosa>...</samosa>, bro declarations, let functions, (...) -> fn calls, putout/stoi/itos) / QuickJS'],
}

wrap = {K: emit_samosa}

bad = {
    K: [
        '("missing wrapper") -> putout.\n',
        '<samosa>\n(10) -> later.\nlet later(x: int) { (x) -> putout. }\n</samosa>\n',
        '<samosa>\n("abc") -> stoi.\n</samosa>\n',
    ]
}


def register(reg):
    t1 = (
        '<samosa>\n'
        '/* Default variable initializers and string concat */\n'
        'bro, j: int.\n'
        'bro, s: string.\n'
        'bro, b: boolie = yes strictor nope.\n'
        '(s + ":" + (j) -> itos + ":" + (b) -> itos_bool) -> putout.\n'
        '</samosa>\n'
    )
    # Wait: Samosa has itos(int), not itos_bool; putout accepts boolie directly!
    t1 = (
        '<samosa>\n'
        '/* Default variable initializers, strictor XOR, and putout */\n'
        'bro, j: int.\n'
        'bro, s: string.\n'
        'bro, b: boolie = yes strictor nope.\n'
        '(s + ":" + (j) -> itos) -> putout.\n'
        '(b) -> putout.\n'
        '</samosa>\n'
    )
    t2 = (
        '<samosa>\n'
        'let fact(n: int): int {\n'
        '    if (n <= 1) {\n'
        '        return 1.\n'
        '    }\n'
        '    return n * (n - 1) -> fact.\n'
        '}\n'
        'bro, i: int = 3.\n'
        'while (i > 0) {\n'
        '    ((i) -> fact) -> putout.\n'
        '    i = i - 1.\n'
        '}\n'
        '</samosa>\n'
    )
    t3 = (
        '<samosa>\n'
        'bro, n: int = ("42") -> stoi.\n'
        'bro, q: int = (n + 5) / 4.\n'
        'if (q == 11 and !!false) {\n'
        '    ("ok:" + (q) -> itos) -> putout.\n'
        '} else {\n'
        '    ("fail") -> putout.\n'
        '}\n'
        '</samosa>\n'
    )
    tests = [
        (t1, 'lawl:57005\ntrue\n'),
        (t2, '6\n2\n1\n'),
        (t3, 'ok:11\n'),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp81042c_samosa.js'], tests, 'https://github.com/souris-dev/samosac-jvm')
