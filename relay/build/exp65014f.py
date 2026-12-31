import json

D = "__INSERT_TABLE__"
KEY = "h065014"
NAME = "H0 (Human Zero)"
REF = "pldb.io/concepts/human-zero.html"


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
    code = f'>+1\n0 a\\b"{_esc_dq(left)}" :wr\ta b\\b"{D}" :wr\tb c\\b"{_esc_dq(right)}" :wr\tc :fl\n'
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@H0_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@H0_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "H0 (Human Zero) (Tape prefix-register + >+S formulas / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "# no >+ header\n0 :wr\t\\b\"x\"\n",
    ">+1\n# only header\n",
    ">+1\n0 .z\n",
    ">+1\n0 a\\b\"unterminated\n",
]
tests = [
    (
        '>+1\n'
        '0 a\\b"Hello from H0.\\n" ?D:!\taZa.1 :fl\n',
        "Hello from H0.\n",
    ),
    (
        '>+1\n'
        '# Prefix arithmetic & loop @count\n'
        '0 a0 @5(+ab) :ou\ta :wr\t\\b"\\n" :fl\n',
        "10\n",
    ),
    (
        '>+1\n'
        '# Calling named section and slice ops\n'
        '0 a\\b"abcdef" bV a1 4 c:twice\t+Zb 1 :wr\tb :wr\t\\b":" :ou\tc :fl\n'
        '1-twice *2a\n',
        "bcd:8",
    ),
    (
        '>+S\n'
        '# Named formula invocation\n'
        '0 a:batches\t17\t4 :ou\ta :wr\t\\b"\\n" :fl\n'
        '2batches {|tasks,workers|ceil_div(tasks, workers)}\n',
        "5\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65014a.py", KEY], tests, REF)
