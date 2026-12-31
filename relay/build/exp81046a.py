D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_chika(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    segs = raw.split('"')
    parts = []
    for idx, seg in enumerate(segs):
        if idx > 0:
            parts.append(r'\"')
        if seg or D in seg:
            parts.append('"' + seg + '"')
    if not parts:
        parts.append('""')
    code = '(print ' + ' '.join(parts) + ')'
    return _make_source(raw, code, 'chika81046')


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


wrap = {
    'chika81046': emit_chika,
}

_CHIKA_CTRL1 = (
    '// Forward function call, dynamic bindings, and typed ints\n'
    '(print (fib 10i) " " (do a= + b= 10 c= 5 (a b c)) " " (+ 155w 200) \\nl)\n'
    '(fn fib n (if (< n 3) 1i (+ (fib (- n 1)) (fib (- n 2)))))\n'
)

_CHIKA_CTRL2 = (
    '(fn sum-tail acc v\n'
    '  (if (= (len v) 0)\n'
    '    (val acc)\n'
    '    (recur (+ acc (nth 0 v)) (sect v))))\n'
    '(print (sum-tail 0w [10 20 30 40]) ":" (+ (.. [1 2 3]) (.. [4 5 6])) ":" (case 2 1 "one" 2 "two" "other") \\nl)\n'
)

_CHIKA_CTRL3 = (
    '/* Inline functions, iteration, and extended binding */\n'
    '(print (do x= 10 (do x= 20 (+ .x x))) "|" (loop 0 5 +) "|" (loop 0 5 10 +) "|" '
    '(.. (map {# 12 3} [+ -])) "|" (.. (for str [\\a \\b] [1 2])) \\nl)\n'
)

SPECS = {
    'chika81046': (
        'Chika',
        'S-expression stack-VM language with typed ints, recur, and dynamic bindings / CPython WASI',
        'https://github.com/phunanon/Chika',
        [
            (_CHIKA_CTRL1, '55 15 355\n'),
            (_CHIKA_CTRL2, '100:21:two\n'),
            (_CHIKA_CTRL3, '30|10|35|159|a1a2b1b2\n'),
            (
                emit_chika('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '(print "unclosed)',
            '(print "ok"',
            '(print (/ 10 0))',
            '(print (no_such_fn 1))',
            '// comment only\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81046a.py', k], tests, ref)
