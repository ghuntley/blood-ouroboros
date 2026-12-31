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
    t = Source(
        f"io.write({_q(left)})\n"
        f'io.write("{D}")\n'
        f"io.write({_q(right)})\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP640_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "nelua64023": [
        "Nelua",
        "Statically-typed systems Lua dialect (record, enum, defer, switch, typed locals) / CPython WASI",
    ]
}

wrap = {"nelua64023": emit}

tests = [
    (
        "local record Vec2 { x: integer, y: integer }\n"
        "local function norm2(v: Vec2): integer\n"
        "  return v.x * v.x + v.y * v.y\n"
        "end\n"
        "local p: Vec2 = { x = 3, y = 4 }\n"
        'print("norm2=" .. tostring(norm2(p)))\n',
        "norm2=25\n",
    ),
    (
        "local enum Mode { Fast = 1, Safe = 2 }\n"
        "local m: integer = Mode.Safe\n"
        "local acc: integer = 0\n"
        "do\n"
        "  defer io.write(\"done\\n\") end\n"
        "  switch m\n"
        "    case Mode.Fast then acc = 10\n"
        "    case Mode.Safe then acc = 42\n"
        "    else acc = -1\n"
        "  end\n"
        "  io.write(\"acc=\" .. tostring(acc) .. \";\")\n"
        "end\n",
        "acc=42;done\n",
    ),
    (
        "local sum: integer = 0\n"
        "for i = 1, 6 do\n"
        "  sum = sum + i\n"
        "end\n"
        "print(sum)\n",
        "21\n",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "nelua-typed-99"),
        "PREFIX\nnelua-typed-99\nSUFFIX\n",
    ),
]

bad = {
    "nelua64023": [
        'local x: integer = "bad"\n',
        "print(undeclared_var)\n",
        "print(1 // 0)\n",
    ]
}


def register(reg):
    reg(
        "nelua64023",
        "python",
        ["-B", "/tools/exp64023d.py", "nelua64023"],
        tests,
        "nelua.io",
    )
