import json

D = '__INSERT_TABLE__'
K = 'riscv64014'


class Source(str):
    pass


def _esc(s):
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


def _chunks(s, size=65536):
    if not s:
        return []
    return [s[i:i + size] for i in range(0, len(s), size)]


def emit_riscv(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = [
        '.section .text\n',
        '.globl _start\n',
        '_start:\n',
        '  addi a7, x0, 64\n',
        '  addi a0, x0, 1\n',
        '  la a1, msg_start\n',
        '  la a2, msg_end\n',
        '  sub a2, a2, a1\n',
        '  ecall\n',
        '  addi a7, x0, 93\n',
        '  addi a0, x0, 0\n',
        '  ecall\n',
        '.section .data\n',
        'msg_start:\n',
    ]
    for ch in _chunks(left):
        parts.append(f'  .ascii "{_esc(ch)}"\n')
    parts.append(f'  .ascii "{D}"\n')
    for ch in _chunks(right):
        parts.append(f'  .ascii "{_esc(ch)}"\n')
    parts.append('msg_end:\n')
    res = Source(''.join(parts))
    res.raw = raw
    res.k = K
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"const d = '__INSERT_TABLE__';\nstd.out.puts({json.dumps(body)}.split({json.dumps(m)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    m = '__TBL__'
    while m in t:
        m += '_'
    body = t.replace(D, m)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({m!r}, d), end='')\n"


labels = {
    K: ['RISC-V', 'RISC-V RV64I assembly with registers, branches, memory load/store, and Linux ecall / QuickJS'],
}

wrap = {K: emit_riscv}

bad = {
    K: [
        '.section .data\nmsg: .ascii "no text"\n',
        '.section .text\n_start:\n  bogus_op x1, x2, x3\n',
        '.section .text\n_start:\n  addi t0, x0, 5\n  div t1, t0, x0\n',
    ]
}


def register(reg):
    tests = [
        (
            '.text\n'
            '.globl _start\n'
            '_start:\n'
            '  addi a7, x0, 64\n'
            '  addi a0, x0, 1\n'
            '  la a1, message\n'
            '  addi a2, x0, 14\n'
            '  ecall\n'
            '  addi a7, x0, 93\n'
            '  addi a0, x0, 0\n'
            '  ecall\n'
            '.data\n'
            'message:\n'
            '  .string "Hello, world!\\n"\n',
            'Hello, world!\n',
        ),
        (
            '.section .text\n'
            '.globl _start\n'
            '_start:\n'
            '  li t0, 1\n'
            '  li t1, 10\n'
            '  li t2, 0\n'
            'sum_loop:\n'
            '  add t2, t2, t0\n'
            '  addi t0, t0, 1\n'
            '  ble t0, t1, sum_loop\n'
            '  mv a0, t2\n'
            '  li a7, 1\n'
            '  ecall\n'
            '  li a0, 10\n'
            '  li a7, 11\n'
            '  ecall\n'
            '  li a0, 0\n'
            '  li a7, 93\n'
            '  ecall\n',
            '55\n',
        ),
        (
            '.section .data\n'
            'buf: .space 16\n'
            '.section .text\n'
            '.globl _start\n'
            '_start:\n'
            '  la s0, buf\n'
            '  li t0, 65\n'
            '  sb t0, 0(s0)\n'
            '  addi t0, t0, 1\n'
            '  sb t0, 1(s0)\n'
            '  addi t0, t0, 1\n'
            '  sb t0, 2(s0)\n'
            '  sb zero, 3(s0)\n'
            '  mv a0, s0\n'
            '  li a7, 4\n'
            '  ecall\n'
            '  li a7, 10\n'
            '  ecall\n',
            'ABC',
        ),
    ]
    reg(K, 'qjs', ['--std', '--script', '/tools/exp64014d_riscv.js'], tests, 'https://riscv.org/')
