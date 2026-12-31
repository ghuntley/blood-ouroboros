import json

D = "__INSERT_TABLE__"
KEY = "pasm60041"
NAME = "16 bits, 256 bytes"
REF = "esolangs.org/wiki/16_bits,_256_bytes"


class Source(str):
    pass


def _encode_alloc_bytes(s):
    if not s:
        return ""
    items = []
    i = 0
    n = len(s)
    while i < n:
        o = ord(s[i])
        if 32 <= o <= 126 and s[i] != "'":
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != "'":
                j += 1
            items.append("'" + s[i:j] + "'")
            i = j
        else:
            items.append(str(o))
            i += 1
    return ", ".join(items)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    left_alloc = _encode_alloc_bytes(left)
    right_alloc = _encode_alloc_bytes(right)

    alloc_parts = []
    if left_alloc:
        alloc_parts.append(left_alloc)
    alloc_parts.append("'" + D + "'")
    alloc_parts.append("0")
    if right_alloc:
        alloc_parts.append(right_alloc)

    lines = [
        "DATA SEGMENT",
        "    ALLOC BYTE " + ", ".join(alloc_parts),
        "DATA ENDS",
        "CODE SEGMENT",
        "START:",
        "    MOV DP, 0",
    ]
    if len(left) > 0:
        lines += [
            f"    LET lcnt, {len(left)}",
            "L_LEFT:",
            "    CMP lcnt, 0",
            "    JEQ L_TBL",
            "    MOV AX, DS",
            "    WRT 1, AX",
            "    INC DP",
            "    DEC lcnt",
            "    JMP L_LEFT",
        ]
    lines += [
        "L_TBL:",
        "    CMP DS, 0",
        "    JEQ L_AFTER_TBL",
        "    MOV AX, DS",
        "    WRT 1, AX",
        "    INC DP",
        "    JMP L_TBL",
        "L_AFTER_TBL:",
        "    INC DP",
    ]
    if len(right) > 0:
        lines += [
            f"    LET rcnt, {len(right)}",
            "L_RIGHT:",
            "    CMP rcnt, 0",
            "    JEQ OK",
            "    MOV AX, DS",
            "    WRT 1, AX",
            "    INC DP",
            "    DEC rcnt",
            "    JMP L_RIGHT",
        ]
    lines += [
        "OK:",
        "    HLT",
        "CODE ENDS",
        "END START",
    ]
    res = Source("\n".join(lines) + "\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@PASM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@PASM_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [
        NAME,
        "16-bit 8-register CPU assembly (.pasm) & hex machine code with flags, memory & port I/O / C17 WASI",
    ]
}
wrap = {KEY: emit}

# Tests exercise: (1) DATA SEGMENT + ALLOC BYTE + DP/DS string printing loop;
# (2) Hex machine code loop computing 1+2+...+100 = 5050;
# (3) 16-bit arithmetic, bitwise logic, EXP, MOD, conditional jumps (JGT/JLT);
# (4) Indirect memory [BX] read/write & CALL/RET subroutine.
tests = [
    (
        "DATA SEGMENT\n"
        "    ALLOC BYTE 'Hello, 16-bit!', 10, 0\n"
        "DATA ENDS\n"
        "CODE SEGMENT\n"
        "START:\n"
        "    MOV DP, 0\n"
        "GO:\n"
        "    MOV AX, DS\n"
        "    CMP AX, 0\n"
        "    JEQ DONE\n"
        "    WRT 1, AX\n"
        "    INC DP\n"
        "    JMP GO\n"
        "DONE:\n"
        "    HLT\n"
        "CODE ENDS\n"
        "END START\n",
        "Hello, 16-bit!\n",
    ),
    (
        "11 01 14 64 40 01 60 01 D0 14 C6 02 F2 10 FF 00",
        "5050",
    ),
    (
        "MOV AX, 2\n"
        "MOV BX, 5\n"
        "EXP AX, BX\n"
        "MOV CX, 7\n"
        "MOD AX, CX\n"
        "CMP AX, 3\n"
        "JGT BIG\n"
        "OUT 1, 0\n"
        "HLT\n"
        "BIG:\n"
        "OUT 1, AX\n"
        "HLT\n",
        "4",
    ),
    (
        "MOV BX, 10\n"
        "MOV AX, 42\n"
        "MOV [BX], AX\n"
        "CALL DOUBLE_MEM\n"
        "MOV DX, [10]\n"
        "OUT 1, DX\n"
        "HLT\n"
        "DOUBLE_MEM:\n"
        "MOV CX, [BX]\n"
        "ADD CX, CX\n"
        "MOV [BX], CX\n"
        "RET\n",
        "84",
    ),
]

bad = [
    "",
    "MOV AX, 1\nDIV AX, 0\nHLT\n",
    "JMP MISSING_LABEL\nHLT\n",
    "BOGUS AX, BX\n",
]


def register(reg):
    reg(KEY, "exp60041c", [], tests, REF)
