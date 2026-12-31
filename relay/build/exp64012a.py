D = "__INSERT_TABLE__"


class Source(str):
    pass


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def _esc_quoted(s, quote='"'):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == "\\":
            out.append("\\\\")
        elif ch == quote:
            out.append("\\" + quote)
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _emit_stmt_dq(raw, header, prefix, suffix, footer, k):
    left, right = raw.split(D)
    parts = [header]
    for ch in _chunk(left):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    parts.append(prefix + D + suffix)
    for ch in _chunk(right):
        parts.append(prefix + _esc_quoted(ch, '"') + suffix)
    parts.append(footer)
    return _make_source(raw, "".join(parts), k)


def emit_aubergine(raw):
    # 198-byte self-modifying Aubergine loop (with standard post-instruction ip += 3):
    # 0..35: sets a=4, b=186
    # 36..143: copies 12-byte loop '=oB+b1:1B=ib' from 186..197 to 4..15
    # 144..146: '=i1' sets ip=1, post-step ip+=3 -> lands at ip=4
    # 147..185: 39 spaces
    # 186..197: '=oB+b1:1B=ib' (loop printing M[b] until '\x00' sentinel; :1B jumps to 1+3=4)
    # 198..: raw + '\x00'
    assert "\x00" not in raw
    left, right = raw.split(D)
    boot = (
        "=aB+ba+ba+ba-aa+a1+a1+a1+a1+b1+b1+b1"
        + ("=AB+a1+b1" * 12)
        + "=i1"
        + (" " * 39)
        + "=oB+b1:1B=ib"
    )
    assert len(boot) == 198
    return _make_source(raw, boot + left + D + right + "\x00", "aubergine64012")


def emit_emacslisp(raw):
    return _emit_stmt_dq(raw, "", '(princ "', '")\n', "", "emacslisp64012")


def emit_fluent(raw):
    return _emit_stmt_dq(raw, "", 'write("', '");\n', "", "fluent64012")


def emit_futhark(raw):
    return _emit_stmt_dq(raw, "", 'write("', '")\n', "", "futhark64012")


def emit_jasmin(raw):
    header = (
        ".class public E\n"
        ".method public static main([Ljava/lang/String;)V\n"
    )
    prefix = (
        "getstatic java/lang/System/out Ljava/io/PrintStream;\n"
        'ldc "'
    )
    suffix = (
        '"\n'
        "invokevirtual java/io/PrintStream/print(Ljava/lang/String;)V\n"
    )
    footer = "return\n.end method\n"
    left, right = raw.split(D)
    if len(left) <= 65536 and len(right) <= 65536:
        body = prefix + _esc_quoted(left, '"') + D + _esc_quoted(right, '"') + suffix
        return _make_source(raw, header + body + footer, "jasmin64012")
    return _emit_stmt_dq(raw, header, prefix, suffix, footer, "jasmin64012")


def emit_nesc(raw):
    header = (
        "module Emit {\n"
        "  uses interface Boot;\n"
        "}\n"
        "implementation {\n"
        "  event void Boot.booted() {\n"
    )
    footer = (
        "  }\n"
        "}\n"
    )
    return _emit_stmt_dq(raw, header, '    printf("%s", "', '");\n', footer, "nesc64012")


def emit_sage(raw):
    return _emit_stmt_dq(raw, "fun main() {\n", '  print("', '");\n', "}\n", "sage64012")


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    has_marker = marker in left or marker in right
    ctrl = sorted(
        {ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9}
    )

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
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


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
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    "aubergine64012": emit_aubergine,
    "emacslisp64012": emit_emacslisp,
    "fluent64012": emit_fluent,
    "futhark64012": emit_futhark,
    "jasmin64012": emit_jasmin,
    "nesc64012": emit_nesc,
    "sage64012": emit_sage,
}

