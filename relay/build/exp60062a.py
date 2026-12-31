import json

D = "__INSERT_TABLE__"
KEY = "boil60062"
NAME = "BOIL"
REF = "pldb.io/concepts/boil.html"


class Source(str):
    pass


def _c_str(s):
    out = ['"']
    for ch in s:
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
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append(f"\\x{ord(ch):02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "{\n"
        f"  printf({_c_str(left)});\n"
        f'  printf("{D}");\n'
        f"  printf({_c_str(right)});\n"
        "}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@BOIL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)}"
        ".split('\\\\').join('\\\\\\\\')"
        ".split('\"').join('\\\\\"')"
        ".split('\\n').join('\\\\n')"
        ".split('\\r').join('\\\\r')"
        ".split('\\t').join('\\\\t');"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@BOIL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = ({json.dumps(D)}.replace('\\\\', '\\\\\\\\')"
        ".replace('\"', '\\\\\"')"
        ".replace('\\n', '\\\\n')"
        ".replace('\\r', '\\\\r')"
        ".replace('\\t', '\\\\t'))\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "netEstate 1998 C-like interpreter with dynamic [expr, block] reflection and strings / C17 WASI"]
}
wrap = {KEY: emit}
bad = [
    "{ printf(undef_var); }",
    "{ long x = ; }",
    "{ unknown_func(1); }",
    "{ long a = 5 / 0; }",
    '{ string s; printf(s + "x"); }',
]
tests = [
    (
        "{\n"
        '  string s = "startblock\\n";\n'
        "  {\n"
        '    string s = "subblock 1\\n";\n'
        "    {\n"
        '      string s = "subblock 2\\n";\n'
        '      printf(s + ["s", 1] + ["s", 2] + ["s", -1]);\n'
        "    }\n"
        "  }\n"
        "}\n",
        "subblock 2\nsubblock 1\nstartblock\nstartblock\n",
    ),
    (
        "{\n"
        "  long fact(long n) {\n"
        "    if (n <= 1) return 1;\n"
        "    return n * fact(n - 1);\n"
        "  }\n"
        '  string fn = "fact";\n'
        "  string undef_s;\n"
        '  printf((string)[fn](6) + " " + (string)defined(undef_s));\n'
        "}\n",
        "720 0",
    ),
    (
        "{\n"
        '  string acc = "";\n'
        "  for (unsigned long i = 0; i < 5; i++) {\n"
        '    if (i == 2) continue;\n'
        "    acc += (string)(i * i);\n"
        "  }\n"
        '  printf(strtoupper(substr(acc, 1, 3)) + ":" + (string)strlen(acc));\n'
        "}\n",
        "191:5",
    ),
]


def register(reg):
    reg(KEY, "exp60062a", [], tests, REF)
