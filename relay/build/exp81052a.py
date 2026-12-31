D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert raw.count(D) == 1
    assert text.count(D) == 1
    assert text.isascii()
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_str(s, quote):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == quote:
            out.append('\\' + quote)
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _encode_template(raw, quote):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    has_nl = right.endswith('\n')
    if has_nl:
        right = right[:-1]
    return _esc_str(left, quote) + D + _esc_str(right, quote), has_nl


def emit_feral(raw):
    enc, has_nl = _encode_template(raw, "'")
    fn = 'println' if has_nl else 'print'
    text = f"let io = import('std/io');\nio.{fn}('{enc}');\n"
    return _make_source(raw, text, 'feral81052')


def emit_relax(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_str(left, '"') + D + _esc_str(right, '"')
    text = f'define i32 Main() {{\n\tPrint("{enc}")\n\treturn 0\n}}\n'
    return _make_source(raw, text, 'relax81052')


def emit_avaloni(raw):
    enc, has_nl = _encode_template(raw, '"')
    fn = 'println' if has_nl else 'print'
    text = (
        'import io\n\n'
        'def __main__ = (val args : [string]) -> void:\n'
        f'    Io.{fn}("{enc}")\n'
        '    return\n'
    )
    return _make_source(raw, text, 'avaloni81052')


def emit_vitalis(raw):
    enc, has_nl = _encode_template(raw, '"')
    fn = 'println' if has_nl else 'print'
    text = f'fn main() {{\n    {fn}("{enc}");\n}}\n'
    return _make_source(raw, text, 'vitalis81052')


def emit_vext(raw):
    enc, has_nl = _encode_template(raw, '"')
    fn = 'Println' if has_nl else 'Print'
    text = f'IO.{fn}("{enc}");\n'
    return _make_source(raw, text, 'vext81052')


def emit_banek(raw):
    enc, has_nl = _encode_template(raw, '"')
    fn = 'println' if has_nl else 'print'
    text = f'{fn}("{enc}");\n'
    return _make_source(raw, text, 'banek81052')


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
        if has_marker:
            s = s.replace(marker, marker + 'a')
        s = (
            s.replace('\\', marker + 'b')
            .replace("'", marker + 'q')
            .replace('"', marker + 'd')
            .replace('\n', marker + 'n')
            .replace('\r', marker + 'r')
            .replace('\t', marker + 'v')
        )
        for o in ctrl:
            s = s.replace(chr(o), f'{marker}x{o:02x}')
        return s

    enc = encode_half(left) + D + encode_half(right)
    return enc, marker, has_marker, ctrl


def js_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', 'String.fromCharCode(34)'),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f'String.fromCharCode({o})'))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, has_marker, ctrl = _wrap_common(t)
    rules = [
        (marker + 'n', r"'\n'"),
        (marker + 'r', r"'\r'"),
        (marker + 'v', r"'\t'"),
        (marker + 'q', r"'\''"),
        (marker + 'd', "'\"'"),
        (marker + 'b', r"'\\'"),
    ]
    for o in ctrl:
        rules.append((f'{marker}x{o:02x}', f"'\\x{o:02x}'"))
    if has_marker:
        rules.append((marker + 'a', f"'{marker}'"))
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'feral81052': emit_feral,
    'relax81052': emit_relax,
    'avaloni81052': emit_avaloni,
    'vitalis81052': emit_vitalis,
    'vext81052': emit_vext,
    'banek81052': emit_banek,
}

# --- Feral controls ---
_FERAL_FACT = (
    "let io = import('std/io');\n"
    "let facto = fn(num) {\n"
    "    let fact = 1;\n"
    "    for i in irange(num, 1, -1) {\n"
    "        fact *= i;\n"
    "    }\n"
    "    return fact;\n"
    "};\n"
    "io.println('factorial of 5 is: ', facto(5));\n"
)

