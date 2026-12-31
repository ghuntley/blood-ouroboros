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
        "def @main() -> i32 {\n"
        "  @entry():\n"
        f'    print.str "{_esc(a)}{D}{_esc(b)}"\n'
        "    ret 0\n"
        "}\n"
    )
    t.raw = raw
    t.k = "flameir66027"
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


wrap = {"flameir66027": emit}
labels = {
    "flameir66027": [
        "flame-ir",
        "Flame compiler textual SSA intermediate representation with block parameters / QuickJS",
    ]
}

tests = [
    (
        "def @main() -> i32 {\n"
        "  @entry():\n"
        "    %0 = const.i32 6\n"
        "    %1 = const.i32 7\n"
        "    %2 = mul.i32 %0, %1\n"
        "    print.i32 %2\n"
        "    ret %2\n"
        "}\n",
        "42",
    ),
    (
        "def @main() -> i32 {\n"
        "  @entry():\n"
        "    br @loop(1, 0)\n"
        "  @loop(%i : i32, %acc : i32):\n"
        "    %cond = cmp.le %i, 5\n"
        "    cond_br %cond, @step, @done(%acc)\n"
        "  @step():\n"
        "    %acc2 = add.i32 %acc, %i\n"
        "    %i2 = add.i32 %i, 1\n"
        "    br @loop(%i2, %acc2)\n"
        "  @done(%res : i32):\n"
        "    print.i32 %res\n"
        "    ret %res\n"
        "}\n",
        "15",
    ),
    (
        "def @fib(%n : i32) -> i32 {\n"
        "  @entry():\n"
        "    %c = cmp.le %n, 1\n"
        "    cond_br %c, @base, @rec\n"
        "  @base():\n"
        "    ret %n\n"
        "  @rec():\n"
        "    %n1 = sub.i32 %n, 1\n"
        "    %n2 = sub.i32 %n, 2\n"
        "    %a = call @fib(%n1)\n"
        "    %b = call @fib(%n2)\n"
        "    %s = add.i32 %a, %b\n"
        "    ret %s\n"
        "}\n"
        "def @main() -> i32 {\n"
        "  @entry():\n"
        "    %r = call @fib(8)\n"
        "    print.i32 %r\n"
        "    ret %r\n"
        "}\n",
        "21",
    ),
]

bad = [
    "def @main() -> i32 { @entry(): %0 = const.i32 1 }",
    "def @main() -> i32 { @entry(): print.i32 %missing\n ret 0 }",
    "def @helper() -> i32 { @entry(): ret 1 }",
]


def register(reg):
    reg(
        "flameir66027",
        "qjs",
        ["--std", "--script", "/tools/exp66027a_flameir66027.js"],
        tests,
        "github.com/jonathanvdc/flame",
    )
