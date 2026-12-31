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
    t = Source(
        "PROGRAM WRAP\n"
        f'  WRITE(*, "(A)", ADVANCE="NO") "{_esc(a)}{D}{_esc(b)}"\n'
        "END PROGRAM WRAP\n"
    )
    t.raw = raw
    t.k = "hpf61021"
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


wrap = {"hpf61021": emit}
labels = {
    "hpf61021": [
        "HPF",
        "High Performance Fortran !HPF$ PROCESSORS/DISTRIBUTE, FORALL and PURE / QuickJS",
    ]
}

tests = [
    (
        "PROGRAM SHIFT_TEST\n"
        "  INTEGER :: A(5)\n"
        "  !HPF$ PROCESSORS P(2)\n"
        "  !HPF$ DISTRIBUTE (BLOCK) :: A\n"
        "  INTEGER :: I\n"
        "  FORALL (I = 1:5) A(I) = I * 10\n"
        "  ! Parallel FORALL snapshot: A(2..4) gets shifted values simultaneously\n"
        "  FORALL (I = 2:4)\n"
        "    A(I) = A(I - 1) + A(I + 1)\n"
        "  END FORALL\n"
        "  PRINT *, A(2), A(3), A(4)\n"
        "END PROGRAM SHIFT_TEST\n",
        "40 60 80\n",
    ),
    (
        "PROGRAM DIAG\n"
        "  INTEGER :: M(3, 3), I, J, S\n"
        "  !HPF$ PROCESSORS GRID(2, 2)\n"
        "  !HPF$ DISTRIBUTE M(BLOCK, CYCLIC) ONTO GRID\n"
        "  FORALL (I = 1:3, J = 1:3) M(I, J) = 0\n"
        "  FORALL (I = 1:3, J = 1:3, I == J) M(I, J) = I * I\n"
        "  S = M(1, 1) + M(2, 2) + M(3, 3)\n"
        "  PRINT *, S\n"
        "END PROGRAM DIAG\n",
        "14\n",
    ),
    (
        "PROGRAM PURE_FN\n"
        "  INTEGER :: X(3), I\n"
        "  FORALL (I = 1:3) X(I) = SQ(I + 1)\n"
        "  PRINT *, X(1), X(2), X(3)\n"
        "END PROGRAM PURE_FN\n"
        "PURE FUNCTION SQ(N) RESULT(R)\n"
        "  INTEGER :: N, R\n"
        "  R = N * N\n"
        "END FUNCTION SQ\n",
        "4 9 16\n",
    ),
]

bad = [
    "PROGRAM BAD\n  INTEGER :: A(4)\n  !HPF$ DISTRIBUTE (BLOCK, BLOCK) :: A\nEND PROGRAM BAD\n",
    "PROGRAM BAD\n  INTEGER :: A(3)\n  PRINT *, A(9)\nEND PROGRAM BAD\n",
    "PROGRAM UNCLOSED\n  PRINT *, 1\n",
]


def register(reg):
    reg(
        "hpf61021",
        "qjs",
        ["--std", "--script", "/tools/exp61021c_hpf61021.js"],
        tests,
        "en.wikipedia.org/wiki/High_Performance_Fortran",
    )
