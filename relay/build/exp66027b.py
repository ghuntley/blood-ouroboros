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
        "sil @main : $() -> Int64 {\n"
        "bb0:\n"
        f'  %0 = string_literal utf8 "{_esc(a)}{D}{_esc(b)}"\n'
        '  %1 = builtin "print_utf8"(%0 : $Builtin.RawPointer) : $()\n'
        "  %2 = integer_literal $Builtin.Int64, 0\n"
        "  return %2 : $Builtin.Int64\n"
        "}\n"
    )
    t.raw = raw
    t.k = "swiftsil66027"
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


wrap = {"swiftsil66027": emit}
labels = {
    "swiftsil66027": [
        "Swift SIL",
        "Swift Intermediate Language SSA control-flow IR with block args and builtins / Python",
    ]
}

tests = [
    (
        "sil @main : $() -> Int64 {\n"
        "bb0:\n"
        "  %0 = integer_literal $Builtin.Int64, 6\n"
        "  %1 = integer_literal $Builtin.Int64, 7\n"
        '  %2 = builtin "mul_Int64"(%0 : $Builtin.Int64, %1 : $Builtin.Int64) : $Builtin.Int64\n'
        '  %3 = builtin "print_int64"(%2 : $Builtin.Int64) : $()\n'
        "  return %2 : $Builtin.Int64\n"
        "}\n",
        "42",
    ),
    (
        "sil @main : $() -> Int64 {\n"
        "bb0:\n"
        "  %0 = integer_literal $Builtin.Int64, 1\n"
        "  %1 = integer_literal $Builtin.Int64, 0\n"
        "  %2 = integer_literal $Builtin.Int64, 5\n"
        "  br bb1(%0 : $Builtin.Int64, %1 : $Builtin.Int64)\n"
        "bb1(%i : $Builtin.Int64, %s : $Builtin.Int64):\n"
        '  %c = builtin "cmp_sle_Int64"(%i : $Builtin.Int64, %2 : $Builtin.Int64) : $Builtin.Int1\n'
        "  cond_br %c, bb2, bb3(%s : $Builtin.Int64)\n"
        "bb2:\n"
        '  %s2 = builtin "add_Int64"(%s : $Builtin.Int64, %i : $Builtin.Int64) : $Builtin.Int64\n'
        '  %i2 = builtin "add_Int64"(%i : $Builtin.Int64, %0 : $Builtin.Int64) : $Builtin.Int64\n'
        "  br bb1(%i2 : $Builtin.Int64, %s2 : $Builtin.Int64)\n"
        "bb3(%out : $Builtin.Int64):\n"
        '  %p = builtin "print_int64"(%out : $Builtin.Int64) : $()\n'
        "  return %out : $Builtin.Int64\n"
        "}\n",
        "15",
    ),
    (
        "sil @sq : $(Builtin.Int64) -> Builtin.Int64 {\n"
        "bb0(%n : $Builtin.Int64):\n"
        '  %r = builtin "mul_Int64"(%n : $Builtin.Int64, %n : $Builtin.Int64) : $Builtin.Int64\n'
        "  return %r : $Builtin.Int64\n"
        "}\n"
        "sil @main : $() -> Int64 {\n"
        "bb0:\n"
        "  %0 = integer_literal $Builtin.Int64, 9\n"
        "  %1 = function_ref @sq : $(Builtin.Int64) -> Builtin.Int64\n"
        "  %2 = apply %1(%0) : $(Builtin.Int64) -> Builtin.Int64\n"
        '  %3 = builtin "print_int64"(%2 : $Builtin.Int64) : $()\n'
        "  return %2 : $Builtin.Int64\n"
        "}\n",
        "81",
    ),
]

bad = [
    "sil @main : $() -> Int64 { bb0: %0 = integer_literal $Builtin.Int64, 1 }",
    'sil @main : $() -> Int64 { bb0: %0 = builtin "print_int64"(%missing : $Builtin.Int64) : $()\n return %0 : $Builtin.Int64 }',
    "sil @helper : $() -> Int64 { bb0: %0 = integer_literal $Builtin.Int64, 0\n return %0 : $Builtin.Int64 }",
]


def register(reg):
    reg(
        "swiftsil66027",
        "python",
        ["-B", "/tools/exp66027b.py", "swiftsil66027"],
        tests,
        "pldb.io/concepts/swift-il.html",
    )
