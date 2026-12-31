D = "__INSERT_TABLE__"


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii()
    assert raw.count(D) == 1
    assert isinstance(text, str) and text.isascii()
    assert text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s, escape_braces=False):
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
        elif escape_braces and ch == "{":
            out.append("\\{")
        elif escape_braces and ch == "}":
            out.append("\\}")
        elif o < 32 or o >= 127:
            out.append(f"\\x{o:02x}")
        else:
            out.append(ch)
    return "".join(out)


def _chunk(s, size=65536):
    if not s:
        return []
    return [s[i : i + size] for i in range(0, len(s), size)]


def emit_coderive(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = []
    for ch in _chunk(left):
        parts.append('outs("' + _esc_dq(ch, escape_braces=True) + '")\n')
    parts.append('outs("' + D + '")\n')
    for ch in _chunk(right):
        parts.append('outs("' + _esc_dq(ch, escape_braces=True) + '")\n')
    return _make_source(raw, "".join(parts), "coderive81044")


def emit_strela(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("strela wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = [
        "module Table {\n",
        "    import Std.IO.println;\n",
        "    function main(): int {\n",
    ]
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('        println("' + _esc_dq(l) + D + _esc_dq(r) + '");\n')
        else:
            parts.append('        println("' + _esc_dq(ln) + '");\n')
    parts.append("        return 0;\n    }\n}\n")
    return _make_source(raw, "".join(parts), "strela81044")


def emit_lenar(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("lenar wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = []
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('println("' + _esc_dq(l) + D + _esc_dq(r) + '");\n')
        else:
            parts.append('println("' + _esc_dq(ln) + '");\n')
    return _make_source(raw, "".join(parts), "lenar81044")


def emit_eira(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("eira-lang wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = []
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('chant "' + _esc_dq(l) + D + _esc_dq(r) + '";\n')
        else:
            parts.append('chant "' + _esc_dq(ln) + '";\n')
    return _make_source(raw, "".join(parts), "eira81044")


def emit_cionc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("cionc wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = ["main := fn()\n"]
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('    println("' + _esc_dq(l) + D + _esc_dq(r) + '")\n')
        else:
            parts.append('    println("' + _esc_dq(ln) + '")\n')
    return _make_source(raw, "".join(parts), "cionc81044")


def emit_lom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith("\n"):
        raise ValueError("lom wrapper requires trailing LF")
    lines = raw[:-1].split("\n")
    parts = ["fn main() -> Unit\n"]
    for ln in lines:
        if D in ln:
            l, r = ln.split(D)
            parts.append('  println("' + _esc_dq(l) + D + _esc_dq(r) + '")\n')
        else:
            parts.append('  println("' + _esc_dq(ln) + '")\n')
    parts.append("end\n")
    return _make_source(raw, "".join(parts), "lom81044")


def emit_alkyl(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    parts = ['import "std/print";\nint main() {\n']
    for ch in _chunk(left):
        parts.append('  std.printf("{}", "' + _esc_dq(ch) + '");\n')
    parts.append('  std.printf("{}", "' + D + '");\n')
    for ch in _chunk(right):
        parts.append('  std.printf("{}", "' + _esc_dq(ch) + '");\n')
    parts.append("  return 0;\n}\n")
    return _make_source(raw, "".join(parts), "alkyl81044")


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = "@#"
    while marker in left or marker in right:
        marker += "@"
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and "\n" not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + "n":
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    "coderive81044": emit_coderive,
    "strela81044": emit_strela,
    "lenar81044": emit_lenar,
    "eira81044": emit_eira,
    "cionc81044": emit_cionc,
    "lom81044": emit_lom,
    "alkyl81044": emit_alkyl,
}

SPECS = {
    "coderive81044": (
        "Coderive",
        "Quantifier-first imperative language with multi-return slots and O(1) lazy ranges / CPython WASI",
        "https://github.com/coderive-lang/Coderive",
        [
            (
                'local divide(a: int, b: int)\n'
                ':: quotient: float, remainder: int, status: text {\n'
                '    if b == 0 {\n'
                '        ~> (0.0, 0, "division by zero")\n'
                '    }\n'
                '    ~> (a / b, a % b, "ok")\n'
                '}\n'
                'q, r, s := [quotient, remainder, status]:divide(17, 5)\n'
                'out("{17} / 5 = {q} rem {r} ({s})")\n',
                '17 / 5 = 3.4 rem 2 (ok)\n',
            ),
            (
                'huge : [text] = [0 to 1Qi]\n'
                'for i of 0 to 5 {\n'
                '    if i % 2 == 0 { huge[i] = "even" }\n'
                '    else          { huge[i] = "odd"  }\n'
                '}\n'
                'acc := 1\n'
                'for k of 1..32#*2 {\n'
                '    acc = acc + k\n'
                '}\n'
                'out("{huge[4]}:{huge[5]}:{acc}")\n',
                'even:odd:64\n',
            ),
            (
                'policy Printable {\n'
                '    print() :: output: text\n'
                '}\n'
                'share Document with Printable {\n'
                '    title: text = "Untitled"\n'
                '    policy print() :: output: text {\n'
                '        ~> (output: "Doc:{this.title}")\n'
                '    }\n'
                '    share main() {\n'
                '        doc := Document()\n'
                '        doc.title = "Codex"\n'
                '        if all[10 > 2, any[false, doc.title == any["Codex", "Beta"]]] {\n'
                '            out(doc.print())\n'
                '        }\n'
                '    }\n'
                '}\n',
                'Doc:Codex\n',
            ),
            (
                emit_coderive('a"b{c}d\\e\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b{c}d\\e\nZ',
            ),
        ],
        [
            'local bad(x: int) :: a: int, b: int { ~> (x) }\nx, y := [a, b]:bad(1)\n',
            'x := unknownVar + 1\nout(x)\n',
            'if all[true { out("oops") }\n',
        ],
    ),
    "strela81044": (
        "strela",
        "Statically typed module-based OOP language with Std.IO.println / CPython WASI",
        "https://github.com/sunverwerth/strela",
        [
            (
                'module Fib {\n'
                '    import Std.IO.println;\n'
                '    function fib(n: int): int {\n'
                '        if (n < 2) { return n; } else { return fib(n - 1) + fib(n - 2); }\n'
                '    }\n'
                '    function main(): int {\n'
                '        println(fib(10));\n'
                '        return 0;\n'
                '    }\n'
                '}\n',
                '55\n',
            ),
            (
                'module Loop {\n'
                '    import Std.IO.println;\n'
                '    function sumTo(limit: int): int {\n'
                '        let acc: int = 0;\n'
                '        let i: int = 1;\n'
                '        while (i <= limit) {\n'
                '            acc = acc + i;\n'
                '            i = i + 1;\n'
                '        }\n'
                '        return acc;\n'
                '    }\n'
                '    function main(): int {\n'
                '        println(sumTo(12));\n'
                '        return 0;\n'
                '    }\n'
                '}\n',
                '78\n',
            ),
            (
                'module Greet {\n'
                '    import Std.IO.println;\n'
                '    function tag(ok: bool): string {\n'
                '        if (ok) { return "strela-ok"; } else { return "no"; }\n'
                '    }\n'
                '    function main(): int {\n'
                '        println(tag(3 * 4 == 12));\n'
                '        return 0;\n'
                '    }\n'
                '}\n',
                'strela-ok\n',
            ),
            (
                emit_strela('a"b\\c\n__INSERT_TABLE__\n').replace(D, "Z"),
                'a"b\\c\nZ\n',
            ),
        ],
        [
            'module MissingImport { function main(): int { println("no"); return 0; } }\n',
            'module NoMain { import Std.IO.println; function helper(): int { return 1; } }\n',
            'module BadType { import Std.IO.println; function f(x: int): int { return x; } function main(): int { println(f("str")); return 0; } }\n',
        ],
    ),
    "lenar81044": (
        "lenar",
        "Rust-hosted toy language with fn() [] closures and space-separated args / CPython WASI",
        "https://github.com/marc2332/lenar",
        [
            (
                'println("Running -> " Lenar.version);\n'
                'let speak = fn(msg) [] {\n'
                '    println(msg);\n'
                '    "Hey!"\n'
                '};\n'
                'println(speak("Hello?"));\n'
                'if(isEqual(1 1)) {\n'
                '    println(speak("Again"));\n'
                '}\n',
                'Running -> 0.1.0\nHello?\nHey!\nAgain\nHey!\n',
            ),
            (
                'let factor = 3;\n'
                'let scale = fn(x) [factor] {\n'
                '    x * factor + 2\n'
                '};\n'
                'println(scale(14));\n',
                '44\n',
            ),
            (
                'let fib = fn(n) [] {\n'
                '    if(isLess(n 2)) {\n'
                '        return n;\n'
                '    }\n'
                '    add(fib(sub(n 1)) fib(sub(n 2)))\n'
                '};\n'
                'println(fib(8));\n',
                '21\n',
            ),
            (
                emit_lenar('line1"a\\b\n__INSERT_TABLE__\n').replace(D, "Z"),
                'line1"a\\b\nZ\n',
            ),
        ],
        [
            'let x = 5\nprintln(x);\n',
            'let f = fn(a) [] { a };\nprintln(f(1 2));\n',
            'println(missingVar);\n',
        ],
    ),
    "eira81044": (
        "eira-lang",
        "Magic-themed imperative language with spells, signs, attunements, and cycles / CPython WASI",
        "https://github.com/frostnova721/eira-lang",
        [
            (
                'spell fact(n: Num):: Num {\n'
                '    fate n <= 1 {\n'
                '        release 1;\n'
                '    }\n'
                '    release n * cast fact with n - 1;\n'
                '}\n'
                'chant cast fact with 5;\n',
                '120\n',
            ),
            (
                'sign Sword {\n'
                '    material: Text,\n'
                '}\n'
                'attune Sword {\n'
                '    spell describe() {\n'
                '        chant ego.material;\n'
                '    }\n'
                '}\n'
                'mark sword = ~Sword with { material: "Phoenix Steel", };\n'
                'cast sword.describe;\n'
                'bind nums: Deck<Num> = [1, 2, 3];\n'
                'nums[0] = 10;\n'
                'chant nums[0] + cast parseNum with "32";\n',
                'Phoenix Steel\n42\n',
            ),
            (
                'mark total = 0;\n'
                'step ~~ 1..6 {\n'
                '    fate step == 3 {\n'
                '        flow;\n'
                '    }\n'
                '    fate step == 6 {\n'
                '        sever;\n'
                '    }\n'
                '    total = total + step;\n'
                '}\n'
                'chant total;\n',
                '12\n',
            ),
            (
                emit_eira('magic"line\\1\n__INSERT_TABLE__\n').replace(D, "Z"),
                'magic"line\\1\nZ\n',
            ),
        ],
        [
            'bind x = 10;\nx = 20;\n',
            'chant parseNum("12abc");\n',
            'bind d: Deck<Num, 2> = [1, 2, 3];\n',
        ],
    ),
    "cionc81044": (
        "cionc",
        "Functional-imperative toy language with match arms, fn bindings, and structs / CPython WASI",
        "https://github.com/Robbepop/cionc",
        [
            (
                'faculty := fn(n: num) -> num\n'
                '    match n\n'
                '        | 0 => 1\n'
                '        | _ => n * faculty(n - 1)\n'
                '\n'
                'main := fn()\n'
                '    println(faculty(6))\n',
                '720\n',
            ),
            (
                'struct Person {\n'
                '    name: String,\n'
                '    age: num,\n'
                '}\n'
                'classify := fn(x: num) -> str\n'
                '    match x\n'
                '        | 1 => "one"\n'
                '        | 2 => "two"\n'
                '        | _ => "many"\n'
                'main := fn()\n'
                '    p := Person { name: "Ada", age: 36 }\n'
                '    println(p.name)\n'
                '    println(classify(2))\n',
                'Ada\ntwo\n',
            ),
            (
                'pair := (10, 25)\n'
                'add := fn(a: num, b: num) -> num a + b\n'
                'main := fn()\n'
                '    println(add(pair.0, pair.1))\n',
                '35\n',
            ),
            (
                emit_cionc('cionc"q\\r\n__INSERT_TABLE__\n').replace(D, "Z"),
                'cionc"q\\r\nZ\n',
            ),
        ],
        [
            'helper := fn() 1\n',
            'f := fn(n: num) -> num match n | 0 => 1\nmain := fn() println(f(2))\n',
            'main := fn() println(undefinedSym)\n',
        ],
    ),
    "lom81044": (
        "lom",
        "LLM-repair-native language with import-enforced builtins and Int exit codes / CPython WASI",
        "https://github.com/lom-lang/lom",
        [
            (
                'from string import {len}\n'
                'fn main() -> Unit\n'
                '    println(len("hello"))\n'
                'end\n',
                '5\n',
            ),
            (
                'fn double(n: Int) -> Int\n'
                '    n * 2\n'
                'end\n'
                'fn add_one(n: Int) -> Int\n'
                '    n + 1\n'
                'end\n'
                'fn main() -> Unit\n'
                '    let v = 10 |> double |> add_one\n'
                '    println(v)\n'
                'end\n',
                '21\n',
            ),
            (
                'fn fact(n: Int) -> Int\n'
                '    let r = 1\n'
                '    let i = 2\n'
                '    while i <= n\n'
                '        r = r * i\n'
                '        i = i + 1\n'
                '    end\n'
                '    r\n'
                'end\n'
                'fn main() -> Int\n'
                '    println(fact(5))\n'
                '    0\n'
                'end\n',
                '120\n',
            ),
            (
                emit_lom('lom"a\\b\n__INSERT_TABLE__\n').replace(D, "Z"),
                'lom"a\\b\nZ\n',
            ),
        ],
        [
            'fn main() -> Unit\n    println(len("hello"))\nend\n',
            'fn main() -> Int\n    999\nend\n',
            'fn main() -> Unit\n    println("unclosed")\n',
        ],
    ),
    "alkyl81044": (
        "alkyl",
        "C/Zig-inspired language with errnum, purge, tainted '?' unwrap, and std.printf / CPython WASI",
        "https://github.com/FaranAiki/alkyl",
        [
            (
                'import "std/print";\n'
                'errnum[ErrIntegerDivisionByZero]\n'
                'int? divby(pristine int a, pristine int b) {\n'
                '  if (b == 0) {\n'
                '    purge ErrIntegerDivisionByZero;\n'
                '  }\n'
                '  return a / b;\n'
                '}\n'
                'int main() {\n'
                '  reason "check tainted fallback"\n'
                '  immutable int ok = divby(21, 3) ? 0, fb = divby(1, 0) ? 2;\n'
                '  std.printf("{}:{}\\n", ok, fb);\n'
                '  return 0;\n'
                '}\n',
                '7:2\n',
            ),
            (
                'import "std/print";\n'
                'premeta {\n'
                '  reason "loop test"\n'
                '}\n'
                'int main() {\n'
                '  int t = 2;\n'
                '  while (t < 100) {\n'
                '    t *= 2;\n'
                '  }\n'
                '  std.printf("t={}\\n", t);\n'
                '  return 0;\n'
                '}\n',
                't=128\n',
            ),
            (
                'import "std/print";\n'
                'define float as single;\n'
                'int fact(int n) {\n'
                '  if n <= 1 then return 1;\n'
                '  return n * fact(n - 1);\n'
                '}\n'
                'int main() {\n'
                '  print fact(6);\n'
                '  return 0;\n'
                '}\n',
                '720\n',
            ),
            (
                emit_alkyl('a"b{}c\\d\n__INSERT_TABLE__').replace(D, "Z"),
                'a"b{}c\\d\nZ',
            ),
        ],
        [
            'int main() { std.printf("no import"); return 0; }\n',
            'import "std/print";\nint main() { immutable int x = 1; x = 2; return 0; }\n',
            'import "std/print";\nerrnum[E]\nint? f() { purge E; }\nint main() { int x = f() + 1; return 0; }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, "python", ["-B", "/tools/exp81044a.py", k], tests, ref)
