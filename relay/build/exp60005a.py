import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_escape(s):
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
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["main(){"]
    if a:
        parts.append('printf("%s","' + _c_escape(a) + '");')
    parts.append('printf("%s","' + D + '");')
    if b:
        parts.append('printf("%s","' + _c_escape(b) + '");')
    parts.append("}\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def dyn(d, k="smallc60005"):
    return _c_escape(d)


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "smallc60005": [
        "Small-C",
        "Ron Cain / Hendrix Small-C subset (K&R params, char/int, pointers, 1D arrays, while, putchar/puts/printf) / C17 WASI",
    ]
}

wrap = {"smallc60005": emit}

tests = [
    (
        'fact(n) int n; { if (n <= 1) return 1; return n * fact(n - 1); }\nmain() { printf("%d\\n", fact(6)); }\n',
        "720\n",
    ),
    (
        "main() { char buf[8]; char *p; buf[0]='A'; buf[1]='B'+1; buf[2]=0; p=buf; while (*p) putchar(*p++); }\n",
        "AC",
    ),
    (
        'int acc;\nstep(x) int x; { if (x % 2 == 0) acc = acc + x; else acc = acc - 1; }\nmain() { int i; acc = 10; i = 1; while (i <= 5) { step(i); i++; } printf("%d", acc); }\n',
        "13",
    ),
]

bad = [
    "main() { x = ; }",
    "int foo() { return 1; }",
    "main() { unknown_fn(); }",
]


def register(reg):
    reg("smallc60005", "exp60005a", [], tests, "en.wikipedia.org/wiki/Small-C")
