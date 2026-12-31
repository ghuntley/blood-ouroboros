import json

D = "__INSERT_TABLE__"
KEY = "ohayo65014"
NAME = "Ohayo"
REF = "pldb.io/concepts/ohayo.html"


class Source(str):
    pass


def _indent2(s):
    return s.replace("\n", "\n  ")


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "data.inline\n"
        " parser text\n"
        " content\n"
        f"  {_indent2(left)}{D}{_indent2(right)}\n"
        " tables.dump\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@OHAYO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\n/g,'\\n  ');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@OHAYO_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\n', '\\n  ')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "Ohayo (TreeNotation indentation dataflow pipelines / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "  indented_root\n",
    "bogus.tile\n",
    "data.inline\n content\n  a,b\n  1,2\n filter.where missing_col = 1\n  show.rowCount\n",
]
tests = [
    (
        "data.inline\n"
        " parser csv\n"
        " content\n"
        "  name,team,score\n"
        "  ada,eng,9\n"
        "  bob,ops,4\n"
        "  cy,eng,11\n"
        " filter.where team = eng\n"
        "  show.sum score\n"
        "  show.rowCount\n",
        "20\n2\n",
    ),
    (
        "data.inline\n"
        " parser csv\n"
        " content\n"
        "  Species,Len,Width\n"
        "  setosa,5,3\n"
        "  virginica,7,4\n"
        " columns.first 2\n"
        "  columns.rename Len Length\n"
        "   tables.dump\n",
        "Species,Length\nsetosa,5\nvirginica,7\n",
    ),
    (
        "data.inline\n"
        " parser csv\n"
        " content\n"
        "  city,temp\n"
        "  oslo,2\n"
        "  lima,24\n"
        "  rome,19\n"
        " filter.where temp > 10\n"
        "  show.min temp\n"
        "  show.max temp\n"
        "  show.mean temp\n",
        "19\n24\n21.5\n",
    ),
    (
        "html.h1 Title\n"
        "html.text p ok\n",
        "<h1>Title</h1>\n<p>ok</p>\n",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65014a.py", KEY], tests, REF)
