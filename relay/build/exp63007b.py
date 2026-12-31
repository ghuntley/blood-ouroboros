import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _check_raw(raw):
    assert isinstance(raw, str) and raw.isascii(), "raw must be ASCII str"
    assert raw.count(D) == 1, "raw must contain __INSERT_TABLE__ exactly once"
    return raw.split(D)


def _sq_body(raw):
    a, b = _check_raw(raw)
    return a.replace("'", "''") + D + b.replace("'", "''")


def emit_tcoz(raw):
    t = Source(f"class Out {{ MAIN {{ print('{_sq_body(raw)}') -> SKIP }} }}\n")
    t.raw = raw
    return t


def emit_xfun(raw):
    t = Source(f"'{_sq_body(raw)}'\n")
    t.raw = raw
    return t


def dyn(d, k=None):
    return d


def _slot(t):
    m = "__EXP630_SLOT__"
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
    "tcoz63007": emit_tcoz,
    "xfun63007": emit_xfun,
}

labels = {
    "tcoz63007": [
        "TCOZ",
        "Mahony and Dong Timed Communicating Object-Z with channels and WAIT / QuickJS",
    ],
    "xfun63007": [
        "Xfun",
        "Dalmas 1991 INRIA polymorphic functional language with ADTs and match / QuickJS",
    ],
}

tests = {
    "tcoz63007": [
        (
            "chan c;\n"
            "class Sender { state x = 6; MAIN { WAIT 5 -> c!(x * 7) -> SKIP } }\n"
            "class Receiver { state v = 0; MAIN { c?v -> print(v, '@', now) -> SKIP } }\n"
            "system Sender || Receiver;\n",
            "42@5",
        ),
        (
            "chan a, b;\n"
            "class P1 { state s = 10; MAIN { a!s -> WAIT 3 -> b?s -> print(s, ':', now) -> SKIP } }\n"
            "class P2 { state t = 0; MAIN { a?t -> b!(t + 5) -> SKIP } }\n"
            "system P1 || P2;\n",
            "15:3",
        ),
        (
            "class Solo { MAIN { print('TCOZ\\n') -> SKIP } }\n",
            "TCOZ\\n",
        ),
    ],
    "xfun63007": [
        (
            "type Expr = Const(Int) | Add(Expr, Expr) | Mul(Expr, Expr);\n"
            "let rec eval(e) = match e with\n"
            "  | Const(n) -> n\n"
            "  | Add(a, b) -> eval(a) + eval(b)\n"
            "  | Mul(a, b) -> eval(a) * eval(b)\n"
            "end in eval(Mul(Add(Const(2), Const(4)), Const(7)))\n",
            "42",
        ),
        (
            "let rec fact(n) = if n <= 1 then 1 else n * fact(n - 1) in fact(5)\n",
            "120",
        ),
        (
            "let greet = fun(s) -> 'Xfun:' ++ s in greet('OK')\n",
            "Xfun:OK",
        ),
    ],
}

bad = {
    "tcoz63007": [
        "chan c;\nclass A { state x = 0; MAIN { c?x -> SKIP } }\nsystem A;\n",
        "class A { MAIN { d!1 -> SKIP } }\n",
        "class A { MAIN { WAIT -1 -> SKIP } }\n",
    ],
    "xfun63007": [
        "type T = A(Int) | B; match A(1) with | B -> 0 end\n",
        "let x = 1 in y\n",
        "1 / 0\n",
    ],
}

refs = {
    "tcoz63007": "pldb.io/concepts/tcoz.html",
    "xfun63007": "foldoc.org/Xfun",
}


def register(reg):
    for k in ("tcoz63007", "xfun63007"):
        reg(k, "qjs", ["--std", "--script", f"/tools/exp63007b_{k}.js"], tests[k], refs[k])
