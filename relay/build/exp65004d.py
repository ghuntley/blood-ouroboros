import json

D = "__INSERT_TABLE__"
KEY = "draco65004"
NAME = "Draco"
REF = "en.wikipedia.org/wiki/Draco_(programming_language)"


class Source(str):
    pass


def _esc_dquote(s):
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
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "proc main() void:\n"
        f"  write({_esc_dquote(left)});\n"
        f'  write("{D}");\n'
        f"  write({_esc_dquote(right)});\n"
        "corp;\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@DRACO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@DRACO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Chris Gray procedural language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "proc fib(int n) int:\n"
            "  if n <= 1 then return n; else return fib(n - 1) + fib(n - 2); fi;\n"
            "corp;\n"
            "proc main() void:\n"
            '  writeln("fib=", fib(10));\n'
            "corp;\n",
            "fib=55\n",
        ),
        (
            "proc main() void:\n"
            "  int i, acc;\n"
            "  acc := 0;\n"
            "  for i from 1 to 6 do\n"
            "    if i % 2 = 0 then acc := acc + i * 10; fi;\n"
            "  od;\n"
            '  writeln("even=", acc);\n'
            "corp;\n",
            "even=120\n",
        ),
        (
            "proc main() void:\n"
            "  ushort arr[4];\n"
            "  int k;\n"
            "  k := 0;\n"
            "  while k < 4 do arr[k] := (k + 1) * (k + 1); k := k + 1; od;\n"
            '  writeln(arr[0], ",", arr[1], ",", arr[2], ",", arr[3]);\n'
            "corp;\n",
            "1,4,9,16\n",
        ),
    ]
}

bad = {
    KEY: [
        "proc helper() void: writeln(1); corp;\n",
        "proc main() void: missing_proc(); corp;\n",
        "proc main() void: if 1 = 1 then writeln(1); corp;\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp65004d_draco.js"], tests[KEY], REF)
