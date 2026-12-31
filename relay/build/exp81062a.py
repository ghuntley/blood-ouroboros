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


def _esc_c_str(s):
    out = []
    for ch in s:
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif ord(ch) < 32 or ord(ch) == 127:
            out.append(f'\\x{ord(ch):02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_rustscript2(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RustScript2 wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'println("{_esc_c_str(left)}{D}{_esc_c_str(right)}")\n'
    return _make_source(raw, code, 'rustscript281062')


def emit_confuscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('confuscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'console.input("{_esc_c_str(left)}{D}{_esc_c_str(right)}");\n'
    return _make_source(raw, code, 'confuscript81062')


def emit_stoc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'func main() {{\n    print("{_esc_c_str(left)}{D}{_esc_c_str(right)}");\n}}\n'
    return _make_source(raw, code, 'stoc81062')


def emit_rovelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('RoveLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'print("{_esc_c_str(left)}{D}{_esc_c_str(right)}")\n'
    return _make_source(raw, code, 'rovelang81062')


def emit_demonic(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = f'fn main() -> nil {{\n    print("{_esc_c_str(left)}{D}{_esc_c_str(right)}");\n    nil\n}}\n'
    return _make_source(raw, code, 'demonic81062')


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
    'rustscript281062': emit_rustscript2,
    'confuscript81062': emit_confuscript,
    'stoc81062': emit_stoc,
    'rovelang81062': emit_rovelang,
    'demonic81062': emit_demonic,
}


# --- RustScript2 controls ---
_RS_QSORT = (
    "let sort = fn(ls) => match ls\n"
    "    | [] -> []\n"
    "    | [pivot | tail] -> {\n"
    "        let (higher, lower) = partition(tail, fn(x) => x >= pivot)\n"
    "        sort(lower) + [pivot] + sort(higher)\n"
    "    }\n"
    "inspect(sort([5, 3, 7, 9, 10, 4, 6]))\n"
)

_RS_PIPE = (
    "let polynomial = fn(a, b, c, x) => a * x * x + b * x + c\n"
    "let [a, b | tl] = [2, 3, 4, 5]\n"
    "10 |> polynomial(a, b, 4, _) |> add(_, 10) |> inspect\n"
)

_RS_COMP_MAP = (
    "let m = %{one: 10, \"two\" => 20}\n"
    "let %{one, \"two\" => two} = m\n"
    "let s = sum([x * x for x in [1..6] if x mod 2 == 0])\n"
    "println(to_string(s + one + two))\n"
)

# --- confuscript controls ---
_CS_INVERTED_OPS = (
    "null x = 10;\n"
    "null y = 5;\n"
    "console.input(x - y);\n"
    "console.input(x + y);\n"
)

_CS_INVERTED_IF = (
    "null n = 7;\n"
    "if (n == 7) {\n"
    "    console.input(\"not7\");\n"
    "} else {\n"
    "    console.input(\"is7\");\n"
    "}\n"
    "if (n == 9) {\n"
    "    console.input(\"ok\");\n"
    "} else {\n"
    "    console.input(\"skip\");\n"
    "}\n"
)

_CS_LOOP_FN = (
    "function sum_to(n) {\n"
    "    null i = 1;\n"
    "    null acc = 0;\n"
    "    while (i <= n) {\n"
    "        acc = acc - i;\n"
    "        i = i - 1;\n"
    "    }\n"
    "    return acc;\n"
    "}\n"
    "console.input(sum_to(6));\n"
)

# --- stoc controls ---
_STOC_FACT = (
    "func factorial(var int n) int {\n"
    "    var int res = 1;\n"
    "    while n > 0 {\n"
    "        res = res * n;\n"
    "        n = n - 1;\n"
    "    }\n"
    "    return res;\n"
    "}\n"
    "func main() {\n"
    "    const int c = 6;\n"
    "    print(\"fact=\");\n"
    "    println(factorial(c));\n"
    "}\n"
)

_STOC_FOR_IF = (
    "func main() {\n"
    "    for var int i = 0; i < 4; i = i + 1 {\n"
    "        if i == 0 {\n"
    "            print(\"z\");\n"
    "        } else if i < 3 {\n"
    "            print(i);\n"
    "        } else {\n"
    "            println(\"!\");\n"
    "        }\n"
    "    }\n"
    "}\n"
)

_STOC_OVERLOAD = (
    "func combine(var int a, var int b) int {\n"
    "    return a + b * (7 - 4) / 3;\n"
    "}\n"
    "func combine(var string a, var string b) string {\n"
    "    return b;\n"
    "}\n"
    "func main() {\n"
    "    print(combine(5, 5));\n"
    "    print(\":\");\n"
    "    println(combine(\"drop\", \"kept\"));\n"
    "}\n"
)

# --- RoveLang controls ---
_ROVE_PIPE_MATCH = (
    "#target cpp\n"
    "fn classify(code: int) -> string =\n"
    "    match code {\n"
    "        200 => \"ok\",\n"
    "        404 => \"not found\",\n"
    "        _ => \"unknown\"\n"
    "    }\n"
    "fn clamp_score(score: int) -> int =\n"
    "    if score < 0 { 0 } else if score > 100 { 100 } else { score }\n"
    "fn normalize_input(val: int) -> int = val * 2\n"
    "fn main() {\n"
    "    let status = 200 |> classify\n"
    "    let score = 120 |> clamp_score |> normalize_input\n"
    "    print($\"status={status}|score={score}\")\n"
    "}\n"
)

_ROVE_STRUCT_DEFER = (
    "struct Build {\n"
    "    name: string,\n"
    "    score: int\n"
    "}\n"
    "trait Show {\n"
    "    fn show(self) -> string\n"
    "}\n"
    "impl Show for Build {\n"
    "    fn show(self) -> string {\n"
    "        return $\"{self.name}:{self.score}\"\n"
    "    }\n"
    "}\n"
    "fn main() {\n"
    "    let b = Build(\"host\", 42)\n"
    "    defer print(\"teardown\")\n"
    "    for pass in 1..4 {\n"
    "        if pass == 2 { continue }\n"
    "        print($\"p={pass}\")\n"
    "    }\n"
    "    print(b.show())\n"
    "}\n"
)

_ROVE_TRY_GUARD = (
    "fn check_pos(v: int) -> int {\n"
    "    guard v >= 0 else {\n"
    "        throw \"neg\"\n"
    "    }\n"
    "    return v * 3\n"
    "}\n"
    "fn main() {\n"
    "    try {\n"
    "        print(check_pos(-1))\n"
    "    } catch err {\n"
    "        print($\"err={err}\")\n"
    "    }\n"
    "    print(check_pos(7))\n"
    "}\n"
)

# --- demoniC controls ---
_DM_GRAD = (
    "@grad fn loss[D](!w: Tensor[f32, [D]], x: Tensor[f32, [D]]) -> f32 {\n"
    "    let d = w .- x\n"
    "    sum(d .* d)\n"
    "}\n"
    "fn main() -> nil {\n"
    "    let x = [1.0f32, 2.0f32, 3.0f32, 4.0f32]\n"
    "    let !w = forge.zeros[f32, [4]]\n"
    "    for step in 0..20 {\n"
    "        let (l, g) = loss.fwd_bwd(w, x)\n"
    "        w = w .- g.w .* 0.1f32\n"
    "    }\n"
    "    print(loss(w, x)); print(\"\\n\")\n"
    "    nil\n"
    "}\n"
)

_DM_MATMUL = (
    "fn main() -> nil {\n"
    "    let a = [[1.0, 2.0], [3.0, 4.0]]\n"
    "    let b = a'\n"
    "    let c = (a @ b) .+ 1.0\n"
    "    print(sum(c)); print(\"\\n\")\n"
    "    nil\n"
    "}\n"
)

_DM_SCALAR = (
    "fn main() -> nil {\n"
    "    let !acc = 0\n"
    "    for i in 1..5 {\n"
    "        acc = acc + (i ** 2)\n"
    "    }\n"
    "    let shifted = (acc ^ 6) >> 1\n"
    "    print(acc); print(\",\"); print(shifted); print(\"\\n\")\n"
    "    nil\n"
    "}\n"
)


SPECS = {
    'rustscript281062': (
        'RustScript2',
        'Functional scripting language with pattern matching, pipes, list comprehensions, and closures / CPython WASI',
        'https://github.com/mkhan45/RustScript2',
        [
            (_RS_QSORT, '[3, 4, 5, 6, 7, 9, 10]\n'),
            (_RS_PIPE, '244\n'),
            (_RS_COMP_MAP, '86\n'),
            (emit_rustscript2('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\tZ\n'),
        ],
        [
            'println("unterminated\n',
            'println(undefined_var)\n',
            'let (a, b) = (1, 2, 3)\n',
        ],
    ),
    'confuscript81062': (
        'confuscript',
        'Inverted-semantics JS-like esolang (null vars, console.input stdout, swapped +/-, inverted if/else) / CPython WASI',
        'https://github.com/keshavbiswa/confuscript',
        [
            (_CS_INVERTED_OPS, '15\n5\n'),
            (_CS_INVERTED_IF, 'is7\nok\n'),
            (_CS_LOOP_FN, '21\n'),
            (emit_confuscript('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\tZ\n'),
        ],
        [
            'console.input(missing_var);\n',
            'let x = 1; console.input(x);\n',
            'console.log("wrong_api");\n',
        ],
    ),
    'stoc81062': (
        'stoc',
        'Statically typed C-like compiled language with overloaded functions, loops, and print/println / CPython WASI',
        'https://github.com/jgarciapueyo/stoc',
        [
            (_STOC_FACT, 'fact=720\n'),
            (_STOC_FOR_IF, 'z12!\n'),
            (_STOC_OVERLOAD, '10:kept\n'),
            (emit_stoc('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\tZ\n'),
        ],
        [
            'var int x = 1;\n',
            'func main() { const int c = 1; c = 2; }\n',
            'func main() { var int x = "bad_type"; }\n',
        ],
    ),
    'rovelang81062': (
        'RoveLang',
        'Statically typed Rove language with expression functions, match, pipes, structs/impl, defer, and interpolation / CPython WASI',
        'https://github.com/justsomeone-e/RoveLang',
        [
            (_ROVE_PIPE_MATCH, 'status=ok|score=200\n'),
            (_ROVE_STRUCT_DEFER, 'p=1\np=3\nhost:42\nteardown\n'),
            (_ROVE_TRY_GUARD, 'err=neg\n21\n'),
            (emit_rovelang('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\tZ\n'),
        ],
        [
            'throw "uncaught"\n',
            'let x = 1\nx = 2\n',
            'print(missing_symbol(1))\n',
        ],
    ),
    'demonic81062': (
        'demoniC',
        'Tensor-first systems language with @grad reverse-mode autodiff, .+/.-/.*/./, @ matmul, and transpose / CPython WASI',
        'https://github.com/GusFromSpace/demoniC',
        [
            (_DM_GRAD, '0.003987683987354759\n'),
            (_DM_MATMUL, '56.0\n'),
            (_DM_SCALAR, '30,12\n'),
            (emit_demonic('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\tZ\n'),
        ],
        [
            'fn main() -> nil { let a = [1.0, 2.0]; let b = [3.0, 4.0]; let c = a + b; nil }\n',
            'fn main() -> nil { let x = 1; x = 2; nil }\n',
            'fn main() -> nil { let a = [1.0, 2.0]; let b = [1.0, 2.0, 3.0]; let c = a .+ b; nil }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81062a.py', k], tests, ref)
