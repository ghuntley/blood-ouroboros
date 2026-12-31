import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f'ALGORITHM WRAP()\nBEG\n  SWRITE("{_esc(a)}{D}{_esc(b)}");\n  RETURN;\nEND\n')
    t.raw = raw
    t.k = "aldes60010"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"aldes60010": emit}
labels = {
    "aldes60010": [
        "ALDES",
        "SAC-2 algorithm blocks, LIST primitives, step labels and I/O / CPython WASI",
    ]
}

tests = [
    (
        "ALGORITHM IGCD(A, B; C)\n"
        "#[ Euclidean GCD in ALDES #]\n"
        "INTEGER A, B, C, R;\n"
        "BEG\n"
        "  (1) IF (A = 0 || B = 0) THEN\n"
        "        C := A + B;\n"
        "        RETURN;\n"
        "      FIN;\n"
        "  (2) R := MOD(A, B);\n"
        "      A := B;\n"
        "      B := R;\n"
        "      IF B /= 0 THEN GO TO (2); FIN;\n"
        "      C := A;\n"
        "      RETURN;\n"
        "END\n"
        "ALGORITHM MAIN()\n"
        "INTEGER G;\n"
        "BEG\n"
        "  IGCD(84, 30; G);\n"
        "  IWRITE(G);\n"
        "  RETURN;\n"
        "END\n",
        "6",
    ),
    (
        "ALGORITHM MAIN()\n"
        "LIST L;\n"
        "INTEGER I, S;\n"
        "BEG\n"
        "  L := NIL;\n"
        "  FOR I := 1 TO 4 DO\n"
        "    L := COMP(I * 10, L);\n"
        "  FIN;\n"
        "  S := LENGTH(L);\n"
        "  IWRITE(S);\n"
        "  SWRITE(\":\");\n"
        "  IWRITE(FIRST(RED(L)));\n"
        "  RETURN;\n"
        "END\n",
        "4:30",
    ),
    (
        "ALGORITHM FACT(N)\n"
        "INTEGER N, R;\n"
        "BEG\n"
        "  IF N <= 1 THEN RETURN 1; FIN;\n"
        "  R := N * FACT(N - 1);\n"
        "  RETURN R;\n"
        "END\n"
        "ALGORITHM MAIN()\n"
        "BEG\n"
        "  IWRITE(FACT(6));\n"
        "  BLINES(1);\n"
        "  RETURN;\n"
        "END\n",
        "720\n",
    ),
]

bad = [
    "ALGORITHM BAD()\nBEG\n  UNDECL := 1;\nEND\n",
    "ALGORITHM BAD()\nBEG\n  GO TO (99);\nEND\n",
    "ALGORITHM BAD()\nLIST L;\nBEG\n  L := NIL;\n  IWRITE(FIRST(L));\nEND\n",
]


def register(reg):
    reg(
        "aldes60010",
        "python",
        ["-B", "/tools/exp60010b.py", "aldes60010"],
        tests,
        "pldb.io/concepts/aldes.html",
    )
