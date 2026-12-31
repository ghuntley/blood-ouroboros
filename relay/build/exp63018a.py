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
        "MODULE Wrap;\n"
        "IMPORT Out;\n"
        "BEGIN\n"
        f'  Out.String("{_esc(a)}{D}{_esc(b)}")\n'
        "END Wrap.\n"
    )
    t.raw = raw
    t.k = "seneca63018"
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


wrap = {"seneca63018": emit}
labels = {
    "seneca63018": [
        "Seneca",
        "Oberon-V numerical vector language with ALL parallel loops, array constructors and Out / QuickJS",
    ]
}

tests = [
    (
        "MODULE VecAdd;\n"
        "IMPORT Out;\n"
        "CONST N = 4;\n"
        "TYPE Vec = ARRAY N OF INTEGER;\n"
        "VAR a, b, c: Vec; i: INTEGER;\n"
        "BEGIN\n"
        "  ALL i := 0 TO N - 1 DO\n"
        "    a[i] := i + 1;\n"
        "    b[i] := (i + 1) * 10\n"
        "  END;\n"
        "  c := a + b;\n"
        "  Out.Int(SUM(c), 0);\n"
        "  Out.Ln\n"
        "END VecAdd.\n",
        "110\n",
    ),
    (
        "MODULE Stencil;\n"
        "IMPORT Out;\n"
        "VAR v: ARRAY 5 OF INTEGER; i: INTEGER;\n"
        "BEGIN\n"
        "  v := [1, 2, 3, 4, 5];\n"
        "  (* Parallel ALL reads pre-update v values *)\n"
        "  ALL i := 1 TO 3 DO\n"
        "    v[i] := v[i - 1] + v[i + 1]\n"
        "  END;\n"
        "  Out.Int(v[1], 0); Out.String(\":\");\n"
        "  Out.Int(v[2], 0); Out.String(\":\");\n"
        "  Out.Int(v[3], 0)\n"
        "END Stencil.\n",
        "4:6:8",
    ),
    (
        "MODULE ProcTest;\n"
        "IMPORT Out;\n"
        "PROCEDURE Dot(n: INTEGER): INTEGER;\n"
        "VAR k, acc: INTEGER;\n"
        "BEGIN\n"
        "  acc := 0;\n"
        "  FOR k := 1 TO n DO acc := acc + k * k END;\n"
        "  RETURN acc\n"
        "END Dot;\n"
        "BEGIN\n"
        "  Out.Int(Dot(4), 0)\n"
        "END ProcTest.\n",
        "30",
    ),
]

bad = [
    "MODULE M; CONST N = 5; BEGIN N := 6 END M.",
    "MODULE M; VAR a: ARRAY 2 OF INTEGER; BEGIN a[5] := 1 END M.",
    "MODULE M; BEGIN Out.Int(1) END Wrong.",
]


def register(reg):
    reg(
        "seneca63018",
        "qjs",
        ["--std", "--script", "/tools/exp63018a_seneca63018.js"],
        tests,
        "en.wikipedia.org/wiki/Oberon-V",
    )
