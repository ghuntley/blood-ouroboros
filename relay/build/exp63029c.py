import json

D = "__INSERT_TABLE__"
KEY = "treelang63029"
NAME = "Treelang"
REF = "en.wikipedia.org/wiki/Treelang"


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
        "external_reference void puts_raw (char * s);\n"
        "external_definition int main ();\n"
        "int main () {\n"
        f"  puts_raw ({_esc_dquote(left)});\n"
        f'  puts_raw ("{D}");\n'
        f"  puts_raw ({_esc_dquote(right)});\n"
        "  return 0;\n"
        "}\n"
    )
    t = Source(code)
    t.raw = raw
    return t


def js_wrap(t):
    assert t.count(D) == 1
    slot = "@@TREELANG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"const d={json.dumps(D)};"
        f"std.out.puts({json.dumps(body)}.split({json.dumps(slot)}).join(d));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1
    slot = "@@TREELANG_SLOT@@"
    while slot in t:
        slot = "@" + slot + "@"
    body = t.replace(D, slot)
    return (
        f"d = {json.dumps(D)}\n"
        f"print({json.dumps(body)}.replace({json.dumps(slot)}, d), end='')\n"
    )


labels = {KEY: [NAME, "Tim Josling GCC tutorial front-end language / QuickJS"]}
wrap = {KEY: emit}

tests = {
    KEY: [
        (
            "external_reference int putint (int x);\n"
            "external_definition int main ();\n"
            "int gcd (int a, int b) {\n"
            "  while (b != 0) {\n"
            "    int t = a % b;\n"
            "    a = b;\n"
            "    b = t;\n"
            "  }\n"
            "  return a;\n"
            "}\n"
            "int main () {\n"
            "  putint (gcd (84, 30));\n"
            "  return 0;\n"
            "}\n",
            "6\n",
        ),
        (
            "external_reference int putchar (int c);\n"
            "external_definition int main ();\n"
            "int main () {\n"
            "  int i = 0;\n"
            "  while (i < 4) {\n"
            "    putchar (65 + i);\n"
            "    i += 1;\n"
            "  }\n"
            "  putchar (10);\n"
            "  return 0;\n"
            "}\n",
            "ABCD\n",
        ),
        (
            "// Recursive fibonacci\n"
            "external_reference int putint (int x);\n"
            "int fib (int n) {\n"
            "  if (n <= 1) { return n; } else { return fib (n - 1) + fib (n - 2); }\n"
            "}\n"
            "int main () {\n"
            "  putint (fib (9));\n"
            "  return 0;\n"
            "}\n",
            "34\n",
        ),
    ]
}

bad = {
    KEY: [
        "external_definition int missing_fn (); int main () { return 0; }\n",
        "int main () { return missing_call (); }\n",
        "int helper () { return 1; }\n",
    ]
}


def register(reg):
    reg(KEY, "qjs", ["--std", "--script", "/tools/exp63029c_treelang.js"], tests[KEY], REF)
