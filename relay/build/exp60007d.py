import json

D = "__INSERT_TABLE__"
KEY = "lisa60007"
NAME = "LISA"
REF = "en.wikipedia.org/wiki/Language_for_Instruction_Set_Architecture"


class Source(str):
    pass


def _c_esc(s):
    out = []
    for ch in s:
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
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "RESOURCE {\n"
        "  reg pc;\n"
        "}\n"
        "OPERATION main {\n"
        "  BEHAVIOR {\n"
        f'    printf("%s", "{_c_esc(left)}");\n'
        f'    printf("%s", "{D}");\n'
        f'    printf("%s", "{_c_esc(right)}");\n'
        "  }\n"
        "}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@LISA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@LISA_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Architecture Description Language with CODING bitfield decode and BEHAVIOR / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "OPERATION bad { CODING { 0b0001 :: x:4; } } RESOURCE { PROGRAM { 0xFF }; }",
    "RESOURCE { reg x; }",
    "OPERATION bad { BEHAVIOR { unknown_var = 1; } }",
]
tests = [
    (
        "RESOURCE {\n"
        "  reg r[4];\n"
        "  PROGRAM { 0x1005, 0x1107, 0x2010, 0x3000 };\n"
        "}\n"
        "OPERATION loadi {\n"
        "  CODING { 0b0001 :: rd:4 :: imm:8; }\n"
        '  SYNTAX { "ldi" rd "," imm; }\n'
        "  BEHAVIOR { r[rd] = imm; }\n"
        "}\n"
        "OPERATION add {\n"
        "  CODING { 0b0010 :: rd:4 :: rs:4 :: unused:4; }\n"
        '  SYNTAX { "add" rd "," rs; }\n'
        "  BEHAVIOR { r[rd] += r[rs]; }\n"
        "}\n"
        "OPERATION out_reg {\n"
        "  CODING { 0b0011 :: rs:4 :: unused:8; }\n"
        '  SYNTAX { "out" rs; }\n'
        '  BEHAVIOR { printf("r0=%d", r[rs]); }\n'
        "}\n",
        "r0=12",
    ),
    (
        "RESOURCE {\n"
        "  reg acc;\n"
        "}\n"
        "OPERATION show {\n"
        '  BEHAVIOR { printf("acc=%d", acc); }\n'
        "}\n"
        "OPERATION main {\n"
        "  BEHAVIOR {\n"
        "    for (int i = 1; i <= 5; i += 1) { acc += i * 2; }\n"
        "  }\n"
        "  ACTIVATION { show; }\n"
        "}\n",
        "acc=30",
    ),
    (
        "RESOURCE {\n"
        "  reg flags;\n"
        "}\n"
        "OPERATION main {\n"
        "  BEHAVIOR {\n"
        "    int x = (3 << 4) | 5;\n"
        '    if ((x & 0xF) == 5) printf("0x%x", x); else printf("no");\n'
        "  }\n"
        "}\n",
        "0x35",
    ),
]


def register(reg):
    reg(KEY, "exp60007d", [], tests, REF)
