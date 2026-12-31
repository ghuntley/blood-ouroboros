D = '__INSERT_TABLE__'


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


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def emit_patience(raw):
    left, right = raw.split(D)
    parts = ['{']
    for ch in _chunk(left):
        parts.append('print "' + _esc_dq(ch) + '"; ')
    parts.append('print "' + D + '"; ')
    for ch in _chunk(right):
        parts.append('print "' + _esc_dq(ch) + '"; ')
    parts.append('};')
    return _make_source(raw, ''.join(parts), 'patience80037')


def emit_nonsense(raw):
    left, right = raw.split(D)
    parts = ['!']
    for ch in _chunk(left):
        parts.append('"' + _esc_dq(ch) + '"p')
    parts.append('"' + D + '"p')
    for ch in _chunk(right):
        parts.append('"' + _esc_dq(ch) + '"p')
    parts.append('?')
    return _make_source(raw, ''.join(parts), 'nonsense80037')


def _befunge_push_byte(b):
    if 0 <= b <= 9:
        return str(b)
    if b <= 81:
        q, r = divmod(b, 9)
        return f'{q}9*' + (f'{r}+' if r else '')
    rem = b - 81
    q, r = divmod(rem, 9)
    if q == 0:
        return f'99*{r}+'
    return f'99*{q}9*' + (f'{r}+' if r else '') + '+'


def _befunge_emit_str(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        if 32 <= ord(s[i]) <= 126 and s[i] != '"':
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != '"':
                j += 1
            run = s[i:j]
            if len(run) >= 4:
                out.append('0"' + run[::-1] + '">:#,_')
            else:
                for ch in run:
                    out.append(_befunge_push_byte(ord(ch)) + ',')
            i = j
        else:
            out.append(_befunge_push_byte(ord(s[i])) + ',')
            i += 1
    return ''.join(out)


def emit_befunge(raw):
    left, right = raw.split(D)
    left_code = _befunge_emit_str(left)
    right_code = _befunge_emit_str(right)
    row0 = left_code + '0>:2g:1-v'
    row1 = (' ' * len(left_code)) + ' ^   +1,_$$' + right_code + '@'
    row2 = D + '\x01'
    return _make_source(raw, row0 + '\n' + row1 + '\n' + row2, 'befungeidx80037')


def _is_paren_balanced(s):
    depth = 0
    for ch in s:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def emit_xexload(raw):
    left, right = raw.split(D)
    if not (_is_paren_balanced(left) and _is_paren_balanced(right)):
        raise ValueError('X-EX.Load inP_Load wrapper requires balanced parentheses outside table')
    text = f'({left})S({D})S({right})S'
    return _make_source(raw, text, 'xexload80037')


def emit_86bytes(raw):
    if '\x00' in raw:
        raise ValueError('86 bytes cannot contain NUL byte in literal output')
    return _make_source(raw, '"' + raw, 'bytes8680037')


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
    'patience80037': emit_patience,
    'nonsense80037': emit_nonsense,
    'befungeidx80037': emit_befunge,
    'xexload80037': emit_xexload,
    'bytes8680037': emit_86bytes,
}

SPECS = {
    'patience80037': (
        'Patience',
        'Queue-based esolang with 7 types, functionals, queue(n), casts and if/else / CPython WASI',
        'esolangs.org/wiki/Patience',
        'python',
        ['-B', '/tools/exp80037a.py', 'patience80037'],
        [
            (
                '{if queue(1) < 5: (queue(0)); '
                'if queue(1) < 5: (print str(queue(1)) + ":"); '
                'if queue(1) < 5: (queue(1) + 1);}; 0;',
                '0:1:2:3:4:',
            ),
            (
                '{if queue(1) / 15 * 15 == queue(1): (print "Fizzbuzz") '
                'else if queue(1) / 5 * 5 == queue(1): (print "Buzz") '
                'else if queue(1) / 3 * 3 == queue(1): (print "Fizz") '
                'else (print queue(1)); '
                'if queue(1) < 6: (queue(0)); '
                'if queue(1) < 6: (print ","); '
                'if queue(1) < 6: (queue(1) + 1);}; 1;',
                '1,2,Fizz,4,Buzz,Fizz',
            ),
            (
                '{print {5;} == {5;}; print "/"; '
                'print {3+2;} == {5;}; print "/"; '
                'print "ab" in {"x", "ab",};};',
                'true/false/true',
            ),
            (
                emit_patience('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '{1 + "bad";};',
    ),
    'nonsense80037': (
        'Nonsense',
        'Forth-inspired stack esolang with arithmetic, strings, ix..yX..YeX..Y, wx..yX..Y and b/f jumps / CPython WASI',
        'esolangs.org/wiki/Nonsense',
        'python',
        ['-B', '/tools/exp80037a.py', 'nonsense80037'],
        [
            (
                '!0wx<16yX15sixm=0yX."Fizzbuzz"Y5sixm=0yX."Buzz"Y3sixm=0yX."Fizz"YeX.Y1AY0Mr?',
                'FizzbuzzBuzzFizz12Fizz4Buzz5Fizz78FizzBuzz1011Fizz1314FizzbuzzBuzzFizz',
            ),
            (
                '!6 7 M p "!" p ?',
                '42!',
            ),
            (
                '!5ix>3yX."HI"YeX."LO"Y100A p?',
                'HI105',
            ),
            (
                emit_nonsense('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '!1A?',
    ),
    'befungeidx80037': (
        'Befunge/index.php',
        '2D Befunge-93 variant adding instruction X to run the stack as a Brainfuck subprogram / QuickJS WASI',
        'esolangs.org/wiki/Befunge/index.php',
        'qjs',
        ['--std', '--script', '/tools/exp80037a_befungeidx80037.js'],
        [
            (
                '67*.@',
                '42 ',
            ),
            (
                '"++++++[>++++++++++<-]>+++++."X',
                'A',
            ),
            (
                '>91+,"!dlroW ,olleH">:#,_@',
                '\nHello, World!',
            ),
            (
                emit_befunge('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '"["X',
    ),
    'xexload80037': (
        'X-EX.Load',
        'Underload subsets (inP_Load, P_Load, W_Load, C_Load) with subset-specific combinators / CPython WASI',
        'esolangs.org/wiki/X-EX.Load',
        'python',
        ['-B', '/tools/exp80037a.py', 'xexload80037'],
        [
            (
                '(ab)-S',
                '(ab)ab',
            ),
            (
                '@P_Load\n(xy)-S',
                'xyxy',
            ),
            (
                '@W_Load\n_H_i~SS',
                'Hi',
            ),
            (
                '@C_Load\nok;:*S',
                'okok',
            ),
            (
                emit_xexload('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        ':S',
    ),
    'bytes8680037': (
        '86 bytes',
        'Total 1-instruction Brainfuck-hosted esolang (" prints rest verbatim; else BF cipher loop) / QuickJS WASI',
        'esolangs.org/wiki/86_bytes',
        'qjs',
        ['--std', '--script', '/tools/exp80037a_bytes8680037.js'],
        [
            (
                '"Hello, World!',
                'Hello, World!',
            ),
            (
                '?Hello, World!',
                '\x1eeflm,-WXrsde\x00',
            ),
            (
                '!ABC',
                '\x00BC\x00',
            ),
            (
                emit_86bytes('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
