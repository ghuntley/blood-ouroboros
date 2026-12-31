import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _q(s):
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
        elif o < 32 or o == 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    t = Source(
        "fun main() =\n"
        f"  let {_q(left)} -> a in\n"
        f'  let "{D}" -> b in\n'
        f"  let {_q(right)} -> c in\n"
        "  (print(a); print(b); print(c); 0)\n"
        ";;\n"
    )
    t.raw = raw
    return t


def py_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"print({repr(s)}.replace({repr(marker)}, '{D}'), end='')\n"


def js_wrap(t):
    marker = "__EXP630_TBL__"
    while marker in t:
        marker += "_"
    s = str(t).replace(D, marker)
    return f"std.out.puts({json.dumps(s)}.split({json.dumps(marker)}).join('{D}'));\n"


labels = {
    "skol63010": [
        "SKOL",
        "Sylvain Huet SCOL functional language (fun, let..->..in, ;;, float ops, lists) / CPython WASI",
    ]
}

wrap = {"skol63010": emit}

tests = [
    (
        "fun fact(n) =\n"
        "  if n <= 1 then 1 else n * fact(n - 1)\n"
        ";;\n"
        "fun main() =\n"
        "  let fact(5) -> res in\n"
        "  print(res)\n"
        ";;\n",
        "120",
    ),
    (
        "fun sumList(xs) =\n"
        "  if xs == [] then 0 else hd(xs) + sumList(tl(xs))\n"
        ";;\n"
        "fun main() =\n"
        "  let 10 :: (20 :: (12 :: nil)) -> lst in\n"
        "  print(sumList(lst))\n"
        ";;\n",
        "42",
    ),
    (
        "fun main() =\n"
        '  let "Bob" -> who in\n'
        '  let strcat("Hi,", who) -> msg in\n'
        "  (print(msg); print(strlen(msg)); 0)\n"
        ";;\n",
        "Hi,Bob6",
    ),
    (
        emit("PREFIX\n__INSERT_TABLE__\nSUFFIX\n").replace(D, "0123456789abcdefX"),
        "PREFIX\n0123456789abcdefX\nSUFFIX\n",
    ),
]

bad = {
    "skol63010": [
        "print(1);;\n",
        "fun main() = print(1 / 0);;\n",
        'fun main() = print("unclosed);;\n',
    ]
}

ref = "www.openspace3d.com/lang/en/scol/"


def register(reg):
    reg("skol63010", "python", ["-B", "/tools/exp63010a.py", "skol63010"], tests, ref)
