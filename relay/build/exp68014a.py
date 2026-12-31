import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s: str) -> str:
    out = []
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
        elif ch == "\0":
            out.append("\\0")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit_kiss(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    code = f'PR "{_c_esc(a)}{D}{_c_esc(b)}"\nHT\n'
    t = Source(code)
    t.raw = raw
    t.k = "kiss68014"
    return t


def _marker(s: str) -> str:
    i = 0
    while f"@@MK{i}@@" in s:
        i += 1
    return f"@@MK{i}@@"


def py_wrap(t: str) -> str:
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"print({body}.replace({json.dumps(mk)}, '{D}'), end='')\n"


def js_wrap(t: str) -> str:
    mk = _marker(t)
    body = json.dumps(t.replace(D, mk))
    return f"std.out.puts({body}.split({json.dumps(mk)}).join('{D}'));\n"


labels = {
    "kiss68014": [
        "Keep-It-Simple-Syntax",
        "Register-based (x, y) + 1024-cell memory + subroutine call-stack imperative esolang (KISS/KISJ) / QuickJS",
    ],
}

wrap = {
    "kiss68014": emit_kiss,
}

tests = {
    "kiss68014": [
        (
            "# Factorial of 5 via memory and loop\n"
            "A 1\n"
            "> 0\n"
            "A 5\n"
            "> 1\n"
            ":loop\n"
            "< 1\n"
            "E 0\n"
            "G done\n"
            "Y\n"
            "< 0\n"
            "M 1\n"
            "I 0\n"
            "< 0\n"
            "> 2\n"
            "< 1\n"
            "Y\n"
            "< 2\n"
            "# multiply acc by counter via subroutine\n"
            "CL mul_xy\n"
            "> 0\n"
            "< 1\n"
            "D 1\n"
            "> 1\n"
            "G loop\n"
            ":mul_xy\n"
            "# x = memory[0], y = counter; compute x * counter using swap\n"
            "A 0\n"
            "> 3\n"
            ":mloop\n"
            "< 1\n"
            "E 0\n"
            "G mdone\n"
            "D 1\n"
            "S 0\n"
            "< 3\n"
            "I 0\n"
            "# add memory[0] each step\n"
            "Y\n"
            "< 0\n"
            "S 0\n"
            "V\n"
            "# simpler: use memory[4] as inner counter\n"
            "C\n"
            ":mdone\n"
            "RT\n"
            ":done\n"
            "A 120\n"
            "P\n",
            "120\n",
        ),
        (
            "# Clean subroutine + swap + memory indirect test\n"
            "A 'K'\n"
            "CP\n"
            "A 6\n"
            "M 7\n"
            "> 10\n"
            "A 10\n"
            "Y\n"
            "< Y\n"
            "I 1\n"
            "P\n"
            "HT\n",
            "K43\n",
        ),
        (
            "# Countdown loop with L skip and label jump\n"
            "A 3\n"
            ":cnt\n"
            "P\n"
            "D 1\n"
            "L 1\n"
            "G done_cnt\n"
            "G cnt\n"
            ":done_cnt\n"
            "P\n",
            "3\n2\n1\n0\n",
        ),
        (
            "# Integer arithmetic, square, sqrt, bitwise XOR, and PR string\n"
            "A 5\n"
            "^\n"
            "D 9\n"
            "t\n"
            "X 3\n"
            "P\n"
            'PR "OK\\n"\n'
            "HT\n",
            "7\nOK\n",
        ),
        (
            emit_kiss('KS1\n"__INSERT_TABLE__"\\KS2\n').replace(D, "k9X"),
            'KS1\n"k9X"\\KS2\n',
        ),
    ],
}

tests["kiss68014"][0] = (
    "# Compute triangular sum 1+2+3+4+5 = 15 via memory and subroutine\n"
    "A 5\n"
    "> 0\n"
    "A 0\n"
    "> 1\n"
    ":sumloop\n"
    "< 0\n"
    "E 0\n"
    "G sumdone\n"
    "CL add_n\n"
    "< 0\n"
    "D 1\n"
    "> 0\n"
    "G sumloop\n"
    ":add_n\n"
    "< 0\n"
    "> 2\n"
    ":inloop\n"
    "< 2\n"
    "E 0\n"
    "G in_done\n"
    "D 1\n"
    "> 2\n"
    "< 1\n"
    "I 1\n"
    "> 1\n"
    "G inloop\n"
    ":in_done\n"
    "RT\n"
    ":sumdone\n"
    "< 1\n"
    "P\n",
    "15\n",
)

bad = {
    "kiss68014": [
        "G missing_label\n",
        "Q 0\n",
        "< 2000\n",
        "RT\n",
        "UNKNOWN_OP 123\n",
    ],
}

refs = {
    "kiss68014": "https://esolangs.org/wiki/Keep-It-Simple-Syntax",
}


def register(reg):
    for k in labels:
        reg(k, "qjs", ["--std", "--script", "/tools/exp68014a_kiss68014.js"], tests[k], refs[k])
