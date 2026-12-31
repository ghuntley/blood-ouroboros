D = "__INSERT_TABLE__"
K = "varyk81038"
NAME = "varyk"
REF = "https://github.com/Varyk-Lang/varyk"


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
    if not raw.endswith("\n"):
        raise ValueError("Varyk println! wrapper requires trailing LF")
    left, right = raw[:-1].split(D)
    prog = f'fn main() {{\n  println!("{{}}", "{_esc_str(left)}{D}{_esc_str(right)}");\n}}\n'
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
        "Rust-targeting backend language (struct/enum/match/fn/let mut/closures/iter/println!/format!) / QuickJS",
    ]
}

wrap = {K: emit}

bad = {
    K: [
        "fn main() { let x = 1; x = 2; }",
        "fn main() { println!(\"{}\", missingVar); }",
        "fn add(a: i32, b: i32) -> i32 { a + b }\nfn main() { add(1); }",
        "fn helper() { }",
        'fn main() { println!("unterminated); }',
    ]
}


def register(reg):
    t1 = (
        "struct User { name: string }\n"
        "fn rename(mut u: User) {\n"
        "  u.name = \"Bob\";\n"
        "}\n"
        "fn main() {\n"
        "  let mut u = User { name: \"Alice\" };\n"
        "  println!(\"{}\", u.name);\n"
        "  rename(u);\n"
        "  println!(\"{}\", u.name);\n"
        "}\n"
    )
    t2 = (
        "fn main() {\n"
        "  let names = [\"ada\", \"charles\", \"grace\", \"lin\"];\n"
        "  let n = names.iter().filter(|s| s.len() > 3).count();\n"
        "  println!(\"count={}\", n);\n"
        "}\n"
    )
    t3 = (
        "enum Status { Ready, Busy }\n"
        "fn check(ok: bool) -> Result {\n"
        "  if ok { Ok(42) } else { Err(\"fail\") }\n"
        "}\n"
        "fn run(flag: bool) -> Result {\n"
        "  let v = check(flag)?;\n"
        "  Ok(v + 8)\n"
        "}\n"
        "fn main() {\n"
        "  let s = Status::Ready;\n"
        "  let tag = match s { Status::Ready => \"R\", Status::Busy => \"B\" };\n"
        "  let a = match run(true) { Ok(x) => format!(\"{}\", x), Err(e) => e };\n"
        "  let b = match run(false) { Ok(x) => format!(\"{}\", x), Err(e) => e };\n"
        "  println!(\"{}:{}:{}\", tag, a, b);\n"
        "}\n"
    )
    tests = [
        (t1, "Alice\nBob\n"),
        (t2, "count=2\n"),
        (t3, "R:50:fail\n"),
    ]
    reg(K, "qjs", ["--std", "--script", "/tools/exp81038f_varyk.js"], tests, REF)
