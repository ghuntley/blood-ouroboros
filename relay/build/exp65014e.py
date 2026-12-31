import json

D = "__INSERT_TABLE__"
KEY = "sixten65014"
NAME = "Sixten"
REF = "pldb.io/concepts/sixten.html"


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
    code = (
        "main =\n"
        f'  let _ = printString "{_esc_dq(left)}"\n'
        f'  let _ = printString "{D}"\n'
        f'  printString "{_esc_dq(right)}"\n'
    )
    res = Source(code)
    res.raw = raw
    return res


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@SIXTEN_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"const d={json.dumps(D)};\n"
        "const esc=d.replace(/\\\\/g,'\\\\\\\\').replace(/\"/g,'\\\\\"').replace(/\\n/g,'\\\\n').replace(/\\r/g,'\\\\r').replace(/\\t/g,'\\\\t');\n"
        f"std.out.puts({json.dumps(t.replace(D, slot))}.split({json.dumps(slot)}).join(esc));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    slot = "@@SIXTEN_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    return (
        f"d = {json.dumps(D)}\n"
        "esc = d.replace('\\\\', '\\\\\\\\').replace('\"', '\\\\\"').replace('\\n', '\\\\n').replace('\\r', '\\\\r').replace('\\t', '\\\\t')\n"
        f"print({json.dumps(t.replace(D, slot))}.replace({json.dumps(slot)}, esc), end='')\n"
    )


labels = {KEY: [NAME, "Sixten (unboxed ADT/GADT functional language / Python)"]}
wrap = {KEY: emit}
bad = [
    "",
    "-- comment only\n",
    "id x = x\n",
    "main = unknownFn 1\n",
    'main = printString "unterminated\n',
]
tests = [
    (
        "-- ADT pattern matching and polymorphic implicit forall\n"
        "type Maybe a = Nothing | Just a\n"
        "fromMaybe : forall a. a -> Maybe a -> a\n"
        "fromMaybe def Nothing = def\n"
        "fromMaybe _ (Just x) = x\n"
        "main = printInt (fromMaybe 0 (Just 42))\n",
        "42\n",
    ),
    (
        "-- Recursive Nat vector length & sum\n"
        "type List a = Nil | Cons a (List a)\n"
        "sumList : List Int -> Int\n"
        "sumList Nil = 0\n"
        "sumList (Cons x xs) = addInt x (sumList xs)\n"
        "main = printInt (sumList (Cons 10 (Cons 20 (Cons 12 Nil))))\n",
        "42\n",
    ),
    (
        "-- Case expression and GADT\n"
        "type BoolBox = Box Bool\n"
        "pick : BoolBox -> String\n"
        "pick bx = case bx of\n"
        '  Box True -> "yes\\n"\n'
        '  Box False -> "no\\n"\n'
        "main = printString (pick (Box True))\n",
        "yes\n",
    ),
    (
        "-- Lambdas and string concatenation\n"
        "twice f x = f (f x)\n"
        "main =\n"
        "  let r = twice (\\n -> addInt n 3) 10\n"
        '  printString (appendString (intToString r) "!")\n',
        "16!",
    ),
]


def register(reg):
    reg(KEY, "python", ["-B", "/tools/exp65014a.py", KEY], tests, REF)
