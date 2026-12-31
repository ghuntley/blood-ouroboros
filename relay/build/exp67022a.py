"""Builder module for Wave 670 Lane 22 (exp67022): ARC processor."""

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


def emit_arc(raw):
    left, right = raw.split(D)
    data_lines = ['.data\n']
    syms = []
    idx = 0
    for c in _chunk(left):
        data_lines.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data_lines.append(f'.equ l{idx}, . - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1
    data_lines.append(f'ctbl: .ascii "{D}"\n')
    data_lines.append('.equ ltbl, . - ctbl\n')
    syms.append(('ctbl', 'ltbl'))
    for c in _chunk(right):
        data_lines.append(f'c{idx}: .ascii "{_esc_cstr(c)}"\n')
        data_lines.append(f'.equ l{idx}, . - c{idx}\n')
        syms.append((f'c{idx}', f'l{idx}'))
        idx += 1

    text_lines = ['.text\n', '.global _start\n', '_start:\n']
    for cs, ls in syms:
        text_lines.append('  mov r8, 64\n')
        text_lines.append('  mov r0, 1\n')
        text_lines.append(f'  mov r1, @{cs}\n')
        text_lines.append(f'  mov r2, {ls}\n')
        text_lines.append('  trap0\n')
    text_lines.append('  mov r8, 93\n')
    text_lines.append('  mov r0, 0\n')
    text_lines.append('  trap0\n')
    return _make_source(raw, ''.join(data_lines + text_lines), 'arc67022')


wrap = {
    'arc67022': emit_arc,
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
    'arc67022': (
        'ARC processor',
        'Argonaut RISC Core (ARCompact/ARCv2 GNU as + Linux trap0 ABI) with r0..r31, lp zero-overhead hardware loops and brcc / CPython WASI',
        'https://pldb.io/concepts/arc-isa.html',
        [
            # 1. ARC zero-overhead hardware loop (lp_count + lp) + ldb/stb uppercase transform + trap0 sys_write
            (
                '.data\n'
                'msg: .ascii "hello arc\\n"\n'
                '.equ len, . - msg\n'
                '.text\n'
                '.global _start\n'
                '_start:\n'
                '  mov r3, @msg\n'
                '  mov lp_count, 5\n'
                '  lp loop_end\n'
                '  ldb r4, [r3]\n'
                '  sub r4, r4, 32\n'
                '  stb r4, [r3]\n'
                '  add r3, r3, 1\n'
                'loop_end:\n'
                '  mov r8, 64\n'
                '  mov r0, 1\n'
                '  mov r1, @msg\n'
                '  mov r2, len\n'
                '  trap0\n'
                '  mov r8, 93\n'
                '  mov r0, 0\n'
                '  trap0\n',
                'HELLO arc\n',
            ),
            # 2. .lcomm .bss buffer, .word array, bl/blink subroutine, brlt compare-and-branch, mpy
            (
                '.data\n'
                'vals: .word 6, 7, 1\n'
                '.bss\n'
                '.lcomm outbuf, 2\n'
                '.text\n'
                '.global _start\n'
                'calc:\n'
                '  ld r1, [r0]\n'
                '  ld r2, [r0, 4]\n'
                '  mpy r3, r1, r2\n'
                '  mov r0, r3\n'
                '  j [blink]\n'
                '_start:\n'
                '  mov r0, @vals\n'
                '  bl calc\n'
                '  brlt r0, 40, fail\n'
                '  mov r4, 52\n'
                '  stb r4, [@outbuf]\n'
                '  mov r4, 50\n'
                '  stb r4, [@outbuf, 1]\n'
                '  mov r8, 64\n'
                '  mov r0, 1\n'
                '  mov r1, @outbuf\n'
                '  mov r2, 2\n'
                '  trap0\n'
                'fail:\n'
                '  mov r8, 93\n'
                '  mov r0, 0\n'
                '  trap0\n',
                '42',
            ),
            # 3. %r register prefix, backtick statement separator, push_s/pop_s, breq
            (
                '.data\n'
                'ok: .ascii "OK"\n'
                'no: .ascii "NO"\n'
                '.text\n'
                '.global _start\n'
                '_start:\n'
                '  mov %r4, 9 ` push_s %r4 ` pop_s %r5\n'
                '  asl %r5, %r5, 1\n'
                '  breq %r5, 18, good\n'
                '  mov %r1, @no\n'
                '  b emit\n'
                'good:\n'
                '  mov %r1, @ok\n'
                'emit:\n'
                '  mov %r8, 64 ` mov %r0, 1 ` mov %r2, 2 ` trap0\n'
                '  mov %r8, 93 ` mov %r0, 0 ` trap0\n',
                'OK',
            ),
            (
                emit_arc('a"b\\c\nd\n__INSERT_TABLE__').replace(D, 'Z'),
                'a"b\\c\nd\nZ',
            ),
        ],
        '.text\n.global _start\n_start:\n  bogus_arc r0, 1\n',
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp67022a.py', k], tests, ref)
