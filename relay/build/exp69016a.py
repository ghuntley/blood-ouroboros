import json

D = "__INSERT_TABLE__"
KEY = "crack69016"
NAME = "Crack"
REF = "rosettacode.org/wiki/Category:Crack"


class Source(str):
    pass


def _esc_dq(s):
    if "\\" not in s and '"' not in s and "\n" not in s and "\r" not in s and "\t" not in s:
        return s
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "import crack.io cout;\n"
        f'cout.write("{_esc_dq(left)}");\n'
        f'cout.write("{D}");\n'
        f'cout.write("{_esc_dq(right)}");\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@CRACK_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@CRACK_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "Crack (typed C/Java-like scripting with backtick interpolation / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "// comment only\n",
    "import crack.io cout;\nint x = 5;\n",
    'cout.write("unterminated);\n',
    "unknownVar = 1;\ncout `x`;\n",
]
tests = [
    (
        "import crack.io cout;\n"
        "cout `Hello world!\\n`;\n",
        "Hello world!\n",
    ),
    (
        "// While loop & backtick interpolation\n"
        "import crack.io cout;\n"
        "i := 16;\n"
        "while (i > 1) {\n"
        "    cout `$i `;\n"
        "    i = i / 2;\n"
        "}\n"
        "cout `done\\n`;\n",
        "16 8 4 2 done\n",
    ),
    (
        "/* Recursive typed function & conditional */\n"
        "import crack.io cout;\n"
        "int fib(int n) {\n"
        "    if (n <= 1) return n;\n"
        "    else return fib(n - 1) + fib(n - 2);\n"
        "}\n"
        "res := fib(9);\n"
        "cout `fib=${res}\\n`;\n",
        "fib=34\n",
    ),
    (
        "# For loop, class & methods\n"
        "import crack.io cout;\n"
        "class Acc {\n"
        "    int total = 0;\n"
        "    void add(int v) { total += v; }\n"
        "}\n"
        "Acc a = Acc();\n"
        "for (int k = 1; k <= 5; k++) a.add(k);\n"
        "t := a.total;\n"
        "cout `sum=$t\\n`;\n",
        "sum=15\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp69016a.py", KEY], tests, REF)
