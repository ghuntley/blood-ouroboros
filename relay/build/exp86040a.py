"""Builder module for Wave 860 Lane 40 (exp86040): 1 distinct executable language (chicken-language)."""

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_chicken_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif c == "\a":
            out.append("\\a")
        elif c == "\b":
            out.append("\\b")
        elif c == "\f":
            out.append("\\f")
        elif c == "\v":
            out.append("\\v")
        elif c == "\0":
            out.append("\\0")
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append("\\x22")
        elif c == "\n":
            out.append("\\n")
        elif c == "\r":
            out.append("\\r")
        elif c == "\t":
            out.append("\\t")
        elif o < 32 or o == 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _pick_tag(t):
    tag = "~T0~"
    i = 0
    while tag in t:
        i += 1
        tag = f"~T{i}~"
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'))\n"
    )
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_chicken_language(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = 'print "' + _escape_chicken_str(left) + D + _escape_chicken_str(right) + '";\n'
    return _make_source(raw, prog, "chickenlanguage86040")


wrap = {
    "chickenlanguage86040": emit_chicken_language,
}


# --- Positive controls & negative checks ---

_CHICK_CTRL_1 = """\
# Arithmetic, precedence, comparisons, logical operators, and global variables
a := (10 + 20) / 3;
b := 8.3 ^ 2;
c := 11 % 3;
d := -21.5;
print a;
print " ";
print b;
print " ";
print c;
print " ";
print d;
print " ";
print not 0;
print " ";
print 11 >= 4.2 and 4 = 4;
print " ";
print 4 != 4 or 4 < 2;
print "\\n";
"""

_CHICK_CTRL_2 = """\
# if / else if / else, while loop, for loop (positive and negative step), exit
n1 := -10;
n2 := -7;
if n1 = n2 then print "eq\\n";
else if n1 > n2 then print "gt\\n";
else print "lt\\n";

i := 0;
while i < 3 then {
    print i;
    print " ";
    i := i + 1;
}
print "|";

j := 0;
for j : (0, 5, 1) then {
    print j;
}
print "|";

k := 0;
for k : (5, 0, -2) then {
    print k;
}
print "\\n";
exit;
print "UNREACHABLE";
"""

_CHICK_CTRL_3 = """\
# Built-in math, log, exp, PI, and trigonometry functions
print abs(-21.65);
print " ";
print sqrt(81);
print " ";
print floor(31.91);
print " ";
print ceil(31.91);
print " ";
print log(10);
print " ";
print log(100, 2);
print " ";
print exp(10);
print " ";
print PI;
print " ";
print sin(PI / 2);
print " ";
print cos(PI / 2);
print " ";
print tan(PI / 4);
print "\\n";
"""

_CHICK_CTRL_4 = emit_chicken_language('line1\t"quoted"\\slash\n__INSERT_TABLE__\nend!').replace(D, "Z")

SPECS = {
    "chickenlanguage86040": (
        "chicken-language",
        "Chicken Programming Language (:= globals, # comments, print without newline, ^ not */% +- >= <= = != > < and or, if/then/else, while, for var:(start,end,step), exit;, PI/math/trig/log) / CPython WASI",
        "https://github.com/FarhanSadaf/chicken-language",
        [
            (_CHICK_CTRL_1, "10 68.89 2 -21.5 1 1 0\n"),
            (_CHICK_CTRL_2, "lt\n0 1 2 |01234|531\n"),
            (_CHICK_CTRL_3, "21.65 9 31 32 2.302585 6.643856 22026.465795 3.141593 1 0 1\n"),
            (_CHICK_CTRL_4, 'line1\t"quoted"\\slash\nZ\nend!'),
        ],
        [
            "for uninit : (0, 3, 1) then print uninit;\n",
            "x := 1.;\nprint x;\n",
            'print "unclosed\n";\n',
            "print 10 / 0;\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp86040a.py", k], tests, ref)
