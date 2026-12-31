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


def emit_um8(raw):
    # Halting Cat UM8 program (0..21) followed by '!' delimiter and raw stdin payload:
    # 0..3:   936A       mem[3]=0 (exit); pc=4
    # 4..6:   942        c=4
    # 7..10:  9C6A       mem[12]=4; pc=13
    # 11..12: 64         swap a,b; putchar(b)
    # 13..21: 9A292516A  c=10; a=2; b=getchar(); if(b) a=10; swap a,b; pc=b+1
    assert D in raw
    text = '936A9429C6A649A292516A!' + raw
    return _make_source(raw, text, 'um880024')


def emit_mice(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('Output the text "' + _esc_dq(ch) + '".\n')
    parts.append('Output the text "' + D + '".\n')
    for ch in _chunk(right):
        parts.append('Output the text "' + _esc_dq(ch) + '".\n')
    return _make_source(raw, ''.join(parts), 'mice80024')


def emit_cath(raw):
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('out@ = "' + _esc_dq(ch) + '"\n')
    parts.append('out@ = "' + D + '"\n')
    for ch in _chunk(right):
        parts.append('out@ = "' + _esc_dq(ch) + '"\n')
    return _make_source(raw, ''.join(parts), 'cath80024')


def emit_frm(raw):
    left, right = raw.split(D)
    parts = []
    idx = 0
    for ch in _chunk(left):
        parts.append(f'string s{idx}="' + _esc_dq(ch) + f'";\nprint s{idx};\n')
        idx += 1
    parts.append(f'string s{idx}="' + D + f'";\nprint s{idx};\n')
    idx += 1
    for ch in _chunk(right):
        parts.append(f'string s{idx}="' + _esc_dq(ch) + f'";\nprint s{idx};\n')
        idx += 1
    return _make_source(raw, ''.join(parts), 'frm80024')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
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


wrap = {
    'um880024': emit_um8,
    'mice80024': emit_mice,
    'cath80024': emit_cath,
    'frm80024': emit_frm,
}

SPECS = {
    'um880024': (
        'UM8',
        '14-opcode (0..D) 3-register self-modifying hex VM with bitwise NAND and shifts / QuickJS',
        'https://esolangs.org/wiki/UM8',
        'qjs',
        ['--std', '--script', '/tools/exp80024a_um8.js'],
        [
            # 1. Spec Hello World program
            (
                '9169BDD6496D2163D2163D2163D216364962163DD2163DD64962163D'
                'D2163DD64962163DDDD216364952163D2163DD6498DD6495D2163DDD'
                '216364962163DDDD21636497DD2163D2163D64962163DD2163DD6496'
                'D2163D2163DD6498D2163D21636495D64',
                ',ello, World!\n',
            ),
            # 2. Self-modifying NAND + shifts + indirect store computing "UM8\n"
            (
                '9062329ADDD6369C890623295632906364'
                '906902'
                '90623299DDD6369C890623295632906364'
                '97DDD649A640',
                'UM8\n',
            ),
            # 3. Stdin getchar (5) + shift right (C) + indirect lookup (7: a=[pc+c+1]) + shift left (D)
            (
                '56C649527DD640D!A',
                ' 4',
            ),
            # 4. Wrapper round-trip
            (
                emit_um8('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            '!no_hex_program',
            '91B36A',
            '1906A',
        ],
    ),
    'mice80024': (
        'MICE',
        'MICE Interprets Concise English imperative language with variables, arithmetic, While/If, and subroutines / CPython WASI',
        'https://esolangs.org/wiki/MICE',
        'python',
        ['-B', '/tools/exp80024a.py', 'mice80024'],
        [
            (
                'Create a variable called lastnum with the value of 1.\n'
                'Create a variable called verylastnum with the value of 0.\n'
                'Create a variable called howmany with the value of 7.\n'
                'Subtract 2 from howmany.\n'
                'Output the text "0, 1".\n'
                'While the variable howmany is greater than the number 0, then do the following:\n'
                'Create a variable called sum with the value of the variable lastnum plus the variable verylastnum.\n'
                'Create a variable called verylastnum with the value of the variable lastnum.\n'
                'Create a variable called lastnum with the value of the variable sum.\n'
                'Output the text ", " and the variable sum.\n'
                'Subtract 1 from howmany.\n'
                'Then end the block.\n'
                'Output a newline.\n',
                '0, 1, 1, 2, 3, 5, 8\n',
            ),
            (
                'Create a variable called itr with the value of 3.\n'
                'Create a variable called limit with the value of 12.\n'
                'Output the number 2.\n'
                'While the variable itr is less than the variable limit, then do the following:\n'
                'Create a variable called remndr with the value of the variable itr remainder 2.\n'
                'If the variable remndr is not equal to the number 0, then do the following:\n'
                'Output the text ", " and the variable itr.\n'
                'Then end the block.\n'
                'Add 1 to itr.\n'
                'Then end the block.\n'
                'Output a newline.\n',
                '2, 3, 5, 7, 9, 11\n',
            ),
            (
                'Create a variable called acc with the value of 3.\n'
                'Create a subroutine called step that does the following:\n'
                'Multiply acc by 4.\n'
                'Add 2 to acc.\n'
                'Then end the block.\n'
                'Perform the subroutine step.\n'
                'Raise acc to the 2 power.\n'
                'Output the text "Res=" and the variable acc and a newline.\n',
                'Res=196\n',
            ),
            (
                emit_mice('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'Output the variable missing_var.\n',
            'While true, then do the following:\nOutput the text "x".\n',
        ],
    ),
    'cath80024': (
        'Cath',
        'Mathematical tick/once reactive language (-> tick, = once, {cond, ...}, factorials, $ lists, # strings, out@) / CPython WASI',
        'https://esolangs.org/wiki/Cath',
        'python',
        ['-B', '/tools/exp80024a.py', 'cath80024'],
        [
            (
                'x = 0\n'
                'sum = 0\n'
                '{x < 5, sum -> sum + x; x -> x + 1\n'
                '{else out@ = "S=" + sum + "\\n"\n',
                'S=10\n',
            ),
            (
                'xs$ = [2, 3, 5]\n'
                'xs$.append(7)\n'
                'xs$.set(1, 4)\n'
                'a = xs$.get(0) + xs$.get(1) + xs$.get(3)\n'
                'f = 5! // xs$.len()\n'
                'd = 6!!\n'
                'out@ = a + ":" + f + ":" + d + "\\n"\n',
                '13:30:48\n',
            ),
            (
                'i = 1\n'
                'step() = {i <= 3, out@ -> i; i -> i + 1:step()\n'
                'step()\n',
                '123',
            ),
            (
                emit_cath('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'bad = [1, 2, 3]\n',
            'x = out@\n',
            'in@ = 5\n',
        ],
    ),
    'frm80024': (
        'FRM',
        'Forced Runtime Manipulation (%-N old -> new line mutation, @execute, revert check, stack, typed/untyped vars) / CPython WASI',
        'https://esolangs.org/wiki/FRM',
        'python',
        ['-B', '/tools/exp80024a.py', 'frm80024'],
        [
            (
                '<T>anyvar="something";\n'
                '%-1 <T> -> string;\n'
                '%-2 "something" -> "Hello, World!";\n'
                '@execute\n'
                '<T>novar="";\n'
                '%-1 <T> -> string;\n'
                '%-2 "" -> ".";\n'
                '@execute\n'
                'push novar;\n'
                '%-1 push -> pop;\n'
                '%-2 novar -> anyvar;\n'
                '%-3 pop -> print;\n'
                '@execute\n',
                'Hello, World!',
            ),
            (
                'thisisaline="line";\n'
                '%-1 this -> string ;\n'
                '%-2 isaline -> line;\n'
                '@execute\n'
                '%-4 line -> line2;\n'
                '@execute\n'
                'print thisisaline + "|" + line + "|" + line2;\n',
                'line|line|line',
            ),
            (
                'int acc=3;\n'
                '%-1 3 -> acc * 4 + 2;\n'
                '@execute\n'
                'push acc;\n'
                'pop res;\n'
                'print res;\n',
                '14',
            ),
            (
                emit_frm('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            'int x=5;\n%-1 x -> dummy;\n%-2 dummy -> x;\n@execute\n',
            'print missingVar;\n',
            'pop emptyStack;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
