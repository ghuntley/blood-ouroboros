import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _emit_chunks(text, out):
    i = 0
    n = len(text)
    while i < n:
        j = i
        while j < n and 32 <= ord(text[j]) < 127:
            j += 1
        if j > i:
            seg = text[i:j].replace('"', '""')
            out.append('      WRITE(6, "(A)", ADVANCE="NO") "' + seg + '"\n')
            i = j
        else:
            out.append(f'      WRITE(6, "(A)", ADVANCE="NO") ACHAR({ord(text[i])})\n')
            i += 1


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    before, after = raw.split(D)
    out = ["      PROGRAM WRAP\n"]
    _emit_chunks(before, out)
    out.append('      WRITE(6, "(A)", ADVANCE="NO") "' + D + '"\n')
    _emit_chunks(after, out)
    out.extend(["      STOP\n", "      END\n"])
    res = Source("".join(out))
    res.raw = raw
    return res


def dyn(d, k=None):
    return d


def py_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "print(" + json.dumps(body) + ".replace(" + json.dumps(tok) + ', "' + D + '"), end="")\n'


def js_wrap(t):
    assert t.count(D) == 1
    tok = "@T0@"
    n = 0
    while tok in t:
        n += 1
        tok = f"@T{n}@"
    body = t.replace(D, tok, 1)
    return "std.out.puts(" + json.dumps(body) + ".split(" + json.dumps(tok) + ').join("' + D + '"));\n'


labels = {
    "ivtran60016": [
        "IVTRAN",
        "ILLIAC IV parallel FORTRAN IV DO FORALL and BINARY mask subset / C17 WASI",
    ]
}
wrap = {"ivtran60016": emit}
bad = {"ivtran60016": "      PROGRAM BAD\n      INTEGER X\n      X = 1\n"}

tests = [
    (
        "C ILLIAC IV DO FORALL AND BINARY MASK\n"
        "      PROGRAM P1\n"
        "      INTEGER A(3, 4), SUM, I, J\n"
        "      BINARY MASK(3, 4)\n"
        "      DO 10 FORALL (I, J) / [1 ... 3] .C. [1 ... 4]\n"
        "         A(I, J) = I * J\n"
        "         MASK(I, J) = A(I, J) .GT. 4\n"
        "         IF (MASK(I, J)) SUM = SUM + A(I, J)\n"
        "   10 CONTINUE\n"
        "      PRINT *, SUM\n"
        "      STOP\n"
        "      END\n",
        "41\n",
    ),
    (
        "      PROGRAM P2\n"
        "      INTEGER V(5), K, ACC\n"
        "      DO 20 FORALL (K) / [1 ... 5]\n"
        "         V(K) = K ** 2\n"
        "   20 CONTINUE\n"
        "      ACC = ISQRT(V(4)) + MOD(V(5), 7)\n"
        "      PRINT *, ACC\n"
        "      STOP\n"
        "      END\n",
        "8\n",
    ),
    (
        "      PROGRAM P3\n"
        "      INTEGER I, RES\n"
        "      RES = 1\n"
        "      DO 30 I = 2, 5\n"
        "         RES = RES * I\n"
        "   30 CONTINUE\n"
        "      IF (RES .EQ. 120 .AND. .NOT. .FALSE.) THEN\n"
        '         WRITE(6, "(A)", ADVANCE="NO") "OK"\n'
        "      ELSE\n"
        '         WRITE(6, "(A)", ADVANCE="NO") "NO"\n'
        "      ENDIF\n"
        "      STOP\n"
        "      END\n",
        "OK",
    ),
]


def register(reg):
    reg(
        "ivtran60016",
        "exp60016e",
        [],
        tests,
        "pldb.io/concepts/ivtran.html",
    )
