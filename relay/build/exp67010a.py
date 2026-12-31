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
        ".data\n"
        "tbl:\n"
        f"  .ascii {_q(left)}\n"
        f'  .ascii "{D}"\n'
        f"  .ascii {_q(right)}\n"
        "tbl_end:\n"
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li r0, 4\n"
        "  li r3, 1\n"
        "  lis r4, tbl@ha\n"
        "  addi r4, r4, tbl@l\n"
        "  lis r5, (tbl_end - tbl)@ha\n"
        "  addi r5, r5, (tbl_end - tbl)@l\n"
        "  sc\n"
        "  li r0, 1\n"
        "  li r3, 0\n"
        "  sc\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP670_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP670_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "ppc67010": [
        "PowerPC Assembly",
        "32-bit PowerPC RISC assembly (li/lis/addi/subf/cmpwi/bl/blr/mtctr/bdnz/sc) / CPython WASI",
    ]
}

wrap = {"ppc67010": emit}

tests = [
    (
        ".data\n"
        "buf:\n"
        "  .byte 0, 0, 0, 0\n"
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li r3, 5\n"
        "  bl fact\n"
        "  # 5! = 120 -> ASCII '1','2','0' stored in buf\n"
        "  la r4, buf\n"
        "  li r6, 10\n"
        "  divw r7, r3, r6\n"
        "  mullw r8, r7, r6\n"
        "  subf r9, r8, r3\n"
        "  addi r9, r9, 48\n"
        "  stb r9, 2(r4)\n"
        "  divw r10, r7, r6\n"
        "  mullw r11, r10, r6\n"
        "  subf r12, r11, r7\n"
        "  addi r12, r12, 48\n"
        "  stb r12, 1(r4)\n"
        "  addi r10, r10, 48\n"
        "  stb r10, 0(r4)\n"
        "  li r13, 10\n"
        "  stb r13, 3(r4)\n"
        "  li r0, 4\n"
        "  li r3, 1\n"
        "  li r5, 4\n"
        "  sc\n"
        "  li r0, 1\n"
        "  li r3, 0\n"
        "  sc\n"
        "fact:\n"
        "  stwu r1, -16(r1)\n"
        "  mflr r0\n"
        "  stw r0, 12(r1)\n"
        "  stw r3, 8(r1)\n"
        "  cmpwi r3, 1\n"
        "  ble fact_base\n"
        "  addi r3, r3, -1\n"
        "  bl fact\n"
        "  lwz r4, 8(r1)\n"
        "  mullw r3, r3, r4\n"
        "  b fact_ret\n"
        "fact_base:\n"
        "  li r3, 1\n"
        "fact_ret:\n"
        "  lwz r0, 12(r1)\n"
        "  mtlr r0\n"
        "  addi r1, r1, 16\n"
        "  blr\n",
        "120\n",
    ),
    (
        ".data\n"
        "outb:\n"
        "  .byte 0, 0\n"
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li r6, 0\n"
        "  li r7, 1\n"
        "  li r8, 5\n"
        "  mtctr r8\n"
        "sum_loop:\n"
        "  add r6, r6, r7\n"
        "  addi r7, r7, 1\n"
        "  bdnz sum_loop\n"
        "  # sum(1..5) = 15, + 65 = 80 ('P')\n"
        "  addi r6, r6, 65\n"
        "  la r4, outb\n"
        "  stb r6, 0(r4)\n"
        "  li r9, 10\n"
        "  stb r9, 1(r4)\n"
        "  li r0, 4\n"
        "  li r3, 1\n"
        "  li r5, 2\n"
        "  sc\n"
        "  li r0, 1\n"
        "  li r3, 0\n"
        "  sc\n",
        "P\n",
    ),
    (
        ".data\n"
        'msg: .ascii "PPC32!\\n"\n'
        ".text\n"
        ".globl _start\n"
        "_start:\n"
        "  li r0, 4\n"
        "  li r3, 1\n"
        "  lis r4, msg@ha\n"
        "  addi r4, r4, msg@l\n"
        "  li r5, 7\n"
        "  sc\n"
        "  li r0, 1\n"
        "  li r3, 0\n"
        "  sc\n",
        "PPC32!\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "ppc-abi-32"),
        "PREFIX\nppc-abi-32\nSUFFIX\n",
    ),
]

bad = {
    "ppc67010": [
        ".text\n_start:\n  li r99, 1\n",
        ".text\n_start:\n  li r3, 5\n  li r4, 0\n  divw r5, r3, r4\n",
        ".text\n_start:\n  b unknown_label\n",
    ]
}


def register(reg):
    reg(
        "ppc67010",
        "python",
        ["-B", "/tools/exp67010a.py", "ppc67010"],
        tests,
        "rosettacode.org/wiki/Category:PowerPC_Assembly",
    )
