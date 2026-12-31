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


def emit_sparc(raw):
    left, right = raw.split(D)
    data_lines = ['.section ".data"\n', '.Ltbl:\n']
    for ch in _chunk(left):
        data_lines.append('  .ascii "' + _esc_dq(ch) + '"\n')
    data_lines.append('  .ascii "' + D + '"\n')
    for ch in _chunk(right):
        data_lines.append('  .ascii "' + _esc_dq(ch) + '"\n')
    data_lines.append('.Lend:\n')
    text = (
        '.section ".text"\n'
        '.global _start\n'
        '_start:\n'
        '  mov 4, %g1\n'
        '  mov 1, %o0\n'
        '  set .Ltbl, %o1\n'
        '  mov (.Lend - .Ltbl), %o2\n'
        '  ta 8\n'
        '  mov 1, %g1\n'
        '  clr %o0\n'
        '  ta 8\n'
        + ''.join(data_lines)
    )
    return _make_source(raw, text, 'sparc67029')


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
    'sparc67029': emit_sparc,
}


SPECS = {
    'sparc67029': (
        'SPARC Assembly',
        'SPARC V8 32-bit RISC assembly with register windows (save/restore), delay slots, condition codes, and SYS_write/SYS_exit traps / CPython WASI',
        'https://rosettacode.org/wiki/Category:SPARC_Assembly',
        [
            (
                '.section ".text"\n'
                '.global _start\n'
                '_start:\n'
                '  mov 4, %g1 ! 4 is SYS_write\n'
                '  mov 1, %o0 ! 1 is stdout\n'
                '  set .msg, %o1 ! pointer to buffer\n'
                '  mov (.msgend-.msg), %o2 ! length\n'
                '  ta 8\n'
                '  mov 1, %g1 ! 1 is SYS_exit\n'
                '  clr %o0 ! return status is 0\n'
                '  ta 8\n'
                '.section ".data"\n'
                '.msg:\n'
                '  .ascii "Hello SPARC!\\n"\n'
                '.msgend:\n',
                'Hello SPARC!\n',
            ),
            (
                '! Recursive Fibonacci using SPARC register windows (save/restore)\n'
                '.section ".text"\n'
                '.global _start\n'
                '_start:\n'
                '  mov 10, %o0\n'
                '  call fib\n'
                '  nop\n'
                '  ! Format 2-digit %o0 into .buf\n'
                '  mov 10, %l1\n'
                '  udiv %o0, %l1, %l2\n'
                '  umul %l2, %l1, %l3\n'
                '  sub %o0, %l3, %l4\n'
                '  add %l2, 48, %l2\n'
                '  add %l4, 48, %l4\n'
                '  set .buf, %l0\n'
                '  stb %l2, [%l0 + 4]\n'
                '  stb %l4, [%l0 + 5]\n'
                '  mov 4, %g1\n'
                '  mov 1, %o0\n'
                '  mov %l0, %o1\n'
                '  mov 7, %o2\n'
                '  ta 8\n'
                '  mov 1, %g1\n'
                '  clr %o0\n'
                '  ta 8\n'
                'fib:\n'
                '  save %sp, -96, %sp\n'
                '  cmp %i0, 1\n'
                '  bg fib_rec\n'
                '  nop\n'
                '  mov %i0, %i0\n'
                '  ret\n'
                '  restore\n'
                'fib_rec:\n'
                '  sub %i0, 1, %o0\n'
                '  call fib\n'
                '  nop\n'
                '  mov %o0, %l0\n'
                '  sub %i0, 2, %o0\n'
                '  call fib\n'
                '  nop\n'
                '  add %l0, %o0, %i0\n'
                '  ret\n'
                '  restore\n'
                '.section ".data"\n'
                '.buf:\n'
                '  .ascii "fib=00\\n"\n',
                'fib=55\n',
            ),
            (
                '! 32-bit .word array scan with branch delay slot and ASCII output\n'
                '.section ".text"\n'
                '.global _start\n'
                '_start:\n'
                '  set .arr, %l0\n'
                '  clr %l1 ! sum\n'
                '  clr %l2 ! max\n'
                '  clr %l3 ! index\n'
                'loop:\n'
                '  cmp %l3, 4\n'
                '  bge done\n'
                '  nop\n'
                '  sll %l3, 2, %l4\n'
                '  ld [%l0 + %l4], %l5\n'
                '  add %l1, %l5, %l1\n'
                '  cmp %l5, %l2\n'
                '  ble next_it\n'
                '  nop\n'
                '  mov %l5, %l2\n'
                'next_it:\n'
                '  ba loop\n'
                '  inc %l3 ! delay slot executes before jump\n'
                'done:\n'
                '  set .out, %o1\n'
                '  add %l1, 64, %l6 ! 26 + 64 = 90 = Z\n'
                '  stb %l6, [%o1]\n'
                '  add %l2, 64, %l6 ! 11 + 64 = 75 = K\n'
                '  stb %l6, [%o1 + 1]\n'
                '  mov 4, %g1\n'
                '  mov 1, %o0\n'
                '  mov 3, %o2\n'
                '  ta 8\n'
                '  mov 1, %g1\n'
                '  clr %o0\n'
                '  ta 8\n'
                '.section ".data"\n'
                '.arr:\n'
                '  .word 3, 7, 11, 5\n'
                '.out:\n'
                '  .ascii "00\\n"\n',
                'ZK\n',
            ),
            (
                emit_sparc('a"b\'c\\d\ne\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\'c\\d\ne\nZ',
            ),
        ],
        '.section ".text"\n.global _start\n_start:\n  invalid_opcode %g0\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67029a.py', k], tests, ref)
