import json

D = "__INSERT_TABLE__"
KEY = "tmg65014"
NAME = "TMG"
REF = "pldb.io/concepts/tmg.html"


class Source(str):
    pass


def _esc_angle(s):
    if "\\" not in s and ">" not in s and not s.startswith("<"):
        return s
    res = s.replace("\\", "\\\\").replace(">", "\\>")
    if res.startswith("<"):
        res = "\\" + res
    return res


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f"begin: parse(( = {{ <{_esc_angle(left)}><{D}><{_esc_angle(right)}> }} ));\n"
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@TMG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/>/g,'\\\\>');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@TMG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('>', '\\\\>')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "TMG (Bell Labs TransMoGrifier compiler-compiler / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "/* comment only */\n",
    "begin: undefined_rule;\n",
    "begin: ;\n",
    "broken\n",
]
tests = [
    (
        "/* Classic Rosetta Code TMG Hello World */\n"
        "begin: parse(( = { <Hello, World!> * } ));\n",
        "Hello, World!\n",
    ),
    (
        "/* Arithmetic and semantic predicates */\n"
        "prog:  [x = 6] [y = 7] [z = x * y] parse(out);\n"
        "out:   decimal(z) = { <ans=> 1 * };\n"
        "x: 0; y: 0; z: 0;\n",
        "ans=42\n",
    ),
    (
        "/* Alternation, backtracking, and slash failure */\n"
        "main:  parse(pair);\n"
        "pair:  check_a | check_b;\n"
        "check_a: [v = 1] [v == 2?] = { <bad> };\n"
        "check_b: [v = 9] [v > 5?] = { <picked-b> * };\n"
        "v: 0;\n",
        "picked-b\n",
    ),
    (
        "/* Countdown loop via slash continuation and proc */\n"
        "prog:  step/done;\n"
        "step:  [n > 0?] [n = n - 1] parse(( decimal(n) = { 1 } )) step;\n"
        "done:  parse(( = { * } ));\n"
        "n: 4;\n",
        "3210\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65014a.py", KEY], tests, REF)
