"""Module contract for exp810 lane 07: crumb, ego, Cairn, jsr."""

import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _esc_c_str(s: str) -> str:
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
            out.append("\\x%02x" % o)
        else:
            out.append(c)
    return "".join(out)


labels = {
    "crumb81007": [
        "crumb",
        "Functional dynamically-scoped s-expression language (0 keywords, closures, lists, stdlib) / CPython WASI",
    ],
    "ego81007": [
        "ego",
        "Dynamically-typed imperative language (let, fn, if/else, while, nothing, print) / CPython WASI",
    ],
    "cairn81007": [
        "Cairn",
        "Typed systems language (i64/f64/u8/u32/u64/usize, arrays, explicit casts, print_str) / CPython WASI",
    ],
    "jsr81007": [
        "jsr",
        "JavaScript Reversed bottom-to-top language (#include <std>, velt/velc, reversed ops, jro) / CPython WASI",
    ],
}

refs = {
    "crumb81007": "github.com/liam-ilan/crumb",
    "ego81007": "github.com/noreplydev/ego",
    "cairn81007": "github.com/AegeanWorks/Cairn",
    "jsr81007": "github.com/MarufHasan24/jsr",
}

tests = {
    "crumb81007": [
        (
            "square_diff = {a b ->\n"
            "  <- (subtract (multiply a a) (multiply b b))\n"
            "}\n"
            '(print (square_diff 7 4) "\\n")\n',
            "33\n",
        ),
        (
            "nums = (range 6)\n"
            "evens = (map nums {x _ ->\n"
            "  <- (if (is (remainder x 2) 0) {<- x} {<- 0})\n"
            "})\n"
            "total = (reduce evens {acc item _ -> <- (add acc item)} 0)\n"
            '(print "sum=" (string total))\n',
            "sum=6",
        ),
        (
            "seq = (until 4 {st n ->\n"
            "  <- (if (is n 4) {<- 4} {<- (insert st (multiply n n))})\n"
            "} (list))\n"
            '(print (length seq) ":" (get seq 2) ":" (find seq 9))\n',
            "4:4:3",
        ),
        (
            's = (join "cr" "umb" "\\x21")\n'
            's2 = (set (delete s 2) "X" 1)\n'
            '(print s2 ":" (power 2 5) ":" (type 3.5))\n',
            "cXmb!:32:float",
        ),
    ],
    "ego81007": [
        (
            'let prefix = "Val="\n'
            "let calc = (3 + 4) * 5 - 2\n"
            'print(prefix + calc + "!")\n',
            "Val=33!\n",
        ),
        (
            "let i = 1\n"
            "let total = 0\n"
            "while i <= 5 {\n"
            "  if i % 2 == 1 {\n"
            "    total = total + i * i\n"
            "  }\n"
            "  i = i + 1\n"
            "}\n"
            "print(total)\n",
            "35\n",
        ),
        (
            "fn tag(label, val) {\n"
            "  if val == nothing {\n"
            '    return label + ":none"\n'
            "  } else {\n"
            '    return label + ":" + val\n'
            "  }\n"
            "}\n"
            'print(tag("A") + "|" + tag("B", 42))\n',
            "A:none|B:42\n",
        ),
        (
            "fn fib(n) {\n"
            "  if n < 2 {\n"
            "    return n\n"
            "  }\n"
            "  return fib(n - 1) + fib(n - 2)\n"
            "}\n"
            "let ok = !(false || 0) && (5 > 2)\n"
            'print(fib(7) + ":" + ok)\n',
            "13:true\n",
        ),
    ],
    "cairn81007": [
        (
            "fn fib(n: i64) -> i64 {\n"
            "    if n < 2 { return n; }\n"
            "    return fib(n - 1) + fib(n - 2);\n"
            "}\n"
            "fn main() -> i64 {\n"
            "    var total: i64 = 0;\n"
            "    for i in 0..8 {\n"
            "        total = total + fib(i);\n"
            "    }\n"
            "    print(total);\n"
            "    return 0;\n"
            "}\n",
            "33\n",
        ),
        (
            "fn bump(a: [3]i64, idx: usize) -> i64 {\n"
            "    a[idx as i64] = a[idx as i64] + 10;\n"
            "    return a[idx as i64];\n"
            "}\n"
            "fn main() -> i64 {\n"
            "    var arr: [3]i64 = [5, 15, 25];\n"
            "    let v: i64 = bump(arr, 1 as usize);\n"
            '    print_str("hex=");\n'
            "    print_hex(v + arr[2]);\n"
            "    return 0;\n"
            "}\n",
            "hex=32",
        ),
        (
            "fn main() -> i64 {\n"
            "    let x: i64 = gcd(48, 18);\n"
            "    let bits: i64 = popcount(255);\n"
            "    let f: f64 = (x + bits) as f64;\n"
            "    print_float(sqrt(f + 2.0));\n"
            "    return 0;\n"
            "}\n",
            "4.000000\n",
        ),
        (
            "fn main() -> i64 {\n"
            '    let ok: i64 = str_starts_with("cairn", "ca");\n'
            '    let ch: i64 = str_byte("XYZ", 1);\n'
            "    if ok == 1 {\n"
            "        print_char(ch);\n"
            '        print_char(65 + str_len("hi"));\n'
            "    }\n"
            "    return 0;\n"
            "}\n",
            "YC",
        ),
    ],
    "jsr81007": [
        (
            "jro(z);\n"
            "velt z = y + x;\n"
            "velc y = 17;\n"
            "velt x = 25;\n"
            "#include <std>\n",
            "42\n",
        ),
        (
            "'bottom to top reversed ops'\n"
            "jro(msg);\n"
            'msg =+ "res="; // prepends res=\n'
            "velt msg = str(n);\n"
            "n =* 3;\n"
            "n =- 10;\n"
            "velt n = 4;\n"
            "#include <std>\n",
            "res=18\n",
        ),
        (
            "jro(out);\n"
            'velt out = str(f) + ":" + str(a) + ":" + str(x1) + ":" + str(x2);\n'
            "velt x2 = 1 !^ 1;\n"
            "velt x1 = 1 ^ 0;\n"
            "velt a = |-9 + 2|;\n"
            "velt f = 5!;\n"
            "#include <std>\n",
            "120:7:true:true\n",
        ),
        (
            'jro(r, ":", b1, ":", b2);\n'
            "velt b2 = false !| false;\n"
            "velt b1 = true !& true;\n"
            "r =% 23;\n"
            "r =/ 100;\n"
            "velt r = 4;\n"
            "#include <std>\n",
            "23:false:true\n",
        ),
    ],
}

