import json

D = "__INSERT_TABLE__"
K = "finkel81038"
NAME = "finkel"
REF = "https://github.com/finkel-lang/finkel"


class Source(str):
    pass


def _esc_str(s):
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
    left, right = raw.split(D)
    prog = f'(defmodule Main (defn (:: main (IO ())) (putStr "{_esc_str(left)}{D}{_esc_str(right)}")))\n'
    res = Source(prog)
    res.raw = raw
    res.k = K
    return res


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + "a")
        s = (
            s.replace("\\", marker + "b")
            .replace("'", marker + "q")
            .replace('"', marker + "d")
            .replace("\n", marker + "n")
            .replace("\r", marker + "r")
            .replace("\t", marker + "v")
        )
        for o in ctrl:
            s = s.replace(chr(o), f"{marker}x{o:02x}")
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "String.fromCharCode(34)"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"String.fromCharCode({o})"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    return f"std.out.puts({expr});\n"


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + "n", r"'\n'"),
        (marker + "r", r"'\r'"),
        (marker + "v", r"'\t'"),
        (marker + "q", r"'\''"),
        (marker + "d", "'\"'"),
        (marker + "b", r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f"{marker}x{o:02x}", f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + "a", f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    return f"print(({expr}), end='')\n"


labels = {
    K: [
        NAME,
        "S-expression Haskell-flavored functional language (defmodule/defn/::/pattern clauses/let/lambda/putStr/print) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        "(defmodule Main (defn (:: main (IO ())) (putStr \"unterminated)))",
        "(defmodule Main (defn (:: main (IO ())) (unboundFn 1)))",
        "(defmodule Main (defn f [x] (+ x 1)) (defn (:: main (IO ())) (print (f))))",
        "(defmodule Main (defn (:: main (IO ())) (print (/ 1 0))))",
        "(defmodule Main (defn f [x] x)",
    ]
}


def register(reg):
    t1 = (
        "(defmodule Main\n"
        "  (defn (:: fib (-> Int Int))\n"
        "    [0] 0\n"
        "    [1] 1\n"
        "    [n] (+ (fib (- n 1)) (fib (- n 2))))\n"
        "  (defn (:: main (IO ()))\n"
        "    (print (map fib [1 .. 8]))))\n"
    )
    t2 = (
        "(defmodule Main\n"
        "  (defn (:: main (IO ()))\n"
        "    (let [xs (filter (\\ [x] (== (mod x 2) 0)) [1 .. 6])\n"
        "          f (. (+ 1) (* 10))]\n"
        "      (>> (putStr (show (foldl + 0 (map f xs))))\n"
        "          (putStrLn \"!\")))))\n"
    )
    t3 = (
        "(defmodule Main\n"
        "  (defn (:: sumList (-> [Int] Int))\n"
        "    [[]] 0\n"
        "    [(: x xs)] (+ x (sumList xs)))\n"
        "  (defn (:: main (IO ()))\n"
        "    (>>= (pure (sumList [10, 20, 12])) print)))\n"
    )
    tests = [
        (t1, "[1,1,2,3,5,8,13,21]\n"),
        (t2, "123!\n"),
        (t3, "42\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038a_finkel.js"], tests, REF)