_FERAL_STRUCT = (
    "let io = import('std/io');\n"
    "let pairTy = struct(a = 10, b = 20);\n"
    "let p1 = pairTy();\n"
    "let p2 = pairTy(30);\n"
    "let p3 = pairTy(b = 30);\n"
    "p1.a = 99;\n"
    "io.println(p1.a, ' ', p1.b, '|', p2.a, ' ', p2.b, '|', p3.a, ' ', p3.b);\n"
)

_FERAL_CLOSURE = (
    "let io = import('std/io');\n"
    "let makeAdder = fn(base) {\n"
    "    return fn(x) { return base + x; };\n"
    "};\n"
    "let add7 = makeAdder(7);\n"
    "let sum = 0;\n"
    "let i = 1;\n"
    "while i <= 5 {\n"
    "    if i % 2 == 1 { sum += add7(i); }\n"
    "    else { sum += i; }\n"
    "    i += 1;\n"
    "}\n"
    "io.println(sum);\n"
)

# --- Relax-Language controls ---
_RELAX_FACT = (
    "/* Recursive factorial in Relax */\n"
    "define i64 Fact(i64 N) {\n"
    "\tif (N <= 1) {\n"
    "\t\treturn 1\n"
    "\t}\n"
    "\treturn N * Fact(N - 1)\n"
    "}\n"
    "define i32 Main(i64 ArgC, i8** ArgV) {\n"
    "\tPrint(Fact(6))\n"
    "\treturn 0\n"
    "}\n"
)

_RELAX_CALC = (
    "#Include ./src/lib/Console.rlx\n"
    "define i32 Main() {\n"
    "\ti64 Left := 7\n"
    "\ti64 Right := 6\n"
    "\ti8 Op := '*'\n"
    "\tif (Op = '+') {\n"
    "\t\tPrint(Left + Right)\n"
    "\t} else if (Op = '*') {\n"
    "\t\tPrint(Left * Right)\n"
    "\t} else {\n"
    "\t\tPrint(0)\n"
    "\t}\n"
    "\treturn 0\n"
    "}\n"
)

_RELAX_WHILE = (
    "define i32 Main() {\n"
    "\ti64 I := 1\n"
    "\ti64 Acc := 0\n"
    "\twhile (I <= 10) {\n"
    "\t\tAcc += I\n"
    "\t\tI += 1\n"
    "\t}\n"
    "\tPrint(Acc)\n"
    "\treturn 0\n"
    "}\n"
)

# --- avaloni controls ---
_AVALONI_TELEPORT = (
    "import io\n"
    "import quant\n\n"
    "def __main__ = (val args : [string]) -> void:\n"
    "    -- quantum teleportation from Avalon spec\n"
    "    val source = 0q1,\n"
    "        destination = 0q0,\n"
    "        ancilla = 0q0\n"
    "    Quant.had(ref destination)\n"
    "    Quant.cx(ref destination, ref ancilla)\n"
    "    Quant.cx(ref source, ref ancilla)\n"
    "    Quant.had(ref source)\n"
    "    var source_bit = cast(ref source) -> bit,\n"
    "        ancilla_bit = cast(ref ancilla) -> bit\n"
    "    if source_bit == 0b1:\n"
    "        Quant.pz(ref destination)\n"
    "    if ancilla_bit == 0b1:\n"
    "        Quant.px(ref destination)\n"
    "    var destination_bit = cast(ref destination) -> bit\n"
    "    Io.println(string(destination_bit))\n"
    "    return\n"
)

_AVALONI_FIB = (
    "import io\n\n"
    "def fib = (val n : int) -> int:\n"
    "    if n <= 1:\n"
    "        return n\n"
    "    return fib(n - 1) + fib(n - 2)\n\n"
    "def __main__ = (val args : [string]) -> void:\n"
    "    Io.println(string(fib(10)))\n"
    "    return\n"
)

_AVALONI_LOOP = (
    "import io\n\n"
    "def __main__ = (val args : [string]) -> void:\n"
    "    var i = 1\n"
    "    var acc = 0\n"
    "    while i <= 6:\n"
    "        acc = acc + i * i\n"
    "        i = i + 1\n"
    "    Io.println(string(acc))\n"
    "    return\n"
)

