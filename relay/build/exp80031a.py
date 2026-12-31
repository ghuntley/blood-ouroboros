import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _whoscript_encode_piece(s):
    if not s:
        return ''
    parts = []
    buf = []

    def flush_buf():
        if buf:
            parts.append('"' + ''.join(buf) + '"')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            flush_buf()
            parts.append(f'#{o:x}')
        else:
            buf.append(ch)
    flush_buf()
    return ';'.join(parts) + ';pf'


def emit_whoscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    segs = []
    if left:
        segs.append(_whoscript_encode_piece(left))
    segs.append('"' + D + '";pf')
    if right:
        segs.append(_whoscript_encode_piece(right))
    text = '1' + ';'.join(segs)
    return _make_source(raw, text, 'whoscript80031')


def _teot_escape(s):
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


def emit_teot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('The End Of Time print() requires trailing LF')
    body = raw[:-1]
    left, right = body.split(D)
    exprs = []
    if left:
        exprs.append('"' + _teot_escape(left) + '"')
    exprs.append('"' + D + '"')
    if right:
        exprs.append('"' + _teot_escape(right) + '"')
    text = 'print(' + ' + '.join(exprs) + ')\n'
    return _make_source(raw, text, 'teot80031')


def _slot(t):
    m = '@@EXP80031_SLOT@@'
    while m in t:
        m = '@' + m + '@'
    return m


def js_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f'std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n'
    )


def py_wrap(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = _slot(t)
    body = t.replace(D, slot)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({body!r}.replace({slot!r}, d), end='')\n"
    )


labels = {
    'whoscript80031': [
        'WhoScript',
        'Stack-based esolang with normal & one-line modes, TARDIS flow, and psychic_paper I/O / QuickJS',
    ],
    'teot80031': [
        'The End Of Time',
        'Stack-based timeline esolang with reset, push/pop/stack, and if/elif/else / QuickJS',
    ],
}

wrap = {
    'whoscript80031': emit_whoscript,
    'teot80031': emit_teot,
}

bad = {
    'whoscript80031': [
        '1"unterminated',
        '# zzz\n',
        'TARDIS landing\n',
    ],
    'teot80031': [
        'var x =\n',
        'print(undefined_var)\n',
        'if 1 { print(1)\n',
    ],
}


def register(reg):
    ws_tests = [
        ('1"Hello, World!";pf', 'Hello, World!'),
        (
            '# 1\n'
            '# 5\n'
            'time_vortex\n'
            'duplicate\n'
            '# 1\n'
            'TARDIS =\n'
            'TARDIS if\n'
            'pop\n'
            'opening\n'
            'TARDIS landing\n'
            'duplicate\n'
            'pop\n'
            '*\n'
            'push\n'
            '# 1\n'
            '-\n'
            'integer\n'
            'paradox\n'
            'psychic_paper write #\n',
            '120',
        ),
        (
            '@ Normal mode TARDIS else + line jump + bitwise\n'
            '# 41\n'
            'psychic_paper write\n'
            '# 3 5\n'
            'TARDIS <\n'
            'TARDIS if\n'
            '# 42\n'
            'psychic_paper write\n'
            'TARDIS else\n'
            '# 5a\n'
            'psychic_paper write\n'
            'TARDIS landing\n'
            '# 0f 33\n'
            '&\n'
            '# 40\n'
            '|\n'
            'psychic_paper write\n',
            'ABC',
        ),
        (
            emit_whoscript('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
            'a"b\\c\nd\nZ',
        ),
    ]
    teot_tests = [
        ('print("Hello, World!")\n', 'Hello, World!\n'),
        (
            'if stack? {\n'
            '  var n = pop\n'
            '  if n == 0? {\n'
            '    print("blast off!")\n'
            '  } else? {\n'
            '    print(n)\n'
            '    push n - 1\n'
            '    reset\n'
            '  }\n'
            '} else? {\n'
            '  push 3\n'
            '  reset\n'
            '}\n',
            '3\n2\n1\nblast off!\n',
        ),
        (
            'var arr = [10, 42, 726]\n'
            'var x = arr[1] + length("abc")\n'
            'if x > 44 & !(x == 0)? {\n'
            '  print("sum=" + str(x))\n'
            '} elif x == 44? {\n'
            '  print("eq")\n'
            '} else? {\n'
            '  print("other")\n'
            '}\n',
            'sum=45\n',
        ),
        (
            emit_teot('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
            'a"b\\c\nd\nZ\n',
        ),
    ]
    reg(
        'whoscript80031',
        'qjs',
        ['--std', '--script', '/tools/exp80031a_whoscript.js'],
        ws_tests,
        'https://esolangs.org/wiki/WhoScript',
    )
    reg(
        'teot80031',
        'qjs',
        ['--std', '--script', '/tools/exp80031a_teot.js'],
        teot_tests,
        'https://esolangs.org/wiki/The_End_Of_Time',
    )
