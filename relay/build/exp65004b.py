import json

D = "__INSERT_TABLE__"
KEY = "arm65004"
NAME = "ARM Assembly"
REF = "rosettacode.org/wiki/Category:ARM_Assembly"


class Source(str):
    pass


def _esc_dquote(s):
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
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        ".data\n"
        f"s0: .ascii {_esc_dquote(left)}\n"
        ".equ l0, . - s0\n"
        f's1: .ascii "{D}"\n'
        ".equ l1, . - s1\n"
        f"s2: .ascii {_esc_dquote(right)}\n"
        ".equ l2, . - s2\n"
        ".text\n"
        ".global _start\n"
        "_start:\n"
        "  mov r7, #4\n"
        "  mov r0, #1\n"
        "  ldr r1, =s0\n"
        "  ldr r2, =l0\n"
        "  svc #0\n"
        "  mov r0, #1\n"
        "  ldr r1, =s1\n"
        "  ldr r2, =l1\n"
        "  svc #0\n"
        "  mov r0, #1\n"
        "  ldr r1, =s2\n"
        "  ldr r2, =l2\n"
        "  svc #0\n"
        "  mov r7, #1\n"
        "  mov r0, #0\n"
        "  svc #0\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@ARM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@ARM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "AArch32 ARM assembly with Linux EABI syscalls / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            ".data\n"
            'buf: .asciz "00\\n"\n'
            ".text\n"
            ".global _start\n"
            "_start:\n"
            "  mov r3, #1\n"
            "  mov r4, #0\n"
            "loop:\n"
            "  add r4, r4, r3\n"
            "  add r3, r3, #1\n"
            "  cmp r3, #9\n"
            "  ble loop\n"
            "  @ r4 = 45\n"
            "  mov r5, #4\n"
            "  add r5, r5, #48\n"
            "  ldr r6, =buf\n"
            "  strb r5, [r6]\n"
            "  mov r5, #5\n"
            "  add r5, r5, #48\n"
            "  strb r5, [r6, #1]\n"
            "  mov r7, #4\n"
            "  mov r0, #1\n"
            "  mov r1, r6\n"
            "  mov r2, #3\n"
            "  svc #0\n"
            "  mov r7, #1\n"
            "  svc #0\n",
            "45\n",
        ),
        (
            ".data\n"
            'msg: .ascii "arm-ok\\n"\n'
            ".equ mlen, . - msg\n"
            ".text\n"
            ".global _start\n"
            "_start:\n"
            "  mov r0, #5\n"
            "  bl dbl\n"
            "  cmp r0, #10\n"
            "  bne fail\n"
            "  mov r7, #4\n"
            "  mov r0, #1\n"
            "  ldr r1, =msg\n"
            "  ldr r2, =mlen\n"
            "  svc #0\n"
            "fail:\n"
            "  mov r7, #1\n"
            "  svc #0\n"
            "dbl:\n"
            "  push {lr}\n"
            "  add r0, r0, r0\n"
            "  pop {pc}\n",
            "arm-ok\n",
        ),
        (
            ".data\n"
            'out: .asciz "X\\n"\n'
            ".text\n"
            ".global _start\n"
            "_start:\n"
            "  mov r1, #6\n"
            "  mov r2, #7\n"
            "  mul r3, r1, r2\n"
            "  add r3, r3, #23\n"
            "  @ 65 = 'A'\n"
            "  ldr r4, =out\n"
            "  strb r3, [r4]\n"
            "  mov r7, #4\n"
            "  mov r0, #1\n"
            "  mov r1, r4\n"
            "  mov r2, #2\n"
            "  swi 0\n"
            "  mov r7, #1\n"
            "  swi 0\n",
            "A\n",
        ),
    ]
}

bad = {
    KEY: [
        ".text\n_start:\n  bogusop r0, r1\n",
        ".text\n_start:\n  b no_such_target\n",
        ".text\n_start:\n  mov r99, #1\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004b_arm.js"], tests[KEY], REF)
