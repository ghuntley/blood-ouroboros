import json

D = "__INSERT_TABLE__"
SLOT = "__EXP650_SLOT__"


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


def _esc_nix_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == "\\":
            out.append("\\\\")
        elif c == '"':
            out.append('\\"')
        elif c == "$":
            out.append("\\$")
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


def emit_fleck(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'(print "{body}")\n')
    t.raw = raw
    return t


def emit_mudlle(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'[\n  display("{body}");\n]\n')
    t.raw = raw
    return t


def emit_plumlang(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'let main (): Unit = {{\n  print("{body}")\n}}\n')
    t.raw = raw
    return t


def emit_nix(raw):
    a, b = _check_raw(raw)
    body = _esc_nix_str(a) + D + _esc_nix_str(b)
    t = Source(f'"{body}"\n')
    t.raw = raw
    return t


def emit_goalisp(raw):
    a, b = _check_raw(raw)
    body = _esc_cstr(a) + D + _esc_cstr(b)
    t = Source(f'(format #t "~A" "{body}")\n')
    t.raw = raw
    return t


labels = {
    "fleck65009": ["fleck", "Clojure-inspired shell Lisp dialect (chr15m/flk) / Python WASI"],
    "mudlle65009": ["Mudlle", "MUME embedded Scheme/C-hybrid scripting language / Python WASI"],
    "plumlang65009": ["Plumlang", "Statically typed plain-syntax compiled language (plumlang) / Python WASI"],
    "nix65009": ["Nix", "Nix pure lazy functional expression language / Python WASI"],
    "goalisp65009": ["Game Oriented Assembly Lisp", "Naughty Dog GOAL / OpenGOAL typed Lisp-imperative language / Python WASI"],
}

wrap = {
    "fleck65009": emit_fleck,
    "mudlle65009": emit_mudlle,
    "plumlang65009": emit_plumlang,
    "nix65009": emit_nix,
    "goalisp65009": emit_goalisp,
}

bad = {
    "fleck65009": [
        '(println "unterminated)',
        '(println unknown_sym)',
        '(println (/ 10 0))',
    ],
    "mudlle65009": [
        '[ display("unclosed" ;',
        '[ display(missing_var); ]',
        '[ display(10 / 0); ]',
    ],
    "plumlang65009": [
        'let main (): Unit = { println("oops")',
        'let main (): Unit = { println(not_defined) }',
        'let main (): Unit = { println((10 / 0).to_string()) }',
    ],
    "nix65009": [
        'let x = 1 in',
        'let x = missing_nix; in x',
        'builtins.div 10 0',
    ],
    "goalisp65009": [
        '(format #t "~D" 10',
        '(format #t "~A" missing-goal-var)',
        '(format #t "~D" (/ 10 0))',
    ],
}


