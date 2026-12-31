import json

D = "__INSERT_TABLE__"
KEY = "pdl60007"
NAME = "PDL"
REF = "en.wikipedia.org/wiki/Perl_Data_Language"


class Source(str):
    pass


def _pdl_str(s):
    return json.dumps(s)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    tag = "__PDL_EOF__"
    while tag in raw:
        tag += "_"
    code = (
        "use PDL;\n"
        f"print {_pdl_str(left)};\n"
        f"my $t = <<'{tag}';\n"
        f"{D}\n"
        f"{tag}\n"
        "print substr($t, 0, length($t) - 1);\n"
        f"print {_pdl_str(right)};\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@PDL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@PDL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {
    KEY: [NAME, "Perl Data Language N-D piddles, vectorized math, slicing and heredocs / QuickJS"]
}
wrap = {KEY: emit}
bad = [
    "use PDL; my $a = zeroes(2, 3) + ones(4, 3); print $a;",
    "use PDL; print $missing;",
    "use PDL; my $t = <<'EOF';\nunterminated",
]
tests = [
    (
        "use PDL;\n"
        "my $a = sequence(5) + 1;\n"
        "my $b = $a * $a;\n"
        'print $b->slice("1:3"), " sum=", $b->sum;\n',
        "[4 9 16] sum=55",
    ),
    (
        "use PDL;\n"
        "my $m = pdl([[1, 2, 3], [4, 5, 6]]) + ones(3, 2);\n"
        "print $m->transpose->at(1, 2);\n",
        "7",
    ),
    (
        "use PDL;\n"
        "my $g = xvals(3, 2) + yvals(3, 2) * 10;\n"
        "print $g->dims, \" max=\", $g->max;\n",
        "[3 2] max=12",
    ),
]


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp60007e_pdl.js"], tests, REF)
