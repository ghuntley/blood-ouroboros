D = "__INSERT_TABLE__"
K = "untyped81038"
NAME = "UntypedScript"
REF = "https://github.com/User0332/UntypedScript"


class Source(str):
    pass


def _emit_chunk(s):
    out = []
    parts = []
    buf = []
    for c in s:
        o = ord(c)
        if c == "\\":
            buf.append("\\\\")
        elif c == '"':
            buf.append('\\"')
        elif c == "\n":
            buf.append("\\n")
        elif c == "\r":
            buf.append("\\r")
        elif c == "\t":
            buf.append("\\t")
        elif o < 32 or o == 127:
            if buf:
                parts.append(f'  printf("%s", "{"".join(buf)}")')
                buf = []
            parts.append(f'  printf("%c", {o})')
        else:
            buf.append(c)
    if buf:
        parts.append(f'  printf("%s", "{"".join(buf)}")')
    return parts


def emit(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    # Note: UntypedScript forbids \xXX and \uXXXX; printable ASCII + \n\r\t use %s, any other control chars use printf("%c", ord)
    l_clean = all(32 <= ord(c) < 127 or c in "\n\r\t" for c in left)
    r_clean = all(32 <= ord(c) < 127 or c in "\n\r\t" for c in right)
    if l_clean and r_clean:
        def esc(s):
            return (
                s.replace("\\", "\\\\")
                .replace('"', '\\"')
                .replace("\n", "\\n")
                .replace("\r", "\\r")
                .replace("\t", "\\t")
            )
        body = f'  printf("%s", "{esc(left)}{D}{esc(right)}")\n'
    else:
        lines = _emit_chunk(left) + [f'  printf("%s", "{D}")'] + _emit_chunk(right)
        body = "\n".join(lines) + "\n"
    prog = (
        'import { printf } from "<libc>"\n'
        "const main = () => {\n"
        f"{body}"
        "  return 0\n"
        "}\n"
        "export { main }\n"
    )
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
        "Untyped JS-like compiled language (import libc/puts/printf/struct/const/arrow fn/export { main }) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        'import { printf } from "<libc>"\nconst main = () => { printf("\\u0041")\nreturn 0 }\nexport { main }',
        'import { printf } from "<libc>"\nconst main = () => { const x = 1\nx = 2\nreturn 0 }\nexport { main }',
        'import { printf } from "<libc>"\nconst main = () => { printf("%d", 1)\nreturn 0 }',
        'import { printf } from "<libc>"\nconst main = () => { printf("%d", 1 / 0)\nreturn 0 }\nexport { main }',
        'import { printf } from "<libc>"\nstruct P { name }\nconst get_p = () => { return ["Joe"] }\nconst main = () => { printf(get_p().name)\nreturn 0 }\nexport { main }',
    ]
}


def register(reg):
    t1 = (
        'import { printf } from "<libc>"\n'
        "struct Person {\n"
        "  name, age\n"
        "}\n"
        "const get_person = () => {\n"
        "  const struct Person person = [\"Joe\", 23]\n"
        "  return person\n"
        "}\n"
        "const main = () => {\n"
        "  const struct Person p = get_person()\n"
        "  printf(\"%s:%d\\n\", p.name, p.age)\n"
        "  return 0\n"
        "}\n"
        "export { main }\n"
    )
    t2 = (
        'import puts from "<libc>"\n'
        'import { printf } from "<libc>"\n'
        "const fact = (n) => {\n"
        "  if (n <= 1) { return 1 }\n"
        "  return n * fact(n - 1)\n"
        "}\n"
        "const main = () => {\n"
        "  puts(\"Factorial:\")\n"
        "  printf(\"%d\\n\", fact(6))\n"
        "  return 0\n"
        "}\n"
        "export { main }\n"
    )
    t3 = (
        'import { printf } from "<libc>"\n'
        "const main = () => {\n"
        "  let i = 1\n"
        "  let sum = 0\n"
        "  while (i <= 5) {\n"
        "    sum = sum + i * i\n"
        "    i = i + 1\n"
        "  }\n"
        "  printf(\"%d\\n\", sum)\n"
        "  return 0\n"
        "}\n"
        "export { main }\n"
    )
    tests = [
        (t1, "Joe:23\n"),
        (t2, "Factorial:\n720\n"),
        (t3, "55\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038k_untyped.js"], tests, REF)
