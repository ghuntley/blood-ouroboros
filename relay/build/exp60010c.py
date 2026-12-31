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
    t = Source(
        "MODULE Wrap [\n"
        "  type: Out;\n"
        "  op: emit : Out -> Out;\n"
        "  rules:\n"
        "    emit(x) ==> x;\n"
        f'  print: emit("{_esc(a)}{D}{_esc(b)}");\n'
        "]\n"
    )
    t.raw = raw
    t.k = "fp260010"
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


wrap = {"fp260010": emit}
labels = {
    "fp260010": [
        "FP2",
        "Algebraic types, fct/op signatures and term-rewriting rules / CPython WASI",
    ]
}

tests = [
    (
        "MODULE Peano [\n"
        "  type: Nat;\n"
        "  op: zero : -> Nat, succ : Nat -> Nat, add : Nat, Nat -> Nat;\n"
        "  rules:\n"
        "    add(zero, y) ==> y;\n"
        "    add(succ(x), y) ==> succ(add(x, y));\n"
        "  eval: add(succ(succ(zero)), succ(zero));\n"
        "]\n",
        "succ(succ(succ(zero)))\n",
    ),
    (
        "MODULE Lists [\n"
        "  type: Elem, Lst, Int;\n"
        "  op: nil : -> Lst, cons : Elem, Lst -> Lst, len : Lst -> Int, a : -> Elem, b : -> Elem;\n"
        "  rules:\n"
        "    len(nil) ==> 0;\n"
        "    len(cons(h, t)) ==> 1 + len(t);\n"
        "  eval: len(cons(a, cons(b, nil)));\n"
        "]\n",
        "2\n",
    ),
    (
        "MODULE Fact [\n"
        "  type: Int, Str;\n"
        "  op: fact : Int -> Int;\n"
        "  rules:\n"
        "    fact(0) ==> 1;\n"
        "    fact(n) ==> n * fact(n - 1);\n"
        "  print: \"fact(5)=\";\n"
        "  eval: fact(5);\n"
        "]\n",
        "fact(5)=120\n",
    ),
]

bad = [
    "MODULE Bad [ type: T; eval: unknown(1); ]",
    "MODULE Bad [ type: T; op: loop : T -> T, x : -> T; rules: loop(v) ==> loop(v); eval: loop(x); ]",
    "MODULE Unclosed [ type: T;",
]


def register(reg):
    reg(
        "fp260010",
        "python",
        ["-B", "/tools/exp60010c.py", "fp260010"],
        tests,
        "pldb.io/concepts/fp2.html",
    )
