D = '__INSERT_TABLE__'
KEY = 'setlerv280021'
NAME = 'Setler v2'
REF = 'https://esolangs.org/wiki/Setler_v2'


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


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['; Setler v2 wrapper\n']
    for ch in _chunk(left):
        parts.append('out "' + _esc_dq(ch) + '"\n')
    parts.append('out "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('out "' + _esc_dq(ch) + '"\n')
    parts.append('end\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = KEY
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker += '!'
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
    KEY: [
        NAME,
        'Line-indexed variable esolang with arithmetic, string slicing, jumps and I/O / CPython WASI',
    ]
}

wrap = {KEY: emit}

tests = [
    # 1. FizzBuzz (1..15) using input, modulo, parenthesized jiz, and explicit newline
    (
        'a: 0\n'
        'b: in "Count: "\n'
        'a: a + 1\n'
        'jiz (a - (b + 1)) 14\n'
        'jiz (a % 3) 9\n'
        'jiz (a % 5) 12\n'
        'out a\n'
        'jmp 15\n'
        'out "Fizz"\n'
        'jiz (a % 5) 12\n'
        'jmp 15\n'
        'out "Buzz"\n'
        'jmp 15\n'
        'end\n'
        'out "\\n"\n'
        'jmp 3\n'
        '; @input 15\n',
        '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz\n',
    ),
    # 2. Implicit line variables (a, b, h), $, #, string indexing/slicing, and unparenthesized jiz
    (
        '"Hello!"\n'
        '$ * 10 + 2\n'
        'out a{0}\n'
        'out a{1.4}\n'
        'out ":"\n'
        'out b\n'
        'out ":"\n'
        '# + 1\n'
        'jiz h - 3 11\n'
        'jmp 8\n'
        'out h\n'
        'end\n',
        'Hello:22:3',
    ),
    # 3. Booleans (true/false), jiz on false, unary minus, truncating division
    (
        'flag: false\n'
        'jiz flag 4\n'
        'out "FAIL"\n'
        'out true\n'
        'out -7 / 2\n'
        'end\n',
        'true-3',
    ),
    # 4. Wrapper round-trip with quotes, backslashes, and newlines
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]

bad = {
    KEY: [
        'out "unterminated\nend\n',
        'a: "x" + "y"\nend\n',
        'a: 1 / 0\nend\n',
        'jmp 99\n',
    ]
}


def register(reg):
    reg(KEY, 'python', ['-B', '/tools/exp80021a.py', KEY], tests, REF)
