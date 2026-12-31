import json

D = '__INSERT_TABLE__'


class Source(str):
    pass


labels = {
    'ibm38cl61012': [
        'ibm-system-38-language',
        'IBM System/38 Control Language (CL, 1978) PGM/DCL/CHGVAR/*CAT/*TCAT/IF/DOWHILE/SNDPGMMSG / CPython WASI',
    ]
}

REF = 'en.wikipedia.org/wiki/Control_Language'


def _encode_chunk(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\n':
            out.append('SNDNL')
            i += 1
        elif 32 <= ord(c) <= 126 and c != "'":
            j = i
            while j < n and 32 <= ord(s[j]) <= 126 and s[j] != "'":
                j += 1
            out.append("SNDPGMMSG MSG('" + s[i:j] + "')")
            i = j
        else:
            out.append('SNDCHR CODE(' + str(ord(c)) + ')')
            i += 1
    return '\n'.join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['PGM']
    if left:
        parts.append(_encode_chunk(left))
    parts.append("SNDPGMMSG MSG('" + D + "')")
    if right:
        parts.append(_encode_chunk(right))
    parts.append('ENDPGM')
    t = Source('\n'.join(parts) + '\n')
    t.raw = raw
    return t


wrap = {'ibm38cl61012': emit}


def py_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return f"d = '__INSERT_TABLE__'\nprint({body!r}.replace({marker!r}, d), end='')\n"


def js_wrap(t):
    assert t.count(D) == 1
    marker = '__TBL__'
    while marker in t:
        marker += '_'
    body = t.replace(D, marker)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(marker)}).join(d));\n"
    )


TESTS = [
    (
        "PGM\nDCL VAR(&G) TYPE(*CHAR) LEN(10) VALUE('Morning  ')\n"
        "DCL VAR(&M) TYPE(*CHAR) LEN(20) VALUE('CL')\n"
        "SNDPGMMSG MSG('Good ' *CAT &G *TCAT '! ' *CAT &M)\nENDPGM",
        'Good Morning! CL',
    ),
    (
        "PGM\nDCL VAR(&HOUR) TYPE(*DEC) LEN(2) VALUE(9)\n"
        "DCL VAR(&RES) TYPE(*CHAR) LEN(10)\n"
        "IF COND(&HOUR *LT 12) THEN(CHGVAR VAR(&RES) VALUE('AM'))\n"
        "ELSE CMD(CHGVAR VAR(&RES) VALUE('PM'))\n"
        "SNDPGMMSG MSG(&RES)\nENDPGM",
        'AM',
    ),
    (
        'PGM\nDCL VAR(&I) TYPE(*DEC) LEN(4) VALUE(1)\n'
        'DCL VAR(&SUM) TYPE(*DEC) LEN(4) VALUE(0)\n'
        'DOWHILE COND(&I *LE 5)\n'
        '  CHGVAR VAR(&SUM) VALUE(&SUM + &I)\n'
        '  CHGVAR VAR(&I) VALUE(&I + 1)\n'
        'ENDDO\n'
        'SNDPGMMSG MSG(&SUM)\nENDPGM',
        '15',
    ),
    (
        'PGM\nDCL VAR(&A) TYPE(*DEC) LEN(4) VALUE(5)\n'
        'DCL VAR(&B) TYPE(*DEC) LEN(4) VALUE(6)\n'
        'SNDPGMMSG MSG(&A + &B * 2)\nENDPGM',
        '17',
    ),
]

bad = {
    'ibm38cl61012': [
        "PGM\nSNDPGMMSG MSG('unterminated)\nENDPGM",
        'PGM\nCHGVAR VAR(&MISSING) VALUE(1)\nENDPGM',
        'PGM\nDCL VAR(&X) TYPE(*DEC) VALUE(1 / 0)\nENDPGM',
        'PGM\nSNDPGMMSG MSG(1)',
    ]
}


def register(reg):
    reg('ibm38cl61012', 'python', ['-B', '/tools/exp61012g.py', 'ibm38cl61012'], TESTS, REF)
