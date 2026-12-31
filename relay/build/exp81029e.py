import json

D = "__INSERT_TABLE__"
K = "verse81029"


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


def emit_verse(raw: str) -> Source:
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("Verse println emits a trailing newline; raw must end with LF")
    left, right = raw[:-1].split(D)
    code = f'func main(){{\n    println("{_esc(left)}{D}{_esc(right)}");\n}}\n'
    res = Source(code)
    res.raw = raw
    res.k = K
    assert res.count(D) == 1 and res.isascii()
    return res


def dyn(d: str, k: str = K) -> str:
    assert isinstance(d, str) and d.isascii()
    return _esc(d)


def _slot(t: str) -> str:
    m = "@@VERSE_SLOT@@"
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
        "Verse",
        "Strictly typed C-style language (func, Int/Float/Bool/Char/String, if/else, recursion, println) / QuickJS WASI",
        "https://github.com/fDero/Verse",
        emit_verse,
        [
            (
                "func main(){\n"
                '    println("Hello world!");\n'
                "}\n",
                "Hello world!\n",
            ),
            (
                "func fibo(n : Int){\n"
                "    if (n < 2) {\n"
                "        return 1;\n"
                "    } else {\n"
                "        return fibo(n - 1) + fibo(n - 2);\n"
                "    }\n"
                "}\n"
                "func main(){\n"
                "    println(fibo(6));\n"
                "}\n",
                "13\n",
            ),
            (
                "func main(){\n"
                "    var x : Int = 6;\n"
                "    var y : Float = 9.4;\n"
                "    var f : Bool = false;\n"
                "    var c : Char = 'z';\n"
                '    var s : String = "ok";\n'
                '    println(s + ":" + x + ":" + y + ":" + f + ":" + c);\n'
                "}\n",
                "ok:6:9.4:false:z\n",
            ),
        ],
        [
            'func main(){ var x : Int = "bad"; }',
            "func helper(){ println(1); }",
            'func main(){ println("unclosed); }',
            "func main(){ var x : Int = 1 / 0; }",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit for k, (_, _, _, emit, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, "qjs", ["--std", "--script", f"/tools/exp81029e_{k}.js"], tests, ref)
