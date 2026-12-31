import json

D = "__INSERT_TABLE__"
K = "eplk81029"


class Source(str):
    pass


def _esc(s: str) -> str:
    return (
        s.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def emit_eplk(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'print("{_esc(left)}{D}{_esc(right)}")\n'
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def _slot(t: str) -> str:
    m = "@@EPLK_SLOT@@"
    while m in t:
        m = "@" + m + "@"
    return m


def py_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        "enc = (\n"
        "    d.replace('\\\\', '\\\\\\\\')\n"
        "    .replace('\"', '\\\\\"')\n"
        "    .replace('\\n', '\\\\n')\n"
        "    .replace('\\r', '\\\\r')\n"
        "    .replace('\\t', '\\\\t')\n"
        ")\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, enc), end='')\n"
    )


def js_wrap(t) -> str:
    s = str(t)
    assert s.count(D) == 1 and s.isascii()
    slot = _slot(s)
    body = s.replace(D, slot)
    return (
        f"const d = {json.dumps(D)};\n"
        "const enc = d.replace(/\\\\/g, \"\\\\\\\\\")"
        ".replace(/\"/g, \"\\\\\\\"\")"
        ".replace(/\\n/g, \"\\\\n\")"
        ".replace(/\\r/g, \"\\\\r\")"
        ".replace(/\\t/g, \"\\\\t\");\n"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(enc));\n"
    )


SPECS = {
    K: (
        "eplk",
        "Extensible scripting language (var, fun arrow/block, if/elif/else expr, for/while, print/println) / QuickJS WASI",
        "https://github.com/iyxan23/eplk",
        emit_eplk,
        [
            (
                'fun greet(name) -> "Hello, " + name + "!"\n'
                'println(greet("Iyxan23"))\n'
                'println(if (true) "ok" else "no")\n',
                "Hello, Iyxan23!\nok\n",
            ),
            (
                "var number = 10\n"
                "var myList = [10, 20, 30, 40]\n"
                "for (var index = 0; index < 3; index++) {\n"
                "    number++\n"
                '    print("i=")\n'
                "    println(index)\n"
                "}\n"
                "println(myList[2] + number)\n",
                "i=0\ni=1\ni=2\n43\n",
            ),
            (
                "fun fib(n) {\n"
                "    if (n < 2) { return n }\n"
                "    elif (n == 2) { return 1 }\n"
                "    else { return fib(n - 1) + fib(n - 2) }\n"
                "}\n"
                "var k = 7\n"
                "while (k > 5) {\n"
                "    println(fib(k))\n"
                "    k--\n"
                "}\n",
                "13\n8\n",
            ),
        ],
        [
            'print("unterminated)',
            "var x = 1 / 0",
            "println(missing)",
            "if (true) { println(1)",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029c_{k}.js"], tests, ref)
