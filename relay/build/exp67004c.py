import json

D = "__INSERT_TABLE__"
KEY = "cml67004"
NAME = "Concurrent ML"
REF = "en.wikipedia.org/wiki/Concurrent_ML"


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
        f"val _ = print {_esc_dquote(left)};\n"
        f'val _ = print "{D}";\n'
        f"val _ = print {_esc_dquote(right)};\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@CML_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@CML_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "John Reppy Concurrent ML synchronous event calculus / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "val c1 = channel ();\n"
            "val c2 = channel ();\n"
            "val _ = spawn (fn () => send (c2, 40));\n"
            "val v = sync (choose [\n"
            "  wrap (recvEvt c1, fn x => x + 1),\n"
            "  wrap (recvEvt c2, fn x => x + 2)\n"
            "]);\n"
            'val _ = print ("chosen=" ^ Int.toString v ^ "\\n");\n',
            "chosen=42\n",
        ),
        (
            "fun worker (ch, n) =\n"
            "  let val acc = n * n in send (ch, acc) end;\n"
            "val outCh = channel ();\n"
            "val _ = spawn (fn () => worker (outCh, 5));\n"
            "val _ = spawn (fn () => worker (outCh, 6));\n"
            "val total = recv outCh + recv outCh;\n"
            'val _ = print ("sumsq=" ^ Int.toString total ^ "\\n");\n',
            "sumsq=61\n",
        ),
        (
            "val r = sync (wrap (alwaysEvt 7, fn n => n * 3));\n"
            'val _ = print ("always=" ^ Int.toString r ^ "\\n");\n',
            "always=21\n",
        ),
    ]
}

bad = {
    KEY: [
        "val _ = sync never;\n",
        "val c = channel (); val _ = recv c;\n",
        "val x = unknownCmlVar + 1;\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp67004c_cml.js"], tests[KEY], REF)
