D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def _escape_nasm_backtick(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '`':
            out.append('\\`')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    data_lines = ['bits 64\n', 'section .data\n', 'tbl:\n']
    for j in range(0, len(left), 65536):
        data_lines.append('  db `' + _escape_nasm_backtick(left[j:j + 65536]) + '`\n')
    data_lines.append("  db '" + D + "'\n")
    for j in range(0, len(right), 65536):
        data_lines.append('  db `' + _escape_nasm_backtick(right[j:j + 65536]) + '`\n')
    data_lines.append('tbl_len equ $ - tbl\n')
    prog = (
        ''.join(data_lines)
        + 'section .text\n'
        + 'global _start\n'
        + '_start:\n'
        + '  mov rax, 1\n'
        + '  mov rdi, 1\n'
        + '  lea rsi, [rel tbl]\n'
        + '  mov rdx, tbl_len\n'
        + '  syscall\n'
        + '  mov rax, 60\n'
        + '  xor rdi, rdi\n'
        + '  syscall\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'nasm77010': [
        'NASM',
        'Netwide Assembler (x86/x86-64 Intel syntax, %define/%macro/%rep, times, equ, local .labels, syscall/int 0x80) / QuickJS WASI',
    ],
}

wrap = {'nasm77010': emit}

tests = {
    'nasm77010': [
        # 1. %define, %macro/%endmacro, times, equ $ - msg, x86-64 syscall
        (
            '%define SYS_WRITE 1\n'
            '%define SYS_EXIT 60\n'
            '%define STDOUT 1\n'
            '%macro WRITE_BUF 2\n'
            '  mov rax, SYS_WRITE\n'
            '  mov rdi, STDOUT\n'
            '  lea rsi, [rel %1]\n'
            '  mov rdx, %2\n'
            '  syscall\n'
            '%endmacro\n'
            'section .data\n'
            '  msg db "NASM", 32, `x64!\\n`\n'
            '  times 3 db "!"\n'
            '  msg_len equ $ - msg\n'
            'section .text\n'
            'global _start\n'
            '_start:\n'
            '  WRITE_BUF msg, msg_len\n'
            '  mov rax, SYS_EXIT\n'
            '  xor rdi, rdi\n'
            '  syscall\n',
            'NASM x64!\n!!!',
        ),
        # 2. Recursive factorial (call/ret/push/pop/imul), .bss resb, local .labels, idiv decimal output
        (
            'bits 64\n'
            'section .bss\n'
            '  digits resb 16\n'
            'section .text\n'
            'global _start\n'
            'fact:\n'
            '  cmp rdi, 1\n'
            '  jle .base\n'
            '  push rdi\n'
            '  dec rdi\n'
            '  call fact\n'
            '  pop r8\n'
            '  imul rax, r8\n'
            '  ret\n'
            '.base:\n'
            '  mov rax, 1\n'
            '  ret\n'
            '_start:\n'
            '  mov rdi, 6\n'
            '  call fact\n'
            '  lea r9, [rel digits + 15]\n'
            '  mov byte [r9], 10\n'
            '  mov rcx, 1\n'
            '  mov r10, 10\n'
            '.div_loop:\n'
            '  dec r9\n'
            '  cqo\n'
            '  idiv r10\n'
            '  add dl, 48\n'
            '  mov byte [r9], dl\n'
            '  inc rcx\n'
            '  test rax, rax\n'
            '  jnz .div_loop\n'
            '  mov rax, 1\n'
            '  mov rdi, 1\n'
            '  mov rsi, r9\n'
            '  mov rdx, rcx\n'
            '  syscall\n'
            '  mov rax, 60\n'
            '  xor rdi, rdi\n'
            '  syscall\n',
            '720\n',
        ),
        # 3. 32-bit IA-32 mode (bits 32), int 0x80, %rep, lodsb/stosb/loop in-place transform
        (
            'bits 32\n'
            'section .data\n'
            '  wordbuf db "hello"\n'
            '  wlen equ $ - wordbuf\n'
            '  %assign k 0\n'
            '  %rep 2\n'
            '    db 33 + k\n'
            '    %assign k k + 1\n'
            '  %endrep\n'
            '  totlen equ $ - wordbuf\n'
            'section .text\n'
            'global _start\n'
            '_start:\n'
            '  mov esi, wordbuf\n'
            '  mov edi, wordbuf\n'
            '  mov ecx, wlen\n'
            '.up:\n'
            '  lodsb\n'
            '  sub al, 32\n'
            '  stosb\n'
            '  loop .up\n'
            '  mov eax, 4\n'
            '  mov ebx, 1\n'
            '  mov ecx, wordbuf\n'
            '  mov edx, totlen\n'
            '  int 0x80\n'
            '  mov eax, 1\n'
            '  xor ebx, ebx\n'
            '  int 0x80\n',
            'HELLO!"',
        ),
        # 4. Backtick & special-character emit round-trip
        (
            emit('A\'B"C\\D\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'A\'B"C\\D\nOK\t!\n',
        ),
    ],
}

bad = {
    'nasm77010': (
        'section .text\n'
        'global _start\n'
        '_start:\n'
        '  mov rax, missing_symbol\n'
        '  not_an_opcode rax, 1\n'
    ),
}


def register(reg):
    reg(
        'nasm77010',
        'qjs',
        ['--std', '--script', '/tools/exp77010a_nasm77010.js'],
        tests['nasm77010'],
        'https://en.wikipedia.org/wiki/Netwide_Assembler',
    )