bad = {
    "crumb81007": [
        '(print "unclosed)\n',
        "(add 1)\n",
        "(unknown_fn 1 2)\n",
        "(divide 10 0)\n",
    ],
    "ego81007": [
        "print(missing_var)\n",
        "x = 10\n",
        "print(10 / 0)\n",
        'if true { print("oops")\n',
    ],
    "cairn81007": [
        "fn main() -> i64 { let x: i64 = 1; x = 2; return x; }\n",
        "fn main() -> i64 { let f: f64 = 1 + 2.0; return 0; }\n",
        "fn main() -> i64 { return 10 / 0; }\n",
        "fn helper() -> i64 { return 1; }\n",
    ],
    "jsr81007": [
        "jro(1);\n",
        "c = 2; velc c = 1; #include <std>\n",
        "jro(x); velt x = 10 / 0; #include <std>\n",
        "jro(nope); #include <std>\n",
    ],
}


def _wrap_crumb(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'(print "{_esc_c_str(left)}{D}{_esc_c_str(right)}")\n'
    res = Source(code)
    res.raw = raw
    return res


def _wrap_ego(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    assert raw.endswith("\n"), "ego print() always appends newline"
    left, right = raw[:-1].split(D)
    code = f'print("{_esc_c_str(left)}{D}{_esc_c_str(right)}")\n'
    res = Source(code)
    res.raw = raw
    return res


def _wrap_cairn(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = (
        "fn main() -> i64 {\n"
        f'    print_str("{_esc_c_str(left)}{D}{_esc_c_str(right)}");\n'
        "    return 0;\n"
        "}\n"
    )
    res = Source(code)
    res.raw = raw
    return res


def _wrap_jsr(raw: str) -> Source:
    assert raw.isascii() and raw.count(D) == 1
    assert raw.endswith("\n"), "jsr jro() always appends newline"
    left, right = raw[:-1].split(D)
    code = (
        f'jro("{_esc_c_str(left)}{D}{_esc_c_str(right)}");\n'
        "#include <std>\n"
    )
    res = Source(code)
    res.raw = raw
    return res


wrap = {
    "crumb81007": _wrap_crumb,
    "ego81007": _wrap_ego,
    "cairn81007": _wrap_cairn,
    "jsr81007": _wrap_jsr,
}


def js_wrap(t: str) -> str:
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = "@@EXP81007_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t: str) -> str:
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    slot = "@@EXP81007_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


def register(reg):
    for k in labels:
        reg(k, "python", ["-B", "/tools/exp81007a.py", k], tests[k], refs[k])
