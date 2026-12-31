import json

D = "__INSERT_TABLE__"
KEY = "ecssii61018"
NAME = "ECSS II"
REF = "rand.org/pubs/reports/R1895.html"


class Source(str):
    pass


def _ecss_str(s):
    return "'" + s.replace("'", "''") + "'"


def _ecss_write_stmt(s):
    if not s:
        return ""
    nq = len(s) - len(s.lstrip("'"))
    args = []
    if nq:
        args.append('"' + "'" * nq + '"')
    rest = s[nq:]
    if rest:
        args.append(_ecss_str(rest))
    return "WRITE " + ", ".join(args) + "\n"


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "DEFINE SYSTEM NAME IS RELAY\n"
        + _ecss_write_stmt(left)
        + f"WRITE '{D}'\n"
        + _ecss_write_stmt(right)
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@ECSSII_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@ECSSII_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "RAND Extendable Computer System Simulator II (SIMSCRIPT II extension) / QuickJS"]
}
wrap = {KEY: emit}
bad = [
    "DEFINE JOB CALLED J USE NO_DEV FOR 5 MILLISECONDS SIMULATE J",
    "WRITE UNDEFINED_VAR",
    "SIMULATE UNKNOWN_JOB",
]
tests = [
    (
        "DEFINE SYSTEM NAME IS MAXI-HOST\n"
        "DEFINE PROCESSOR DEVICE CALLED CPU-1 WITH SPEED = 2 MIPS, CPUS = 1\n"
        "DEFINE DEVICE CALLED DISK-1 TYPE IS DISK, CAPACITY = 50 MEGABYTES, TRANSFER.RATE = 1000 KBYTES\n"
        "DEFINE JOB CALLED IO-JOB\n"
        "  USE CPU-1 FOR 15 MILLISECONDS,\n"
        "  TRANSMIT 4000 BYTES TO DISK-1,\n"
        "  REQUEST DISK-1 FOR 2 READS\n"
        "SIMULATE IO-JOB FOR 3 TIMES\n"
        'WRITE "t=", TIME.V, " bytes=", BYTES(DISK-1), " reads=", READS(DISK-1)\n',
        "t=57 bytes=12000 reads=6",
    ),
    (
        "DEFINE SYSTEM NAME IS LOOP-SYS\n"
        "LET S = 0\n"
        "FOR I = 1 TO 4, DO\n"
        "  LET S = S + I * 10\n"
        "LOOP\n"
        "PRINT S\n",
        "100\n",
    ),
    (
        "DEFINE SYSTEM NAME IS COND-SYS\n"
        "DEFINE PROCESSOR DEVICE CALLED P1 WITH SPEED = 4 MIPS\n"
        "IF SPEED(P1) > 2, WRITE 'FAST' ELSE WRITE 'SLOW' ALWAYS\n",
        "FAST",
    ),
]


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp61018e_ecssii.js"], tests, REF)
