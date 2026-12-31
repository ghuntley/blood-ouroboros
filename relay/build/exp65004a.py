import json

D = "__INSERT_TABLE__"
KEY = "mmix65004"
NAME = "MMIX"
REF = "en.wikipedia.org/wiki/MMIX"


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
        "  LOC Data_Segment\n"
        f"S0 BYTE {_esc_dquote(left)},0\n"
        f'S1 BYTE "{D}",0\n'
        f"S2 BYTE {_esc_dquote(right)},0\n"
        "  LOC #100\n"
        "Main LDA $255,S0\n"
        "  TRAP 0,Fputs,StdOut\n"
        "  LDA $255,S1\n"
        "  TRAP 0,Fputs,StdOut\n"
        "  LDA $255,S2\n"
        "  TRAP 0,Fputs,StdOut\n"
        "  TRAP 0,Halt,0\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@MMIX_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@MMIX_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Donald Knuth MMIXAL 64-bit RISC assembly / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "  LOC Data_Segment\n"
            "  GREG @\n"
            'Buf BYTE "00\\n",0\n'
            "  LOC #100\n"
            "Main SETL $1,1\n"
            "  SETL $2,0\n"
            "Loop ADD $2,$2,$1\n"
            "  ADD $1,$1,1\n"
            "  CMP $3,$1,10\n"
            "  BNP $3,Loop\n"
            "  DIV $4,$2,10\n"
            "  ADD $4,$4,'0'\n"
            "  STB $4,Buf,0\n"
            "  DIV $6,$2,10\n"
            "  MUL $6,$6,10\n"
            "  SUB $6,$2,$6\n"
            "  ADD $6,$6,'0'\n"
            "  STB $6,Buf,1\n"
            "  LDA $255,Buf\n"
            "  TRAP 0,Fputs,StdOut\n"
            "  TRAP 0,Halt,0\n",
            "55\n",
        ),
        (
            "  LOC Data_Segment\n"
            'Msg BYTE "ABCD\\n",0\n'
            "  LOC #100\n"
            "Main LDA $10,Msg\n"
            "  SETL $11,0\n"
            "Rev LDBU $12,$10,$11\n"
            "  CMP $13,$12,'\\n'\n"
            "  BZ $13,Done\n"
            "  ADDU $12,$12,32\n"
            "  STB $12,$10,$11\n"
            "  ADD $11,$11,1\n"
            "  JMP Rev\n"
            "Done LDA $255,Msg\n"
            "  TRAP 0,Fputs,StdOut\n"
            "  TRAP 0,Halt,0\n",
            "abcd\n",
        ),
        (
            "  LOC Data_Segment\n"
            'Out BYTE "0\\n",0\n'
            "  LOC #100\n"
            "Fact PUSHJ $0,Calc\n"
            "  ADD $1,$1,'0'\n"
            "  STB $1,Out,0\n"
            "  LDA $255,Out\n"
            "  TRAP 0,Fputs,StdOut\n"
            "  TRAP 0,Halt,0\n"
            "Calc SETL $1,6\n"
            "  POP 0,0\n"
            "Main SETL $2,0\n"
            "  JMP Fact\n",
            "6\n",
        ),
    ]
}

bad = {
    KEY: [
        "  LOC #100\nNoMain TRAP 0,Halt,0\n",
        "  LOC #100\nMain BADOP $1,$2\n  TRAP 0,Halt,0\n",
        "  LOC #100\nMain JMP MissingLabel\n  TRAP 0,Halt,0\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004a_mmix.js"], tests[KEY], REF)
