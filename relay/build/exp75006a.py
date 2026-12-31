"""Builder module for Wave 750 Lane 06 (exp75006): Dogescript and JSL."""

import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _esc_cstr(s):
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
        elif ch == '\0':
            out.append('\\0')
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
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_dogescript(raw):
    left, right = raw.split(D)
    lines = []
    for c in _chunk(left):
        lines.append('plz process.stdout.write with "' + _esc_cstr(c) + '"\n')
    lines.append(f'plz process.stdout.write with "{D}"\n')
    for c in _chunk(right):
        lines.append('plz process.stdout.write with "' + _esc_cstr(c) + '"\n')
    return _make_source(raw, ''.join(lines), 'dogescript75006')


def emit_jsl(raw):
    left, right = raw.split(D)
    parts = ['"' + _esc_cstr(c) + '"' for c in _chunk(left)]
    parts.append(f'"{D}"')
    parts.extend('"' + _esc_cstr(c) + '"' for c in _chunk(right))
    text = 'Write(' + ' || '.join(parts) + ');\n'
    return _make_source(raw, text, 'jsl75006')


wrap = {
    'dogescript75006': emit_dogescript,
    'jsl75006': emit_jsl,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '#'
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


SPECS = {
    'dogescript75006': (
        'Dogescript',
        'Zach Bruggeman 2013 Dogescript (very/is, such/much/give, rly/but, many/next, plz/with, dis/dese, wow) / CPython WASI',
        'https://github.com/dogescript/dogescript',
        [
            (
                'such fact much n\n'
                '  rly n smallerish 1\n'
                '    give 1\n'
                '  but\n'
                '    give n times (plz fact with (n minus 1))\n'
                '  wow\n'
                'wow\n'
                'plz console.loge with (plz fact with 5)\n',
                '120\n',
            ),
            (
                'quiet block comment\n'
                'ignored text\n'
                'loud\n'
                'very sum is 0\n'
                'many i with 1 next i smallerish 4 next i more 1\n'
                '  sum is sum plus i\n'
                'wow\n'
                'plz console.loge with sum\n',
                '10\n',
            ),
            (
                'shh list length and rly/but rly branching\n'
                'very items is dis 10, 20, 30 dese\n'
                'very tag is "none"\n'
                'rly items.length is 2\n'
                '  tag is "two"\n'
                'but rly items.length bigger 2 and true\n'
                '  tag is "ok"\n'
                'but\n'
                '  tag is "other"\n'
                'wow\n'
                'plz process.stdout.write with (tag plus ":" plus items.length)\n',
                'ok:3',
            ),
            (
                emit_dogescript('D1\n"__INSERT_TABLE__"\tD2\n').replace(D, 'd6X'),
                'D1\n"d6X"\tD2\n',
            ),
        ],
        ['quiet unclosed\nplz console.loge with 1\n', 'very x is 10 over 0\nplz console.loge with x\n'],
    ),
    'jsl75006': (
        'JSL',
        'SAS Institute / JMP Scripting Language (|| concat, For/While/If/Match/Function, 1-indexed lists, matrices, Write/Show) / CPython WASI',
        'https://pldb.io/concepts/jsl.html',
        [
            (
                '// String concatenation and 1-based Substr\n'
                'a = "Hello";\n'
                'b = " ";\n'
                'c = "World";\n'
                'Write(a || b || c || "!" || "\\!N");\n',
                'Hello World!\n',
            ),
            (
                'fact = Function( {n}, {acc, i},\n'
                '  acc = 1;\n'
                '  For( i = 2, i <= n, i++, acc *= i );\n'
                '  Return( acc )\n'
                ');\n'
                'res = fact(5);\n'
                'Show(res);\n',
                'res = 120;\n',
            ),
            (
                '/* Matrix elementwise math, Sum, and Match */\n'
                'm = [1, 2, 3] * 2 + [10, 20, 30];\n'
                's = Sum(m);\n'
                'lbl = Match(s, 70, "SEVENTY", 72, "JSL", "OTHER");\n'
                'items = {"alpha", "beta", "gamma"};\n'
                'Write(lbl || ":" || Substr(items[2], 1, 2) || ":" || Char(N Items(items)));\n',
                'JSL:be:3',
            ),
            (
                emit_jsl('J1\n"__INSERT_TABLE__"\tJ2\n').replace(D, 'j6X'),
                'J1\n"j6X"\tJ2\n',
            ),
        ],
        ['x = 1 / 0;', 'Function({a}, a + missing_sym)(1);'],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp75006a.py', k], tests, ref)
