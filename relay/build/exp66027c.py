import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc(s):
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(c)
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    t = Source(f'(display "{_esc(a)}{D}{_esc(b)}")\n')
    t.raw = raw
    t.k = "schemelinda66027"
    return t


def _pick_tag(s, base):
    tag = base
    while tag in s:
        tag = "_" + tag + "_"
    return tag


def js_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__JS_D__")
    return (
        f"let d='{D}';"
        f"std.out.puts({json.dumps(s.replace(D, tag))}.split({json.dumps(tag)}).join(d));\n"
    )


def py_wrap(t):
    s = str(t)
    tag = _pick_tag(s, "__PY_D__")
    return (
        f"d = '{D}'\n"
        f"print({repr(s.replace(D, tag))}.replace({repr(tag)}, d), end='')\n"
    )


wrap = {"schemelinda66027": emit}
labels = {
    "schemelinda66027": [
        "Scheme-Linda",
        "Scheme with generative Linda tuple-space primitives out/in/rd/inp/rdp/eval / QuickJS",
    ]
}

tests = [
    (
        '(eval (begin (in "req" ?x) (out "ans" (* x 2))))\n'
        '(out "req" 21)\n'
        '(in "ans" ?res)\n'
        "(display res)\n",
        "42",
    ),
    (
        '(out "kv" "alpha" 10)\n'
        '(rd "kv" "alpha" ?v)\n'
        '(display (if (rdp "kv" "alpha" 10) "yes:" "no:"))\n'
        '(in "kv" "alpha" ?v2)\n'
        '(display (if (inp "kv" "alpha" ?v3) "still" "gone"))\n'
        "(display v2)\n",
        "yes:gone10",
    ),
    (
        "(define (fact n) (if (<= n 1) 1 (* n (fact (- n 1)))))\n"
        '(out "fact" (fact 5))\n'
        '(in "fact" (? f))\n'
        "(display f)\n",
        "120",
    ),
]

bad = [
    '(in "missing" ?x)',
    "(display (+ 1 2)",
    "(unknown_fn 10)",
]


def register(reg):
    reg(
        "schemelinda66027",
        "qjs",
        ["--std", "--script", "/tools/exp66027c_schemelinda66027.js"],
        tests,
        "link.springer.com/chapter/10.1007/3-540-55950-7_18",
    )
