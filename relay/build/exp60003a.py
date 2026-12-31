import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_cstr(s):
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
        elif o < 32 or o >= 127:
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def emit_george(raw):
    a, b = _check_raw(raw)
    parts = []
    if a:
        parts.append(f'"{_esc_cstr(a)}" P')
    parts.append(f'"{D}" P')
    if b:
        parts.append(f'"{_esc_cstr(b)}" P')
    code = " ".join(parts) + "\n"
    t = Source(code)
    t.raw = raw
    return t


def emit_fad(raw):
    a, b = _check_raw(raw)
    expr = f'"{D}"'
    if a and b:
        expr = f'concat("{_esc_cstr(a)}", concat("{D}", "{_esc_cstr(b)}"))'
    elif a:
        expr = f'concat("{_esc_cstr(a)}", "{D}")'
    elif b:
        expr = f'concat("{D}", "{_esc_cstr(b)}")'
    t = Source(expr + "\n")
    t.raw = raw
    return t


def emit_refarf(raw):
    a, b = _check_raw(raw)
    stmts = ["PROGRAM"]
    if a:
        stmts.append(f'PRINT "{_esc_cstr(a)}";')
    stmts.append(f'PRINT "{D}";')
    if b:
        stmts.append(f'PRINT "{_esc_cstr(b)}";')
    stmts.append("END\n")
    t = Source("\n".join(stmts))
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP600_SLOT__"
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )


wrap = {
    "george60003": emit_george,
    "fad60003": emit_fad,
    "refarf60003": emit_refarf,
}

labels = {
    "george60003": [
        "GEORGE",
        "1957 Hamblin RPN stack language with rep loops and variables / CPython WASI",
    ],
    "fad60003": [
        "FAD",
        "MCC functional database language with sets, tuples and pump / CPython WASI",
    ],
    "refarf60003": [
        "REF-ARF",
        "1970 Fikes nondeterministic constraint-satisfaction language / CPython WASI",
    ],
}

tests = {
    "george60003": [
        ("2 (a) ; 3 (x) ; 4 (b) ; 5 (c) ; a x dup * * b x * + c + (y) ; y P", "35"),
        ("0, 1, 8 rep (j) j + ] (P)", "36"),
        ("10 3 rev - P", "-7"),
        ('"Hi" dup + "!\\n" + P', "HiHi!\n"),
    ],
    "fad60003": [
        ("let x = 6 in *(x, 7)", "42"),
        (
            'let people = { [name: "jack", age: 8], [name: "jill", age: 7] } in '
            "pump(map(people, fun(p) p.age), 0, fun(a, b) +(a, b))",
            "15",
        ),
        ("let s = {1, 2, 3, 4, 5} in count(filter(s, fun(n) >(n, 2)))", "3"),
        ('let tag = "ok" in if =(1, 1) then concat(tag, "!\\n") else "no"', "ok!\n"),
    ],
    "refarf60003": [
        (
            "PROGRAM SELECT X FROM 1..6; SELECT Y FROM 1..6; "
            "CONDITION X + Y = 7; CONDITION X * Y = 12; CONDITION X < Y; "
            'PRINT X; PRINT ","; PRINT Y; END',
            "3,4",
        ),
        (
            "PROGRAM SELECT A FROM {1, 2}; SELECT B FROM {1, 2}; SELECT C FROM {1, 2}; "
            "CONDITION A <> B; CONDITION B <> C; CONDITION A = 1; "
            "PRINT A; PRINT B; PRINT C; END",
            "121",
        ),
        ("PROGRAM S := 0; FOR I := 1 TO 5 DO S := S + I; PRINT S; END", "15"),
        ('PROGRAM PRINT "REF-ARF\\n"; END', "REF-ARF\n"),
    ],
}

bad = {
    "george60003": [
        ";",
        "1, 5 rep (j) j",
        "unknown_var P",
    ],
    "fad60003": [
        "let x = 1 in y",
        "let x = 1 +(x, 2)",
        '+(1, "abc")',
    ],
    "refarf60003": [
        "PROGRAM SELECT X FROM 1..3; CONDITION X > 5; PRINT X; END",
        "PROGRAM PRINT 1;",
        "PROGRAM PRINT 1 / 0; END",
    ],
}

refs = {
    "george60003": "en.wikipedia.org/wiki/GEORGE_(programming_language)",
    "fad60003": "pldb.io/concepts/fad.html",
    "refarf60003": "pldb.io/concepts/ref-arf.html",
}


def register(reg):
    for k in ("george60003", "fad60003", "refarf60003"):
        reg(k, "python", ["-B", "/tools/exp60003a.py", k], tests[k], refs[k])
