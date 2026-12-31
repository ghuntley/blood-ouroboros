D = '__INSERT_TABLE__'
K = 'msg80051'


class Source(str):
    pass


def _emit_chunks(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        end = min(i + 65536, n)
        chunk = s[i:end]
        nl_pos = chunk.find('\n')
        while nl_pos != -1:
            line = chunk[:nl_pos].rstrip(' \t')
            if "'" in line:
                end = i + nl_pos
                if end == i:
                    end = i + 1
                chunk = s[i:end]
                break
            nl_pos = chunk.find('\n', nl_pos + 1)
        out.append("main 'passon stdout '" + chunk + "'' stdout\n")
        i = end
    return ''.join(out)


def emit_msg(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [
        _emit_chunks(left),
        "main 'passon stdout '" + D + "'' stdout\n",
        _emit_chunks(right),
        "main 'passon engineer 'exit' '\n",
    ]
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
    K: ['MSG', 'Message-passing objects, wires (stdin/stdout/stderror), create/passon/wire/delete/exit / CPython WASI'],
}

wrap = {K: emit_msg}

bad = {
    K: [
        "main 'passon ghost 'hi' '\n",
        "main 'create tmp'\nmain 'passon engineer 'delete tmp' '\ntmp 'passon stdout 'x' '\n",
        "main 'create a'\nmain 'create b'\na 'passon b 'hi' ' missing_wire\n",
        "main 'passon stdout 'unclosed\n",
    ],
}

TESTS = [
    (
        "main 'passon stdout 'Hello, world!' '\n"
        "main 'passon engineer 'exit' '\n",
        "Hello, world!",
    ),
    (
        "main 'create nodeA'\n"
        "main 'create nodeB'\n"
        "main 'passon engineer 'wire w1 main nodeA' '\n"
        "main 'passon engineer 'wire w2 nodeA nodeB' '\n"
        "main 'passon engineer 'wire w3 nodeB stdout' '\n"
        "main 'passon nodeA 'passon nodeB 'passon stdout 'routed:42\n''' ' w1\n"
        "main 'passon engineer 'exit' '\n"
        "main 'passon stdout 'unreachable' '\n",
        "routed:42\n",
    ),
    (
        "main 'create worker'\n"
        "main 'passon engineer 'wire w1 main worker' '\n"
        "main 'passon engineer 'wire w2 worker stdout' '\n"
        "worker 'passon stdout 'step1;' ' w1\n"
        "main 'passon engineer 'delete worker' '\n"
        "main 'create worker'\n"
        "main 'passon engineer 'wire w3 main worker' '\n"
        "main 'passon engineer 'wire w4 worker stdout' '\n"
        "worker 'passon stdout 'step2' ' w4\n"
        "main 'passon engineer 'exit' '\n",
        "step1;step2",
    ),
    (
        emit_msg('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
        'a"b\\c\nd\nZ',
    ),
]


def register(reg):
    reg(K, 'python', ['-B', '/tools/exp80051a.py', K], TESTS, 'esolangs.org/wiki/MSG')
