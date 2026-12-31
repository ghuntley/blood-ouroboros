import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
    # Escape '!' as '!$033.' so any '!$' sequence in raw cannot trigger escape parsing,
    # and escape NUL '\x00' as '!$000.' for safety.
    return s.replace("!", "!$033.").replace("\x00", "!$000.")


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f"{_esc(a)}{D}{_esc(b)}")
    t.raw = raw
    t.k = "xxx60010"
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


wrap = {"xxx60010": emit}
labels = {
    "xxx60010": [
        "!$xxx.",
        "HTML-inspired markup with !$nnn. decimal character escapes / QuickJS",
    ]
}

tests = [
    ("!$072.!$101.!$108.!$108.!$111.", "Hello"),
    ("A!$032.!$066.!$010.", "A B\n"),
    ("!$033.!$036.xxx.", "!$xxx."),
]

bad = [
    "!$",
    "!$abc.",
    "!$999.",
    "!$065",
]


def register(reg):
    reg(
        "xxx60010",
        "qjs",
        ["--std", "--script", "/tools/exp60010g_xxx60010.js"],
        tests,
        "esolangs.org/wiki/!$xxx.",
    )