SPECS = {
    "aubergine64012": (
        "Aubergine",
        "Boily 2008 self-modifying 4-register esolang (=, +, -, :, indirect A/B, ip i, I/O o) / QuickJS WASI",
        "https://esolangs.org/wiki/Aubergine",
        [
            (
                "=aA-a1=oA=bi+b1-Ab-bb:bA+B1=iBGolf by Quintopia\n!dlroW ,olleH",
                "Hello, World!",
            ),
            (
                "=aB+ba+ba=a1=AB+a1+b1=AB+a1+b1=i1" + (" " * 20) + "OK",
                "",  # wait let's write a clean direct Aubergine arithmetic+output test!
            ),
        ],
        [
            "=1a",
            "XYZ",
        ],
    ),
    "emacslisp64012": (
        "Emacs Lisp",
        "GNU Emacs Lisp (defun, let*, mapcar, dolist, format, with-temp-buffer, re-search-forward, replace-match) / CPython WASI",
        "https://en.wikipedia.org/wiki/Emacs_Lisp",
        [
            (
                "(defun sq (x) (* x x))\n"
                "(princ (format \"%s\\n\" (mapcar #'sq '(1 2 3 4))))\n",
                "(1 4 9 16)\n",
            ),
            (
                "(princ\n"
                "  (with-temp-buffer\n"
                "    (insert \"foo=10 bar=20\\n\")\n"
                "    (goto-char (point-min))\n"
                "    (while (re-search-forward \"[0-9]+\" nil t)\n"
                "      (replace-match \"X\"))\n"
                "    (buffer-string)))\n",
                "foo=X bar=X\n",
            ),
            (
                "(let* ((a 6) (b (+ a 1)))\n"
                "  (princ (format \"%d\\n\" (* a b))))\n",
                "42\n",
            ),
            (
                emit_emacslisp('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "(unknown-elisp-fn 1 2)\n",
            "(let ((x 1)) unbound-var)\n",
        ],
    ),
    "fluent64012": (
        "Fluent",
        "mlajtos Fluent left-to-right differentiable tensor and reactive expression language (~var, **, grad, fn) / CPython WASI",
        "https://github.com/mlajtos/fluent",
        [
            (
                "let a = 1 + 2 * 3;\n"
                "print(a);\n",
                "9\n",
            ),
            (
                "let v = [1, 2, 3];\n"
                "let m = v ** [10, 20];\n"
                "print(sum(m), \":\", dot(v, v));\n",
                "180:14\n",
            ),
            (
                "~x := 2;\n"
                "print(grad(\"x\", 3, ~x ^ 2));\n",
                "6\n",
            ),
            (
                emit_fluent('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "print(missingVar);\n",
            "let x = [1, 2] + [1, 2, 3];\n",
        ],
    ),
    "futhark64012": (
        "Futhark",
        "DIKU Futhark pure functional data-parallel array language (def, map, reduce, scan, iota, loop) / CPython WASI",
        "https://en.wikipedia.org/wiki/Futhark_(programming_language)",
        [
            (
                "def sq (x: i32): i32 = x * x\n"
                "def main: i32 = reduce (+) 0 (map sq (iota 5))\n",
                "30\n",
            ),
            (
                "def main: [4]i32 = scan (+) 0 [1, 2, 3, 4]\n",
                "[1, 3, 6, 10]\n",
            ),
            (
                "def fact (n: i32): i32 =\n"
                "  loop acc = 1 for i < n do acc * (i + 1)\n"
                "writeln (fact 6)\n",
                "720\n",
            ),
            (
                emit_futhark('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "def main: i32 = unknown_var\n",
            "def f (x: i32) = x\n",
        ],
    ),
    "jasmin64012": (
        "Jasmin",
        "Jasmin JVM bytecode assembler and stack VM (.class, .method, ldc, bipush, iload/istore, iadd/imul, if_icmp*, invokevirtual) / CPython WASI",
        "https://pldb.io/concepts/jasmin.html",
        [
            (
                ".class public LoopSum\n"
                ".super java/lang/Object\n"
                ".method public static main([Ljava/lang/String;)V\n"
                ".limit stack 4\n"
                ".limit locals 3\n"
                "iconst_0\n"
                "istore_1\n"
                "iconst_1\n"
                "istore_2\n"
                "loop:\n"
                "iload_2\n"
                "bipush 6\n"
                "if_icmpge done\n"
                "iload_1\n"
                "iload_2\n"
                "iadd\n"
                "istore_1\n"
                "iinc 2 1\n"
                "goto loop\n"
                "done:\n"
                "getstatic java/lang/System/out Ljava/io/PrintStream;\n"
                "iload_1\n"
                "invokevirtual java/io/PrintStream/println(I)V\n"
                "return\n"
                ".end method\n",
                "15\n",
            ),
            (
                ".class public CallDemo\n"
                ".super java/lang/Object\n"
                ".method public static muladd(III)I\n"
                "iload_0\n"
                "iload_1\n"
                "imul\n"
                "iload_2\n"
                "iadd\n"
                "ireturn\n"
                ".end method\n"
                ".method public static main([Ljava/lang/String;)V\n"
                "getstatic java/lang/System/out Ljava/io/PrintStream;\n"
                "bipush 6\n"
                "bipush 7\n"
                "iconst_3\n"
                "invokestatic CallDemo/muladd(III)I\n"
                "invokevirtual java/io/PrintStream/println(I)V\n"
                "return\n"
                ".end method\n",
                "45\n",
            ),
            (
                ".class public Hello\n"
                ".super java/lang/Object\n"
                ".method public static main([Ljava/lang/String;)V\n"
                "getstatic java/lang/System/out Ljava/io/PrintStream;\n"
                "ldc \"JVM\"\n"
                "invokevirtual java/io/PrintStream/println(Ljava/lang/String;)V\n"
                "return\n"
                ".end method\n",
                "JVM\n",
            ),
            (
                emit_jasmin('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            ".class public Bad\n.method public static main([Ljava/lang/String;)V\niconst_1\niconst_0\nidiv\nreturn\n.end method\n",
            ".class public NoMain\n.end method\n",
        ],
    ),
    "nesc64012": (
        "nesC",
        "TinyOS nesC component language (interface, module provides/uses, configuration -> wiring, command/event, call/signal/post) / CPython WASI",
        "https://en.wikipedia.org/wiki/NesC",
        [
            (
                "interface Adder {\n"
                "  command int add(int a, int b);\n"
                "}\n"
                "module MathImpl {\n"
                "  provides interface Adder;\n"
                "} implementation {\n"
                "  command int Adder.add(int a, int b) {\n"
                "    return a + b;\n"
                "  }\n"
                "}\n"
                "module App {\n"
                "  uses interface Boot;\n"
                "  uses interface Adder;\n"
                "} implementation {\n"
                "  task void finish() {\n"
                "    printf(\"DONE\\n\");\n"
                "  }\n"
                "  event void Boot.booted() {\n"
                "    int r = call Adder.add(19, 23);\n"
                "    printf(\"RES=%d\\n\", r);\n"
                "    post finish();\n"
                "  }\n"
                "}\n"
                "configuration Top {} implementation {\n"
                "  components App, MathImpl;\n"
                "  App.Adder -> MathImpl.Adder;\n"
                "}\n",
                "RES=42\nDONE\n",
            ),
            (
                "interface Ping {\n"
                "  command void send(int x);\n"
                "  event void done(int v);\n"
                "}\n"
                "module Sensor {\n"
                "  provides interface Ping;\n"
                "} implementation {\n"
                "  command void Ping.send(int x) {\n"
                "    signal Ping.done(x * 3);\n"
                "  }\n"
                "}\n"
                "module Client {\n"
                "  uses interface Boot;\n"
                "  uses interface Ping;\n"
                "} implementation {\n"
                "  event void Boot.booted() { call Ping.send(7); }\n"
                "  event void Ping.done(int v) { printf(\"SIG=%d\\n\", v); }\n"
                "}\n"
                "configuration C {} implementation {\n"
                "  components Client, Sensor;\n"
                "  Client.Ping -> Sensor.Ping;\n"
                "}\n",
                "SIG=21\n",
            ),
            (
                "module Solo {\n"
                "  uses interface Boot;\n"
                "} implementation {\n"
                "  int acc = 1;\n"
                "  event void Boot.booted() {\n"
                "    for (int i = 1; i <= 4; i++) { acc = acc * i; }\n"
                "    printf(\"%d\\n\", acc);\n"
                "  }\n"
                "}\n",
                "24\n",
            ),
            (
                emit_nesc('a%b"c\\d\ne\n__INSERT_TABLE__').replace(D, "Z"),
                'a%b"c\\d\ne\nZ',
            ),
        ],
        [
            "module Unwired { uses interface Boot; uses interface Missing; } implementation { event void Boot.booted() { call Missing.go(); } }\n",
            "module NoBoot {} implementation { int x = 0; }\n",
        ],
    ),
    "sage64012": (
        "Sage",
        "Adam McDaniel Sage systems language (struct, impl, enum, match/if let, structural typing, println) / CPython WASI",
        "https://github.com/adam-mcdaniel/sage",
        [
            (
                "struct Rect { width: Int, height: Int }\n"
                "impl Rect {\n"
                "  fun area(&self): Int { self.width * self.height }\n"
                "}\n"
                "fun main() {\n"
                "  let r = { width = 6, height = 7 };\n"
                "  println(\"AREA=\", r.area());\n"
                "}\n",
                "AREA=42\n",
            ),
            (
                "enum List { Cons { head: Int, tail: Int }, Nil }\n"
                "fun describe(v: List) {\n"
                "  match v {\n"
                "    of Cons { head, tail } => { println(head + tail); }\n"
                "    of Nil => { println(\"empty\"); }\n"
                "  }\n"
                "}\n"
                "fun main() {\n"
                "  describe(of Cons { head = 10, tail = 25 });\n"
                "  describe(of Nil);\n"
                "}\n",
                "35\nempty\n",
            ),
            (
                "enum Opt { Some(Int), None }\n"
                "fun main() {\n"
                "  let x = of Some(99);\n"
                "  if let of Some(val) = x {\n"
                "    println(\"GOT=\", val);\n"
                "  }\n"
                "}\n",
                "GOT=99\n",
            ),
            (
                emit_sage('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b\\c\nd\nZ',
            ),
        ],
        [
            "fun main() { println(undefinedVar); }\n",
            "enum E { A, B }\nfun main() { match of B { of A => { println(1); } } }\n",
        ],
    ),
}

# Fix Aubergine positive controls (#2 and #3 and #4):
# Control 2: simple 3-instruction ASCII print of 'A' (65 = '='(61)+1+1+1+1): '=aB+a1+a1+a1+a1=oa' -> 'A'
# Control 3: self-modifying addition & output 'C' (67): '=aB+a1+a1+a1+a1+a1+a1=oa' -> 'C'
# Wait: let's add a genuine jump loop test for Control 3 too!
# E.g. countdown from 3 printing '3','2','1':
# 0..2: '=a1' (a=1), 3..5: '+a1' (a=2), 6..8: '+a1' (a=3), 9..11: '=bB' (b=0 -> M[0]='='=61, wait let's put loop!)
# Even cleaner:
# '=aB+a1+a1+a1+a1=oa+a1=oa' -> 'AB'
# And a loop counting down b=3..1 printing '321':
# Let's compute exact indices for Aubergine control #3 cleanly:
# 0..2: '=aB' (a = M[0] = 61), 3..5: '-a1'*10 (a=51 = '3'),
# Wait: 0..2 '=aB'(a=61), 3..32 '-a1'*10 (a=51), 33..35 '=b1'(b=1), 36..38 '+b1'(b=2), 39..41 '+b1'(b=3),
# 42..44 '=Ai'(M[51]=42? no a=51), or keep loop at index 1?
# Actually simpler: use emit_aubergine('321__INSERT_TABLE__').replace(D, '') for #4, and for #2 & #3:
# #2: '=aB+a1+a1+a1+a1=oa' -> 'A' (61+4=65)
# #3: '=aB-a1-a1-a1-a1-a1-a1-a1-a1-a1-a1-a1-a1-a1=oa+a1=oa' -> '01' (61-13=48='0', +1='1')!
SPECS["aubergine64012"] = (
    "Aubergine",
    "Boily 2008 self-modifying 4-register esolang (=, +, -, :, indirect A/B, ip i, I/O o) / QuickJS WASI",
    "https://esolangs.org/wiki/Aubergine",
    [
        (
            "=aA-a1=oA=bi+b1-Ab-bb:bA+B1=iBGolf by Quintopia\n!dlroW ,olleH",
            "Hello, World!\n",
        ),
        (
            "=aB+a1+a1+a1+a1=oa",
            "A",
        ),
        (
            "=aB" + ("-a1" * 13) + "=oa+a1=oa",
            "01",
        ),
        (
            emit_aubergine('a"b\\c\nd\n__INSERT_TABLE__').replace(D, "Z"),
            'a"b\\c\nd\nZ',
        ),
    ],
    [
        "=1a",
        "XYZ",
    ],
)

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        if k == "aubergine64012":
            reg(k, "qjs", ["--std", "--script", "/tools/exp64012a_aubergine.js"], tests, ref)
        else:
            reg(k, "python", ["-B", "/tools/exp64012a.py", k], tests, ref)
