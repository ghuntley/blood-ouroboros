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
    t = Source(f'(PRINC "{_esc(a)}{D}{_esc(b)}")\n')
    t.raw = raw
    t.k = "magmalisp66027"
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


wrap = {"magmalisp66027": emit}
labels = {
    "magmalisp66027": [
        "MagmaLISP",
        "Pisa 1975 Lisp with first-class CCONTEXT/RESUME/SUSPEND/SPACK/SACT contexts / Python",
    ]
}

tests = [
    (
        "(DEFINE C (CCONTEXT (LAMBDA (N)\n"
        "  (LET ((ACC (* N 2)))\n"
        "    (SETQ ACC (+ ACC (SUSPEND ACC)))\n"
        "    (+ ACC 2)))))\n"
        "(DEFINE A (RESUME C 10))\n"
        "(DEFINE B (RESUME C 20))\n"
        "(PRINC A) (PRINC \":\") (PRINC B)\n",
        "20:42",
    ),
    (
        "(DEFINE C (CCONTEXT (LAMBDA (X)\n"
        "  (SUSPEND X)\n"
        "  (+ X 10))))\n"
        "(RESUME C 5)\n"
        "(DEFINE V0 (SPACK C 'X))\n"
        "(SACT C 'X 32)\n"
        "(DEFINE V1 (RESUME C NIL))\n"
        "(PRINC V0) (PRINC \"->\") (PRINC V1)\n",
        "5->42",
    ),
    (
        "(DEFINE (FACT N)\n"
        "  (COND ((= N 0) 1)\n"
        "        (T (* N (FACT (- N 1))))))\n"
        "(PRINC (FACT 6))\n",
        "720",
    ),
]

bad = [
    "(RESUME 123 1)",
    "(SUSPEND 1)",
    "(DEFINE X (1 2",
]


def register(reg):
    reg(
        "magmalisp66027",
        "python",
        ["-B", "/tools/exp66027d.py", "magmalisp66027"],
        tests,
        "ijcai.org/Proceedings/75/Papers/081.pdf",
    )