# --- vitalis controls ---
_VITALIS_STRUCT = (
    "struct Rect {\n"
    "    w: i64,\n"
    "    h: i64,\n"
    "}\n"
    "impl Rect {\n"
    "    fn area(self: Rect) -> i64 {\n"
    "        self.w * self.h\n"
    "    }\n"
    "}\n"
    "module math {\n"
    "    fn add(a: i64, b: i64) -> i64 { a + b }\n"
    "    fn mul(a: i64, b: i64) -> i64 { a * b }\n"
    "}\n"
    "fn main() {\n"
    "    let r: Rect = Rect { w: 5, h: 3 };\n"
    "    let m: i64 = math::add(10, math::mul(3, 4));\n"
    "    println(str_cat(to_string_i64(r.area()), str_cat(\" \", to_string_i64(m))));\n"
    "}\n"
)

_VITALIS_CLOSURE_MATCH = (
    "@evolvable\n"
    "fn classify(x: i64) -> i64 {\n"
    "    match x {\n"
    "        1 => 100,\n"
    "        2 => 200,\n"
    "        _ => 0,\n"
    "    }\n"
    "}\n"
    "fn main() {\n"
    "    let double = |x: i64| -> i64 { x * 2 };\n"
    "    let a: i64 = 21 |> double;\n"
    "    let b: i64 = classify(2);\n"
    "    println(str_cat(to_string_i64(a), str_cat(\" \", to_string_i64(b))));\n"
    "}\n"
)

_VITALIS_TRY_ARR = (
    "fn risky() -> i64 {\n"
    "    throw(404, \"not found\");\n"
    "    1\n"
    "}\n"
    "fn main() {\n"
    "    let res: i64 = try {\n"
    "        risky()\n"
    "    } catch e {\n"
    "        println(e);\n"
    "        array_sum(array_range(1, 6))\n"
    "    };\n"
    "    println(to_string_i64(res));\n"
    "}\n"
)

# --- Vext controls ---
_VEXT_OVERLOAD = (
    "int square(int n) { return n * n; }\n"
    "string greet(string name = \"Guy\") { return \"Hello, \" + name + \"!\"; }\n"
    "IO.Println(greet(\"Vext\"));\n"
    "IO.Println(greet());\n"
    "IO.Println(square(3));\n"
)

_VEXT_LOOP = (
    "int total = 0;\n"
    "for (int j = 0; j < 5; j++) {\n"
    "    total += j;\n"
    "    if (j % 2 == 0) IO.Println(j);\n"
    "}\n"
    "IO.Println(\"sum=\" + total);\n"
)

_VEXT_INTRINSICS = (
    "int x1 = 10;\n"
    "string s = \"Vext\";\n"
    "bool flag = true;\n"
    "float p = Math.Pow(2, 5);\n"
    "IO.Println(x1.Type + \" \" + x1.ToString() + \" \" + s.Length + \" \" + p + \" flag=\" + flag);\n"
)

# --- Banek controls ---
_BANEK_CLOSURE = (
    "func counter() {\n"
    "    let mut n = 0;\n"
    "    func next() {\n"
    "        n += 1;\n"
    "        return n;\n"
    "    }\n"
    "    return next;\n"
    "}\n"
    "let count = counter();\n"
    "println(count());\n"
    "println(count());\n"
)

_BANEK_FOR_IF = (
    "let mut i;\n"
    "for i = 1; i <= 5; i += 1 do {\n"
    "    if i == 3 then continue;\n"
    "    let kind = if i % 2 == 0 then \"even\" else \"odd\";\n"
    "    println(i, kind);\n"
    "}\n"
)

_BANEK_ARRAY_OPS = (
    "let mut scores = [10, 20];\n"
    "let original = scores;\n"
    "scores[0] += 5;\n"
    "scores = append(scores, 30);\n"
    "println(original);\n"
    "println(scores);\n"
    "let sq = |x| -> x ^ 2;\n"
    "println(\"ha\" * 3, sq(2 ^ 3));\n"
)

