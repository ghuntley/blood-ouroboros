import json

D = "__INSERT_TABLE__"
KEY = "isp61004"
NAME = "ISP"
REF = "foldoc.org/Instruction+Set+Processor"


class Source(str):
    pass


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\": out.append("\\\\")
        elif ch == '"': out.append('\\"')
        elif ch == "\n": out.append("\\n")
        elif ch == "\r": out.append("\\r")
        elif ch == "\t": out.append("\\t")
        elif o < 32 or o >= 127: out.append(f"\\x{o:02x}")
        else: out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    return [s[i : i + size] for i in range(0, len(s), size)] if s else []


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    stmts = []
    for ch in _chunk(left):
        stmts.append('  write("' + _esc_dq(ch) + '")')
    stmts.append('  write("' + D + '")')
    for ch in _chunk(right):
        stmts.append('  write("' + _esc_dq(ch) + '")')
    body = " next\n".join(stmts)
    res = Source(f"ISP Emit\nMain := begin\n{body}\nend\nEnd\n")
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@ISP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"const d={json.dumps(D)};std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(d));\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@ISP_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return f"d={json.dumps(D)}\nprint({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, d), end='')\n"


labels = {
    KEY: [
        NAME,
        "CMU Instruction Set Processor (ISP/ISPS) RTL hardware description (bit-slices, parallel ',' vs next, case/while) / CPython WASI",
    ]
}
wrap = {KEY: emit}

tests = [
    (
        "ISP Simple_Computer\n"
        "MP[0:63]<0:15>\n"
        "AC<0:15>\n"
        "PC<0:11>\n"
        "IR<0:15>\n"
        "run<0:0>\n"
        "Main := begin\n"
        "  MP[10] := 25 next\n"
        "  MP[11] := 17 next\n"
        "  MP[0] := 100A\\H next\n"
        "  MP[1] := 200B\\H next\n"
        "  MP[2] := 0000\\H next\n"
        "  PC := 0, run := 1 next\n"
        "  while run = 1 do begin\n"
        "    IR := MP[PC], PC := PC + 1 next\n"
        "    case IR<12:15> of\n"
        "      0\\H: run := 0,\n"
        "      1\\H: AC := MP[IR<0:11>],\n"
        "      2\\H: AC := AC + MP[IR<0:11>]\n"
        "    end\n"
        "  end next\n"
        '  write(AC, "\\n")\n'
        "end\n"
        "End\n",
        "42\n",
    ),
    (
        "ISP ParSwap\n"
        "A<0:7> B<0:7>\n"
        "Main := begin\n"
        "  A := 3, B := 9 next\n"
        "  A := B, B := A next\n"
        '  write(A, ",", B)\n'
        "end\n"
        "End\n",
        "9,3",
    ),
    (
        "ISP BitSlice\n"
        "R<0:15>\n"
        "Main := begin\n"
        "  R := 00FF\\H next\n"
        "  R<8:15> := 0A\\H next\n"
        "  write(R<4:11>)\n"
        "end\n"
        "End\n",
        "175",
    ),
    (
        emit('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
        'a"b\\c\nd\nZ',
    ),
]

bad = [
    "ISP Bad\nR<0:7>\nMain := begin R := 1\nEnd\n",
    "ISP OOB\nMP[0:3]<0:7>\nMain := MP[10] := 1\nEnd\n",
    "ISP Div0\nR<0:7>\nMain := R := 1 / 0\nEnd\n",
    "ISP Unknown\nMain := X := 1\nEnd\n",
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp61004h.py", KEY], tests, REF)
