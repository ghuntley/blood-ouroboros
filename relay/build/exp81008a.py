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


def _esc_dq(s, esc_dollar=False):
    s = (
        s.replace('\\', '\\\\')
        .replace('"', '\\"')
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )
    if esc_dollar:
        s = s.replace('$', '\\$')
    return s


def _esc_sq(s):
    return (
        s.replace('\\', '\\\\')
        .replace("'", "\\'")
        .replace('\n', '\\n')
        .replace('\r', '\\r')
        .replace('\t', '\\t')
    )


def emit_vera(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_dq(left) + D + _esc_dq(right)
    text = (
        'public fn main(-> @Unit)\n'
        '  requires(true)\n'
        '  ensures(true)\n'
        '  effects(<IO>)\n'
        '{\n'
        f'  IO.print("{body}")\n'
        '}\n'
    )
    return _make_source(raw, text, 'vera81008')


def emit_elle(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_dq(left) + D + _esc_dq(right)
    text = (
        'use std/prelude;\n'
        'fn main() {\n'
        f'    $printf("{{}}", "{body}");\n'
        '}\n'
    )
    return _make_source(raw, text, 'elle81008')


def emit_spacelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_dq(left) + D + _esc_dq(right)
    text = f'print("{body}");\n'
    return _make_source(raw, text, 'spacelang81008')


def emit_kkc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('kkc wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = _esc_sq(left) + D + _esc_sq(right)
    text = f"println('{body}')\n"
    return _make_source(raw, text, 'kkc81008')


def emit_ludus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_dq(left) + D + _esc_dq(right)
    text = f'print! ("{body}")\n'
    return _make_source(raw, text, 'ludus81008')


def emit_capa(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = _esc_dq(left, esc_dollar=True) + D + _esc_dq(right, esc_dollar=True)
    text = (
        'fun main(stdio: Stdio)\n'
        f'    stdio.print("{body}")\n'
    )
    return _make_source(raw, text, 'capa81008')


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
    'vera81008': emit_vera,
    'elle81008': emit_elle,
    'spacelang81008': emit_spacelang,
    'kkc81008': emit_kkc,
    'ludus81008': emit_ludus,
    'capa81008': emit_capa,
}

# ---- Vera controls ----
_VERA_1 = (
    'public fn safe_divide(@Int, @Int -> @Int)\n'
    '  requires(@Int.1 > 0)\n'
    '  ensures(@Int.result == @Int.0 / @Int.1)\n'
    '  effects(pure)\n'
    '{\n'
    '  @Int.0 / @Int.1\n'
    '}\n'
    'public fn main(-> @Unit)\n'
    '  requires(true)\n'
    '  ensures(true)\n'
    '  effects(<IO>)\n'
    '{\n'
    '  let @Int = safe_divide(2, 10);\n'
    '  let @Int = @Int.0 * 7 + 2;\n'
    '  IO.println(int_to_string(@Int.0))\n'
    '}\n'
)

_VERA_2 = (
    'private fn fact(@Nat -> @Nat)\n'
    '  requires(@Nat.0 >= 0)\n'
    '  ensures(@Nat.result >= 1)\n'
    '  decreases(@Nat.0)\n'
    '  effects(pure)\n'
    '{\n'
    '  if @Nat.0 <= 1 { 1 } else { @Nat.0 * fact(@Nat.0 - 1) }\n'
    '}\n'
    'public fn main(-> @Unit)\n'
    '  requires(true)\n'
    '  ensures(true)\n'
    '  effects(<IO>)\n'
    '{\n'
    '  IO.println(int_to_string(fact(5)))\n'
    '}\n'
)

_VERA_3 = (
    'private fn unwrap_or(@Result<Int, String>, @Int -> @Int)\n'
    '  requires(true)\n'
    '  ensures(true)\n'
    '  effects(pure)\n'
    '{\n'
    '  match @Result<Int, String>.0 {\n'
    '    Ok(@Int) -> @Int.0,\n'
    '    Err(@String) -> @Int.0\n'
    '  }\n'
    '}\n'
    'public fn main(-> @Unit)\n'
    '  requires(true)\n'
    '  ensures(true)\n'
    '  effects(<IO>)\n'
    '{\n'
    '  let @Int = unwrap_or(Ok(42), 0);\n'
    '  let @String = string_concat("ok:", int_to_string(@Int.0));\n'
    '  IO.print(string_concat(@String.0, string_concat(";len=", int_to_string(string_length("abc")))))\n'
    '}\n'
)

# ---- Elle controls ----
_ELLE_1 = (
    'use std/prelude;\n'
    'fn main() {\n'
    '    total := 0;\n'
    '    i := 1;\n'
    '    while i <= 10 {\n'
    '        total += i;\n'
    '        i += 1;\n'
    '    }\n'
    '    $printf("sum={}\\n", total);\n'
    '}\n'
)

_ELLE_2 = (
    'use std/prelude;\n'
    'fn helper(x) {\n'
    '    defer $printf("defer1\\n");\n'
    '    defer $printf("defer2;");\n'
    '    if x > 5 {\n'
    '        $printf("body:1;");\n'
    '        return 1;\n'
    '    } else {\n'
    '        return 0;\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    helper(9);\n'
    '}\n'
)

_ELLE_3 = (
    'use std/prelude;\n'
    'fn main() {\n'
    '    xs := [10, 20, 30, 40];\n'
    '    acc := 0;\n'
    '    for v in xs {\n'
    '        acc += v;\n'
    '    }\n'
    '    $println(acc + xs.len());\n'
    '}\n'
)

# ---- Space-lang controls ----
_SPACE_1 = (
    'let he who is without sin cast the first stone := 42;\n'
    'the line below prints 42;\n'
    'println(he who is without);\n'
)

_SPACE_2 = (
    'func count down from a given `number` to 1 {\n'
    '    if number < 1 { return; }\n'
    '    println(number);\n'
    '    count down from (number - 1);\n'
    '}\n'
    'count down from (3);\n'
)

_SPACE_3 = (
    'struct complex number has a `real part` and an `imaginary part`;\n'
    'let the lost numbers := [4, 8, 15, 16,];\n'
    'let i := 0;\n'
    'let s := 0;\n'
    'while i < length of (the lost numbers) {\n'
    '    s := s + the lost numbers[i];\n'
    '    i := i + 1;\n'
    '}\n'
    'let z := complex { re := 2.0, im := 1.5 };\n'
    'let scaled := z.re * float(2);\n'
    'println(s, ";", scaled);\n'
)

# ---- kkc controls ----
_KKC_1 = (
    'fn f() -> I32 -> I32\n'
    '    sumtin = 420\n'
    '    inst D I32\n'
    '        d (x I32) -> I32\n'
    '            return x + sumtin\n'
    '    return d\n'
    'println(f()(69))\n'
)

_KKC_2 = (
    'fn score(xs)\n'
    '    ys = xs\n'
    '        filter(fn x: x > 2)\n'
    '        map(fn x: x * 10)\n'
    '    return ys sum()\n'
    "v = score([1, 2, 3, 4])\n"
    "'total=\\(v)' println()\n"
)

_KKC_3 = (
    'fn fib(n I32) -> I32\n'
    '    if n <= 1\n'
    '        return n\n'
    '    else\n'
    '        return fib(n - 1) + fib(n - 2)\n'
    "println('fib=\\(fib(7))')\n"
)

# ---- Ludus controls ----
_LUDUS_1 = (
    '& fibonacci with multi-clause pattern matching\n'
    'fn fib {\n'
    '    "Returns the nth fibonacci number."\n'
    '    (1) -> 1\n'
    '    (2) -> 1\n'
    '    (n) -> add (\n'
    '        fib (sub (n, 1))\n'
    '        fib (sub (n, 2)))\n'
    '}\n'
    'print! (fib (10))\n'
)

_LUDUS_2 = (
    'let double = mul (2, _)\n'
    'let res = 16 |> add (_, 5) |> double\n'
    'print! (res)\n'
)

_LUDUS_3 = (
    'let xs = [3, 5, 7]\n'
    'let total = add (first (xs), get (xs, 1), get (xs, 2))\n'
    'let tag = match eq (total, 15) {\n'
    '    true -> "sum="\n'
    '    false -> "bad="\n'
    '}\n'
    'print! (concat (tag, total))\n'
)

# ---- Capa controls ----
_CAPA_1 = (
    'fun classify(score: Float) -> String\n'
    '    if score >= 9.5\n'
    '        return "Excellent"\n'
    '    if score >= 6.5\n'
    '        return "Pass"\n'
    '    return "Fail"\n'
    '\n'
    'fun main(stdio: Stdio)\n'
    '    stdio.println(classify(17.5))\n'
    '    stdio.println(classify(7.0))\n'
)

_CAPA_2 = (
    'fun first_word(body: String) -> Option<String>\n'
    '    return body.split("\\n").get(0)\n'
    '\n'
    'fun main(stdio: Stdio)\n'
    '    match first_word("alpha\\nbeta")\n'
    '        Some(first) -> stdio.println("first line: ${first}")\n'
    '        None -> stdio.println("empty")\n'
)

_CAPA_3 = (
    '@strict_ifc()\n'
    'fun main(stdio: Stdio)\n'
    '    let @secret code = 42\n'
    '    let clean = declassify(code, reason: "audit")\n'
    '    stdio.println("${clean}:ok")\n'
)


SPECS = {
    'vera81008': (
        'vera',
        'LLM-oriented language with @Type.n De Bruijn slots, requires/ensures/effects contracts, and decreases / CPython WASI',
        'https://github.com/aallan/vera',
        [
            (_VERA_1, '37\n'),
            (_VERA_2, '120\n'),
            (_VERA_3, 'ok:42;len=3'),
            (emit_vera('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'public fn bad(-> @Unit) { IO.print("no contract") }\npublic fn main(-> @Unit) requires(true) ensures(true) effects(pure) { () }\n',
            'public fn main(-> @Unit) requires(true) ensures(true) effects(pure) { IO.print("pure violation") }\n',
            'public fn sd(@Int, @Int -> @Int) requires(@Int.1 > 0) ensures(true) effects(pure) { @Int.0 / @Int.1 }\npublic fn main(-> @Unit) requires(true) ensures(true) effects(<IO>) { IO.print(int_to_string(sd(0, 10))) }\n',
            'private fn loop(@Nat -> @Nat) requires(true) ensures(true) effects(pure) { loop(@Nat.0) }\npublic fn main(-> @Unit) requires(true) ensures(true) effects(<IO>) { IO.print(int_to_string(loop(1))) }\n',
        ],
    ),
    'elle81008': (
        'elle',
        'Procedural language with := bindings, LIFO defer, arrays, and $printf/$println / CPython WASI',
        'https://github.com/acquitelol/elle',
        [
            (_ELLE_1, 'sum=55\n'),
            (_ELLE_2, 'body:1;defer2;defer1\n'),
            (_ELLE_3, '104\n'),
            (emit_elle('a"b\\c\n{}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\n{}\nZ\n'),
        ],
        [
            'use std/prelude;\nfn helper() { $println("no main"); }\n',
            'use std/prelude;\nfn main() { $printf("{} {}", 1); }\n',
            'use std/prelude;\nfn main() { $println(undefined_var); }\n',
            'use std/prelude;\nfn main() { x := "unterminated; }\n',
        ],
    ),
    'spacelang81008': (
        'space-lang',
        'Langjam language with multi-word/backtick identifiers, prefix lookup, comment statements, and strict casts / CPython WASI',
        'https://github.com/mrozycki/space-lang',
        [
            (_SPACE_1, '42\n'),
            (_SPACE_2, '3\n2\n1\n'),
            (_SPACE_3, '43;4.0\n'),
            (emit_spacelang('a"b\\c\n`x`\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\n`x`\nZ\n'),
        ],
        [
            'let x := 3.14 * 2;\nprintln(x);\n',
            'let foo bar := 1;\nlet foo baz := 2;\nprintln(foo);\n',
            'println(nonexistent + 1);\n',
            'let x := "unterminated;\n',
        ],
    ),
    'kkc81008': (
        'kkc',
        'Indentation-based C/Haskell/Python hybrid with closures, local inst blocks, postfix chains, and \\() strings / CPython WASI',
        'https://github.com/bingis-khan/kkc',
        [
            (_KKC_1, '489\n'),
            (_KKC_2, 'total=70\n'),
            (_KKC_3, 'fib=13\n'),
            (emit_kkc("a'b\\c\nd\n__INSERT_TABLE__\n").replace(D, 'Z'), "a'b\\c\nd\nZ\n"),
        ],
        [
            "println(unknown_symbol)\n",
            "fn bad(x)\nreturn x\n",
            "println('unterminated)\n",
            "println(1 / 0)\n",
        ],
    ),
    'ludus81008': (
        'ludus',
        'Logo-inspired functional language with multi-clause pattern-matching fns, |> pipelines, and _ placeholders / CPython WASI',
        'https://github.com/thinking-with-computers/ludus',
        [
            (_LUDUS_1, '55'),
            (_LUDUS_2, '42'),
            (_LUDUS_3, 'sum=15'),
            (emit_ludus('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fn only_one { (1) -> 1 }\nprint! (only_one (2))\n',
            'print! (1 + 2)\n',
            'print! (missing_fn (1, 2))\n',
            'print! ("unterminated)\n',
        ],
    ),
    'capa81008': (
        'capa-language',
        'Capability-typed & IFC language with Stdio/Fs capabilities, @secret/@strict_ifc/declassify, and match / CPython WASI',
        'https://github.com/nelsonduarte/capa-language',
        [
            (_CAPA_1, 'Excellent\nPass\n'),
            (_CAPA_2, 'first line: alpha\n'),
            (_CAPA_3, '42:ok\n'),
            (emit_capa('a"b\\c\n${x}\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\n${x}\nZ\n'),
        ],
        [
            'fun leak(x: Int)\n    stdio.println("no cap")\nfun main(stdio: Stdio)\n    leak(1)\n',
            '@strict_ifc()\nfun main(stdio: Stdio)\n    let @secret s = 99\n    stdio.println("${s}")\n',
            'fun helper()\n    return 1\n',
            'fun main(stdio: Stdio)\n    stdio.println("abc" + 1)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81008a.py', k], tests, ref)