SPECS = {
    'feral81052': (
        'Feral',
        'Dynamically typed imperative language with first-class functions and structs / CPython WASI',
        'https://github.com/Feral-Lang/Feral',
        [
            (_FERAL_FACT, 'factorial of 5 is: 120\n'),
            (_FERAL_STRUCT, '99 20|30 20|10 30\n'),
            (_FERAL_CLOSURE, '36\n'),
            (emit_feral('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "let x = 10\n",
            "io.println('no import');\n",
            "let io = import('std/io');\nio.println('unterminated);\n",
        ],
    ),
    'relax81052': (
        'Relax-Language',
        'Statically typed C-like systems language with define functions and Print overloading / CPython WASI',
        'https://github.com/CloakerSmoker/Relax-Language',
        [
            (_RELAX_FACT, '720'),
            (_RELAX_CALC, '42'),
            (_RELAX_WHILE, '55'),
            (emit_relax('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "define i64 Foo() { return 1 }\n",
            "define i32 Main() { Print(10 / 0) return 0 }\n",
            "define i32 Main() { /* unclosed\n",
        ],
    ),
    'avaloni81052': (
        'avaloni',
        'Classical-quantum hybrid programming language with qubit gates and indentation blocks / CPython WASI',
        'https://github.com/avalon-lang/avaloni',
        [
            (_AVALONI_TELEPORT, '0b1\n'),
            (_AVALONI_FIB, '55\n'),
            (_AVALONI_LOOP, '91\n'),
            (emit_avaloni('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "import io\ndef __main__ = (val args : [string]) -> void:\n    val x = 1\n    x = 2\n    return\n",
            "def __main__ = (val args : [string]) -> void:\n    Io.println(\"no import\")\n    return\n",
            "import io\ndef helper = () -> int:\n    return 1\n",
        ],
    ),
    'vitalis81052': (
        'vitalis',
        'Typed systems and evolutionary language with structs, match, closures, and pipelines / CPython WASI',
        'https://github.com/ModernOps888/vitalis',
        [
            (_VITALIS_STRUCT, '15 22\n'),
            (_VITALIS_CLOSURE_MATCH, '42 200\n'),
            (_VITALIS_TRY_ARR, 'not found\n15\n'),
            (emit_vitalis('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            "fn main() { let x: i64 = 1; x = 2; }\n",
            "fn helper() -> i64 { 1 }\n",
            "fn main() { let x: i64 = 1 / 0; }\n",
        ],
    ),
    'vext81052': (
        'Vext',
        'Typed imperative language with auto inference, function overloading, and IO/Math intrinsics / CPython WASI',
        'https://github.com/Guy1414/Vext',
        [
            (_VEXT_OVERLOAD, 'Hello, Vext!\nHello, Guy!\n9\n'),
            (_VEXT_LOOP, '0\n2\n4\nsum=10\n'),
            (_VEXT_INTRINSICS, 'int 10 4 32 flag=True\n'),
            (emit_vext('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'int x = "hello";\n',
            'IO.Println("unclosed");\nIO.Println(missing_var);\n',
            'IO.Println("missing_semi")\n',
        ],
    ),
    'banek81052': (
        'Banek',
        'Dynamically typed language with closures, arrays, and if-expressions / Go-inspired CPython WASI',
        'https://github.com/djordje200179/Banek',
        [
            (_BANEK_CLOSURE, '1\n2\n'),
            (_BANEK_FOR_IF, '1 odd\n2 even\n4 even\n5 odd\n'),
            (_BANEK_ARRAY_OPS, '[15, 20]\n[15, 20, 30]\nhahaha 64\n'),
            (emit_banek('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'let x = 5;\nx = 6;\n',
            'func f(a) { return a; }\nprintln(f(1, 2));\n',
            'println(2 ^ -1);\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81052a.py', k], tests, ref)
