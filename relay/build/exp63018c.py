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
    t = Source(f'--write "{_esc(a)}{D}{_esc(b)}"\n')
    t.raw = raw
    t.k = "tpp63018"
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


wrap = {"tpp63018": emit}
labels = {
    "tpp63018": [
        "TPP",
        "Text Presentation Program slide directives, alignment and output blocks / QuickJS",
    ]
}

tests = [
    (
        "--title DemoDeck\n"
        "--author Ada\n"
        "--newpage intro\n"
        "--heading Overview\n"
        "Body text\n",
        "Title: DemoDeck\n"
        "Author: Ada\n"
        "--- Slide 2: intro ---\n"
        "[Overview]\n"
        "Body text\n",
    ),
    (
        "--\\\\ comment ignored\n"
        "--center HI\n"
        "--right OK\n",
        "                   HI\n"
        "                                      OK\n",
    ),
    (
        "--beginoutput\n"
        "line1\n"
        "--endoutput\n"
        "--beginshelloutput\n"
        "ls\n"
        "--endshelloutput\n",
        "  line1\n"
        "$ ls\n",
    ),
]

bad = [
    "--unknowncmd foo\n",
    "--beginoutput\nunclosed\n",
    "--endoutput\n",
]


def register(reg):
    reg(
        "tpp63018",
        "qjs",
        ["--std", "--script", "/tools/exp63018c_tpp63018.js"],
        tests,
        "rosettacode.org/wiki/Category:TPP",
    )
