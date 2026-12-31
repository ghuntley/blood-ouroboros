import json

D = "__INSERT_TABLE__"
K = "whimsy80029"


class Source(str):
    pass


labels = {
    K: [
        "WhimsyScript",
        "Playful spell-themed esolang (*twinkle*, *shine*, *sparkle*, *glisten*, *glow* loops, *wink*) / QuickJS",
    ]
}


def _esc(s):
    out = []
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
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'*twinkle*\n*shine* "{_esc(left)}{D}{_esc(right)}"\n*wink*\n'
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k=K):
    return d


def _slot(t):
    tag = "@@WHIMSY_SLOT@@"
    while tag in t:
        tag = "@" + tag + "@"
    return tag


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = _slot(t)
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = _slot(t)
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {K: emit}

tests = [
    (
        '*twinkle*\n*shine* "Hello, World!"\n*wink*\n',
        "Hello, World!",
    ),
    (
        '*twinkle*\n*shine* 4 *sparkle* 3 *glisten* 2\n*wink*\n',
        "5",
    ),
    (
        '*twinkle*\n*glow* 2 *sparkle* 1\n  *shine* "Looping!"\n  *glow* 2\n    *shine* "*"\n*wink*\n',
        "Looping!**Looping!**Looping!**",
    ),
    (
        '*twinkle*\n*shine* "PREFIX\\n" *sparkle* ("A" *sparkle* (10 *glisten* 3))\n*wink*\n',
        "PREFIX\nA7",
    ),
]

bad = {
    K: [
        '*shine* "missing twinkle"\n*wink*\n',
        '*twinkle*\n*shine* "missing wink"\n',
        '*twinkle*\n*unknown* 1\n*wink*\n',
        '*twinkle*\n*glow* -1\n  *shine* "x"\n*wink*\n',
    ]
}


def register(reg):
    reg(
        K,
        "qjs",
        ["--std", "--script", "/tools/exp80029c_whimsy80029.js"],
        tests,
        "https://esolangs.org/wiki/WhimsyScript",
    )
