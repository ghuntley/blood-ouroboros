import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(f'agent Wrap {{ start -> write({_q(left)}, "{D}", {_q(right)}); }}\nrun(1);\n')
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP610_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "metatem61030": [
        "Concurrent METATEM",
        "Executable temporal logic agents (start, last, next, sometime, always, send) / CPython WASI",
    ]
}

wrap = {"metatem61030": emit}

tests = [
    (
        "agent Counter {\n"
        "  start -> n := 1 & tick;\n"
        "  last(tick) & n < 4 -> n := n + 1 & tick;\n"
        "  tick -> write(n);\n"
        "}\n"
        "run(4);\n",
        "1234",
    ),
    (
        "agent Sender {\n"
        "  start -> send(\"Receiver\", \"ping\") & sometime(ready);\n"
        "  pong & last(ready) -> write(\"pong!\");\n"
        "}\n"
        "agent Receiver {\n"
        "  ping -> send(\"Sender\", \"pong\");\n"
        "}\n"
        "run(3);\n",
        "pong!",
    ),
    (
        "agent Guard {\n"
        "  start -> always(ok) & go;\n"
        "  since(ok, go) & last(go) -> write(\"PASS\");\n"
        "}\n"
        "run(2);\n",
        "PASS",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "metatem61030": [
        "agent Bad { start -> p & ~p; }\nrun(1);\n",
        "agent Bad { start -> write(undef); }\nrun(1);\n",
        "run(0);\n",
    ]
}

ref = "en.wikipedia.org/wiki/Concurrent_MetateM"


def register(reg):
    reg("metatem61030", "python", ["-B", "/tools/exp61030a.py", "metatem61030"], tests, ref)
