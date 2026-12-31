import json

D = "__INSERT_TABLE__"
KEY = "kernel65004"
NAME = "Kernel"
REF = "web.cs.wpi.edu/~jshutt/kernel.html"


class Source(str):
    pass


def _esc_dquote(s):
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 0x20 or o >= 0x7F:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "($sequence\n"
        f"  (display {_esc_dquote(left)})\n"
        f'  (display "{D}")\n'
        f"  (display {_esc_dquote(right)}))\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@KERNEL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@KERNEL_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "John Shutt Kernel fexpr Lisp with $vau operatives / CPython WASI"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "($define! $my-unless\n"
            "  ($vau (cond a b) env\n"
            "    ($if (eval cond env) (eval b env) (eval a env))))\n"
            "($define! x 7)\n"
            '($my-unless (<? x 5) (display "big=") (display "small-skip"))\n'
            "(display (* x (+ x 1)))\n"
            "(newline)\n",
            "big=56\n",
        ),
        (
            "($define! fact\n"
            "  ($lambda (n)\n"
            "    ($if (<=? n 1) 1 (* n (fact (- n 1))))))\n"
            "(display (fact 6))\n"
            "(newline)\n",
            "720\n",
        ),
        (
            "($let (((a b . rest) (list 10 20 30 40)))\n"
            '  (display (list (+ a b) (car rest)))\n'
            "  (newline))\n",
            "(30 30)\n",
        ),
    ]
}

bad = {
    KEY: [
        "($define! x no_such_binding)\n",
        "(wrap 42)\n",
        "($if 1 2 3)\n",
    ]
}


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65004f.py", KEY], tests[KEY], REF)
