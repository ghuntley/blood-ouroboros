import json

D = "__INSERT_TABLE__"


class Source(str):
    pass


def _c_esc(s):
    out = []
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
            out.append("\\x%02x" % o)
        else:
            out.append(ch)
    return "".join(out)


def emit_zig(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = [
        'const std = @import("std");\n'
        "pub fn main() !void {\n"
        "    const out = std.io.getStdOut().writer();\n"
    ]
    if a:
        parts.append('    try out.writeAll("' + _c_esc(a) + '");\n')
    parts.append('    try out.writeAll("' + D + '");\n')
    if b:
        parts.append('    try out.writeAll("' + _c_esc(b) + '");\n')
    parts.append("}\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_purescript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["module Main where\nimport Effect.Console (write)\nmain = do\n"]
    if a:
        parts.append('  write "' + _c_esc(a) + '"\n')
    parts.append('  write "' + D + '"\n')
    if b:
        parts.append('  write "' + _c_esc(b) + '"\n')
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_eff(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = []
    if a:
        parts.append('print_string "' + _c_esc(a) + '";\n')
    parts.append('print_string "' + D + '";\n')
    if b:
        parts.append('print_string "' + _c_esc(b) + '";\n')
    else:
        parts.append("()\n")
    if parts[-1].endswith(";\n"):
        parts[-1] = parts[-1][:-2] + "\n"
    t = Source("".join(parts))
    t.raw = raw
    return t


def emit_blyx(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    a, b = raw.split(D)
    parts = ["fn main() {\n"]
    if a:
        parts.append('    print!("' + _c_esc(a) + '");\n')
    parts.append('    print!("' + D + '");\n')
    if b:
        parts.append('    print!("' + _c_esc(b) + '");\n')
    parts.append("}\n")
    t = Source("".join(parts))
    t.raw = raw
    return t


def py_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "d = " + json.dumps(D) + "\n"
        + "print(" + json.dumps(a + mark + b) + ".replace(" + json.dumps(mark) + ", d), end='')\n"
    )


def js_wrap(t):
    s = str(t)
    assert s.count(D) == 1
    a, b = s.split(D)
    mark = "@__M__@"
    while mark in a or mark in b:
        mark += "0"
    return (
        "const d = " + json.dumps(D) + ";\n"
        + "std.out.puts(" + json.dumps(a + mark + b) + ".split(" + json.dumps(mark) + ").join(d));\n"
    )


labels = {
    "zig64022": [
        "Zig",
        "Zig systems language (pub fn main, for ranges, switch, struct literals, orelse, wrapping +%, std.io) / Python WASI",
    ],
    "purescript64022": [
        "PureScript",
        "PureScript strict ML/Haskell functional language (module Main, ADTs, case, foldl/map, do-notation) / Python WASI",
    ],
    "eff64022": [
        "eff",
        "Bauer & Pretnar Eff algebraic effects & multi-shot delimited continuation handlers (effect, perform, handle..with) / Python WASI",
    ],
    "blyx64022": [
        "Blyx",
        "Blyx curly-brace numerical language (fn implicit tail return, 0x/0b/1_000 literals, vectors, dot/sum, println!) / Python WASI",
    ],
}

wrap = {
    "zig64022": emit_zig,
    "purescript64022": emit_purescript,
    "eff64022": emit_eff,
    "blyx64022": emit_blyx,
}

tests = {
    "zig64022": [
        (
            'const std = @import("std");\n'
            "const Pair = struct { a: i32, b: i32 };\n"
            "fn score(x: i32) i32 {\n"
            "    return switch (x) {\n"
            "        1, 2 => 10,\n"
            "        3 => 30,\n"
            "        else => 99,\n"
            "    };\n"
            "}\n"
            "pub fn main() !void {\n"
            "    var total: i32 = 0;\n"
            "    for (1..5) |i| {\n"
            "        total += score(i);\n"
            "    }\n"
            "    const p = Pair{ .a = total, .b = null orelse 7 };\n"
            '    std.debug.print("{d},{d}\\n", .{ p.a, p.b });\n'
            "}\n",
            "149,7\n",
        ),
        (
            'const std = @import("std");\n'
            "pub fn main() !void {\n"
            "    const wrapped: u32 = 4294967290 +% 10;\n"
            "    const w = try std.io.getStdOut();\n"
            '    try w.print("{d}\\n", .{ wrapped });\n'
            "}\n",
            "4\n",
        ),
        (
            'const std = @import("std");\n'
            "pub fn main() !void {\n"
            "    const out = std.io.getStdOut().writer();\n"
            '    try out.writeAll("zig-ok");\n'
            "}\n",
            "zig-ok",
        ),
    ],
    "purescript64022": [
        (
            "module Main where\n"
            "import Prelude\n"
            "import Effect.Console (log)\n"
            "data Expr = Lit Int | Add Expr Expr\n"
            "eval (Lit n) = n\n"
            "eval (Add a b) = eval a + eval b\n"
            "main = do\n"
            "  let e = Add (Lit 19) (Add (Lit 20) (Lit 3))\n"
            "  log (show (eval e))\n",
            "42\n",
        ),
        (
            "module Main where\n"
            "import Effect.Console (log)\n"
            "main = log (show (foldl (\\a x -> a + x * x) 0 (filter (\\n -> mod n 2 == 1) [1, 2, 3, 4, 5])))\n",
            "35\n",
        ),
        (
            "module Main where\n"
            "import Effect.Console (write)\n"
            'main = write ("ps" <> "-" <> "ok")\n',
            "ps-ok",
        ),
    ],
    "eff64022": [
        (
            "effect Choose : unit -> bool;;\n"
            "let all_choices = handle\n"
            "  let x = if perform (Choose ()) then 10 else 20 in\n"
            "  let y = if perform (Choose ()) then 1 else 2 in\n"
            "  [x + y]\n"
            "with\n"
            "| val v -> v\n"
            "| effect (Choose _) k -> (k true) @ (k false);;\n"
            "let rec sum xs = match xs with | [] -> 0 | [a; b; c; d] -> a + b + c + d;;\n"
            "print_int (sum all_choices)\n",
            "66",
        ),
        (
            "effect Fail : string -> int;;\n"
            "let safe = handle\n"
            '  10 + (perform (Fail "boom"))\n'
            "with\n"
            "| val x -> string_of_int x\n"
            '| effect (Fail msg) _ -> "caught:" ^ msg;;\n'
            "print_endline safe\n",
            "caught:boom\n",
        ),
        (
            'print_string "eff-ok"\n',
            "eff-ok",
        ),
    ],
    "blyx64022": [
        (
            "fn norm2(a: Vec, b: Vec) -> i64 {\n"
            "    dot(a, b) + sum(a)\n"
            "}\n"
            "fn main() {\n"
            "    let x = [1, 2, 3];\n"
            "    let y = [4, 5, 6];\n"
            '    println!("{}", norm2(x, y));\n'
            "}\n",
            "38\n",
        ),
        (
            "fn fact(n: i64) -> i64 {\n"
            "    let acc = 1;\n"
            "    for i in 1..n + 1 {\n"
            "        acc = acc * i;\n"
            "    }\n"
            "    acc\n"
            "}\n"
            "fn main() {\n"
            "    let bonus = 0xA + 0b101 + 1_000;\n"
            '    println!("{}:{}", fact(5), bonus);\n'
            "}\n",
            "120:1015\n",
        ),
        (
            'fn main() { print!("blyx-ok"); }\n',
            "blyx-ok",
        ),
    ],
}

bad = {
    "zig64022": [
        "const x: i32 = 1;",
        'pub fn main() !void { const x = 1 / 0; }',
        'pub fn main() !void { std.debug.print("{d", .{ 1 }); }',
    ],
    "purescript64022": [
        "main = 1",
        "module Main where\nmain = unknownVar 1\n",
        "module Main where\nmain = log (show (div 10 0))\n",
    ],
    "eff64022": [
        "effect E : unit -> unit;; perform (E ())",
        "let x = (1 + ",
        "print_int (10 / 0)",
    ],
    "blyx64022": [
        "fn helper() -> i64 { 1 }",
        "fn main() { let x = 10 / 0; }",
        "fn main() { let a = [1, 2]; let b = [3]; let c = dot(a, b); }",
    ],
}

refs = {
    "zig64022": "https://ziglang.org/",
    "purescript64022": "http://www.purescript.org/",
    "eff64022": "https://pldb.io/concepts/eff.html",
    "blyx64022": "https://pldb.io/concepts/blyx.html",
}


def register(reg):
    for k, ref in refs.items():
        reg(k, "python", ["-B", "/tools/exp64022a.py", k], tests[k], ref)
