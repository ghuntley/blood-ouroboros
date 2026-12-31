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
        "module Wrap {\n"
        "  controlled done : bool;\n"
        "  initially { done = false; }\n"
        "  transitions {\n"
        "    when (!done) -> {\n"
        f'      emit("{_esc(a)}{D}{_esc(b)}");\n'
        "      done = true;\n"
        "    }\n"
        "  }\n"
        "}\n"
    )
    t.raw = raw
    t.k = "sol60010"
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


wrap = {"sol60010": emit}
labels = {
    "sol60010": [
        "SOL",
        "Synchronous reactive modules, monitored/controlled state, transitions and guarantees / QuickJS",
    ]
}

tests = [
    (
        "module Counter {\n"
        "  controlled n : int;\n"
        "  initially { n = 1; }\n"
        "  transitions {\n"
        "    when (n <= 4) -> {\n"
        "      emit(n);\n"
        "      n = n + 1;\n"
        "    }\n"
        "  }\n"
        "  guarantee { n >= 1 && n <= 5; }\n"
        "}\n",
        "1234",
    ),
    (
        "module Gate {\n"
        "  type Mode = enum { INIT, OPEN, LOCKED };\n"
        "  monitored key : int sequence [1, 2, 0];\n"
        "  controlled mode : Mode;\n"
        "  initially { mode = INIT; }\n"
        "  transitions {\n"
        "    when (key == 2 && mode != LOCKED) -> { mode = OPEN; emit(\"OK:\"); }\n"
        "    when (key == 0) -> { mode = LOCKED; emit(\"LOCK\"); }\n"
        "  }\n"
        "  guarantee { mode != OPEN || key != 0; }\n"
        "}\n",
        "OK:LOCK",
    ),
    (
        "module Acc {\n"
        "  monitored x : int sequence [10, 20, 12];\n"
        "  controlled sum : int;\n"
        "  initially { sum = 0; }\n"
        "  transitions {\n"
        "    when (x > 0) -> {\n"
        "      sum = sum + x;\n"
        "      if (sum == 42) { emit(\"42\\n\"); halt; }\n"
        "    }\n"
        "  }\n"
        "  guarantee { sum >= 0; }\n"
        "}\n",
        "42\n",
    ),
]

bad = [
    "module Bad {\n  controlled x : int;\n  initially { x = -1; }\n  guarantee { x >= 0; }\n}\n",
    "module Bad {\n  monitored m : int;\n  initially { m = 5; }\n}\n",
    "module Bad { unclosed",
]


def register(reg):
    reg(
        "sol60010",
        "qjs",
        ["--std", "--script", "/tools/exp60010f_sol60010.js"],
        tests,
        "en.wikipedia.org/wiki/Secure_Operations_Language",
    )
