import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


labels = {
    "leszek76029": [
        "Leszek",
        "Non-imperative string-rewriting calculus (\\O \\C \\G \\T \\E \\+ \\* etc.) / Python WASI",
    ]
}


def _esc(s):
    return s.replace("\\", "\\\\")


def _count_unescaped(s, delim):
    cnt = 0
    idx = 0
    while True:
        idx = s.find(delim, idx)
        if idx == -1:
            break
        bs = 0
        k = idx - 1
        while k >= 0 and s[k] == "\\":
            bs += 1
            k -= 1
        if (bs & 1) == 0:
            cnt += 1
        idx += 1
    return cnt


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    delim = "\x1f"
    e_left = _esc(left)
    e_right = _esc(right)
    occ = _count_unescaped(e_left, delim) + 1
    code = (
        f"\\O\\G3.\\G{len(left)}.{e_left}"
        f"\\C\\{delim}{occ}."
        f"\\G{len(right)}.{e_right}"
        f"{delim}{D}{delim}"
    )
    res = Source(code)
    res.raw = raw
    return res


def dyn(d, k="leszek76029"):
    return d


def js_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"const d = '{D}';\n"
        f"std.out.puts({json.dumps(a + tag + b)}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    assert isinstance(t, str) and t.isascii() and t.count(D) == 1
    tag = "@@TBL@@"
    while tag in t:
        tag = "@" + tag + "@"
    a, b = t.split(D)
    return (
        f"d = '{D}'\n"
        f"print({json.dumps(a + tag + b)}.replace({json.dumps(tag)}, d), end='')\n"
    )


wrap = {"leszek76029": emit}

tests = [
    (
        r"\O\C\.1.Hello World!",
        "Hello World!",
    ),
    (
        r"\E\=%\C\|1.\N\T\C\|.\C\%3.\E\=%\C\|1.\N\O\D|Leszek Rewrite!%|",
        "Leszek Rewrite!",
    ),
    (
        r"\O\+\*3.4.5.",
        "17.",
    ),
    (
        r"\O\T\C\..\T\Da.\T\C\.1.\C\a1.",
        r"\O\T\C\..\T\Da.\T\C\.1.\C\a1.",
    ),
]

bad = {
    "leszek76029": [
        "",
        "trailing_dangling\\",
        r"\O1.\C\|.",
    ]
}


def register(reg):
    reg(
        "leszek76029",
        "python",
        ["-B", "/tools/exp76029a.py", "leszek76029"],
        tests,
        "esolangs.org/wiki/Leszek",
    )
