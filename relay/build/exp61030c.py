import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "        LDA     LPTR\n"
        "        OTA     14\n"
        "        LDA     LLEN\n"
        "        OTA     15\n"
        "        LDA     TPTR\n"
        "        OTA     16\n"
        "        LDA     RPTR\n"
        "        OTA     14\n"
        "        LDA     RLEN\n"
        "        OTA     15\n"
        "        HLT\n"
        "LPTR    DAC     LDATA\n"
        f"LLEN    DEC     {len(left)}\n"
        "TPTR    DAC     TDATA\n"
        "RPTR    DAC     RDATA\n"
        f"RLEN    DEC     {len(right)}\n"
        f"LDATA   BCI     {len(left)},{left}\n"
        f'TDATA   BCI     "{D}"\n'
        f"RDATA   BCI     {len(right)},{right}\n"
        "        END\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "dap1661030": [
        "DAP-16",
        "Honeywell Series 16 (DDP-516/H316) 16-bit assembler and VM (LDA/STA/ADD/IRS/JST/BCI/OTA) / CPython WASI",
    ]
}

wrap = {"dap1661030": emit}

tests = [
    (
        "        LDA     N1\n"
        "        ADD     N2\n"
        "        STA     RES\n"
        "        OTA     1\n"
        "        HLT\n"
        "N1      DEC     19\n"
        "N2      DEC     23\n"
        "RES     BSS     1\n"
        "        END\n",
        "42",
    ),
    (
        "        CRA\n"
        "LOOP    ADD     ONE\n"
        "        IRS     CNT\n"
        "        JMP     LOOP\n"
        "        OTA     1\n"
        "        HLT\n"
        "ONE     DEC     2\n"
        "CNT     DEC     -5\n"
        "        END\n",
        "10",
    ),
    (
        "        LDA     MSG\n"
        "        ARS     8\n"
        "        OTA     4\n"
        "        LDA     MSG\n"
        "        OTA     4\n"
        "        HLT\n"
        "MSG     BCI     2,HI\n"
        "        END\n",
        "HI",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "dap1661030": [
        "        LDA     MISSING\n        HLT\n        END\n",
        "        LDA     ONE\n        HLT\n",
        "        BOGUS   1\n        HLT\n        END\n",
    ]
}

ref = "en.wikipedia.org/wiki/Honeywell_316"


def register(reg):
    reg("dap1661030", "python", ["-B", "/tools/exp61030c.py", "dap1661030"], tests, ref)