def register(reg):
    reg(
        "fleck65009",
        "python",
        ["-B", "/tools/exp65009a.py", "fleck65009"],
        [
            (
                '(defn add-em [a b] (+ a b))\n(println (add-em 17 25))\n',
                "42\n",
            ),
            (
                '(def! s "hello flk, hello shell")\n(println (str-replace s "hello" "hi"))\n',
                "hi flk, hi shell\n",
            ),
            (
                '(let* [xs (vec (str-split "10,20,30" ",")) n (count xs)]\n  (print "n=" n " a=" (first xs) "\\n"))\n',
                "n=3 a=10\n",
            ),
            (
                '(def! c (atom 5))\n(swap! c + 7)\n(println (if (= @c 12) (str "ok:" @c) "no"))\n',
                "ok:12\n",
            ),
        ],
        "github.com/chr15m/flk",
    )

    reg(
        "mudlle65009",
        "python",
        ["-B", "/tools/exp65009a.py", "mudlle65009"],
        [
            (
                'module [ | fact | fact = fn (n) [ if (n <= 1) 1 else n * fact(n - 1) ]; display(fact(6)); newline(); ]\n',
                "720\n",
            ),
            (
                '[ | i, acc | i = 1; acc = 0; while (i <= 5) [ acc = acc + i * i; i = i + 1 ]; display(format("sum=%d\\n", acc)); ]\n',
                "sum=55\n",
            ),
            (
                '[ | g | g = string_append("MUME", ":", "mudlle"); display(g); newline(); ]\n',
                "MUME:mudlle\n",
            ),
            (
                '[ | v | v = vector(3, 8, 13); display(v[1] + v[2]); newline(); ]\n',
                "21\n",
            ),
        ],
        "github.com/MUME/mudlle",
    )

    reg(
        "plumlang65009",
        "python",
        ["-B", "/tools/exp65009a.py", "plumlang65009"],
        [
            (
                'let inc (v: Int): Int = v + 1\nlet main (): Unit = {\n  let n: Int = inc(41)\n  println(n.to_string())\n}\n',
                "42\n",
            ),
            (
                'let classify (x: Int): String = if x > 10 then "big" else "small"\nlet main (): Unit = {\n  println(classify(25))\n}\n',
                "big\n",
            ),
            (
                'let main (): Unit = {\n  let s: Int = 0\n  let k: Int = 1\n  while k <= 6 {\n    s = s + k\n    k = k + 1\n  }\n  print("tri=" + s.to_string() + "\\n")\n}\n',
                "tri=21\n",
            ),
            (
                'let fib (n: Int): Int = {\n  if n <= 1 { return n }\n  return fib(n - 1) + fib(n - 2)\n}\nlet main (): Unit = { println(fib(8).to_string()) }\n',
                "21\n",
            ),
        ],
        "github.com/plumlang/plumlang",
    )

    reg(
        "nix65009",
        "python",
        ["-B", "/tools/exp65009a.py", "nix65009"],
        [
            (
                'let\n  x = y + 3;\n  y = 19;\nin\n  "sum=${toString (x * 2)}\\n"\n',
                "sum=44\n",
            ),
            (
                'let s = { alpha = 1; beta = 2; gamma = 3; }; in builtins.concatStringsSep "-" (builtins.attrNames s)\n',
                "alpha-beta-gamma",
            ),
            (
                'let sq = n: n * n; xs = builtins.genList (i: i + 1) 4; in builtins.toJSON (builtins.map sq xs)\n',
                "[1, 4, 9, 16]",
            ),
            (
                'let cfg = rec { a = 7; b = a * 6; }; in with cfg; if b == 42 then "yes" else "no"\n',
                "yes",
            ),
        ],
        "nix.dev/manual/nix/stable/language/index.html",
    )

    reg(
        "goalisp65009",
        "python",
        ["-B", "/tools/exp65009a.py", "goalisp65009"],
        [
            (
                '(defun factorial-iterative ((x integer))\n  (let ((result 1))\n    (while (!= x 1)\n      (set! result (* result x))\n      (set! x (- x 1)))\n    result))\n(format #t "~D! = ~D~%" 5 (factorial-iterative 5))\n',
                "5! = 120\n",
            ),
            (
                '(deftype counter (structure) ((count int32) (limit int32)))\n(let ((c (new \'stack \'counter)) (steps 0))\n  (set! (-> c limit) 10)\n  (until (>= (-> c count) (-> c limit))\n    (+! (-> c count) 3)\n    (+! steps 1))\n  (format #t "steps=~D final=~D~%" steps (-> c count)))\n',
                "steps=4 final=12\n",
            ),
            (
                '(let ((acc 0))\n  (dotimes (i 6)\n    (+! acc (+ i 1)))\n  (format #t "dotimes=~D~%" acc))\n',
                "dotimes=21\n",
            ),
            (
                '(format #t "ch=~C flag=~A~%" 65 #t)\n',
                "ch=A flag=#t\n",
            ),
        ],
        "opengoal.dev/docs/reference/type_system/",
    )


def dyn(d, k=None):
    return d


def _slot(t):
    m = SLOT
    while m in t:
        m += "_"
    return m


def js_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "const d = '__INSERT_TABLE__';\n"
        f"std.out.puts({json.dumps(t.replace(D, m))}.split({json.dumps(m)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    m = _slot(t)
    return (
        "d = '__INSERT_TABLE__'\n"
        f"print({repr(t.replace(D, m))}.replace({repr(m)}, d), end='')\n"
    )
