import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "section .data\n"
        "tbl:\n"
        f"  db {_q(left)}\n"
        f'  db "{D}"\n'
        f"  db {_q(right)}\n"
        "tbl_len equ $ - tbl\n"
        "section .text\n"
        "global _start\n"
        "_start:\n"
        "  mov rax, 1\n"
        "  mov rdi, 1\n"
        "  lea rsi, [rel tbl]\n"
        "  mov rdx, tbl_len\n"
        "  syscall\n"
        "  mov rax, 60\n"
        "  xor rdi, rdi\n"
        "  syscall\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP690_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP690_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "x866469007": [
        "x86-64",
        "64-bit AMD64/x86-64 assembly (rax..r15, RIP-relative [rel sym], syscall, equ) / CPython WASI",
    ]
}

wrap = {"x866469007": emit}

tests = [
    (
        "section .data\n"
        "buf: db 0, 0, 0, 10\n"
        "section .text\n"
        "global _start\n"
        "fact:\n"
        "  cmp rdi, 1\n"
        "  jle fact_base\n"
        "  push rdi\n"
        "  dec rdi\n"
        "  call fact\n"
        "  pop r8\n"
        "  imul rax, r8\n"
        "  ret\n"
        "fact_base:\n"
        "  mov rax, 1\n"
        "  ret\n"
        "_start:\n"
        "  mov rdi, 5\n"
        "  call fact\n"
        "  lea rsi, [rel buf]\n"
        "  mov r9, 10\n"
        "  cqo\n"
        "  idiv r9\n"
        "  add dl, 48\n"
        "  mov byte [rsi + 2], dl\n"
        "  cqo\n"
        "  idiv r9\n"
        "  add dl, 48\n"
        "  mov byte [rsi + 1], dl\n"
        "  add al, 48\n"
        "  mov byte [rsi], al\n"
        "  mov rax, 1\n"
        "  mov rdi, 1\n"
        "  mov rdx, 4\n"
        "  syscall\n"
        "  mov rax, 60\n"
        "  xor rdi, rdi\n"
        "  syscall\n",
        "120\n",
    ),
    (
        "section .data\n"
        "outc: db 0, 10\n"
        "section .text\n"
        "global _start\n"
        "_start:\n"
        "  xor r10, r10\n"
        "  mov r11, 1\n"
        "sum_loop:\n"
        "  cmp r11, 6\n"
        "  jg sum_done\n"
        "  add r10, r11\n"
        "  inc r11\n"
        "  jmp sum_loop\n"
        "sum_done:\n"
        "  ; sum(1..6) = 21 + 65 = 86 ('V')\n"
        "  add r10, 65\n"
        "  lea rsi, [rel outc]\n"
        "  mov byte [rsi], r10b\n"
        "  mov rax, 1\n"
        "  mov rdi, 1\n"
        "  mov rdx, 2\n"
        "  syscall\n"
        "  mov rax, 60\n"
        "  xor rdi, rdi\n"
        "  syscall\n",
        "V\n",
    ),
    (
        "section .data\n"
        'msg: db "AMD64!", 10\n'
        "len equ $ - msg\n"
        "section .text\n"
        "global _start\n"
        "_start:\n"
        "  mov rax, 1\n"
        "  mov rdi, 1\n"
        "  lea rsi, [rel msg]\n"
        "  mov rdx, len\n"
        "  syscall\n"
        "  mov rax, 60\n"
        "  xor rdi, rdi\n"
        "  syscall\n",
        "AMD64!\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "amd64-sysv-abi"),
        "PREFIX\namd64-sysv-abi\nSUFFIX\n",
    ),
]

bad = {
    "x866469007": [
        "section .text\n_start:\n  mov bogus, 1\n",
        "section .text\n_start:\n  mov rax, 10\n  xor rbx, rbx\n  cqo\n  idiv rbx\n",
        "section .text\n_start:\n  jmp missing_tgt\n",
    ]
}


def register(reg):
    reg(
        "x866469007",
        "python",
        ["-B", "/tools/exp69007b.py", "x866469007"],
        tests,
        "en.wikipedia.org/wiki/x86-64",
    )
