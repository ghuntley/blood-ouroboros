import json

D = "__INSERT_TABLE__"
KEY = "rpscript65014"
NAME = "rpscript"
REF = "pldb.io/concepts/rpscript.html"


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
    code = f'stdout "{_esc_dq(left)}"\nstdout "{D}"\nstdout "{_esc_dq(right)}"\n'
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@RPS_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@RPS_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "RPScript (Ramda-backed pipe automation scripting / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "; comment only\n",
    "as 'x' 42\n",
    "nonexistent-verb 1 2\n",
    'log "unterminated\n',
]
tests = [
    (
        '; Repeat and case transform\n'
        'log repeat "ha" 3\n'
        'to-upper "ok" | log __\n',
        "hahaha\nOK\n",
    ),
    (
        '; Pipe chain with map, filter, and reduce\n'
        'range 1 6 | map ($x) => (multiply $x $x) __ | as "sq"\n'
        'filter ($v) => (gt $v 5) $sq | sum __ | log __\n',
        "50\n",
    ),
    (
        '; Object pluck and join\n'
        'as "items" [{"name": "ada", "n": 2}, {"name": "cy", "n": 5}]\n'
        'pluck "name" $items | join "-" __ | stdout __\n',
        "ada-cy",
    ),
    (
        '; Template interpolation and math\n'
        'add 20 22 | as "ans"\n'
        'log `val=${$ans}`\n',
        "val=42\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65014a.py", KEY], tests, REF)
