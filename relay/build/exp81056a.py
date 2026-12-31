"""Module contract for exp810 lane 56: r4, snekky, melting-lang, CPlatypus, feint, JexCompiler, Cordy, dom."""

D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii(), 'raw must be ASCII str'
    assert raw.count(D) == 1, 'raw must contain __INSERT_TABLE__ exactly once'
    assert text.count(D) == 1, 'wrapped source must contain __INSERT_TABLE__ exactly once'
    assert text.isascii(), 'wrapped source must be pure ASCII'
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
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
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


# 1. r4 (r481056)
def _r4_emit_chunk(s):
    parts = []
    buf = []

    def flush():
        if buf:
            parts.append('"' + ''.join(buf) + '" "%s" print ')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if ch == '"' or o < 32 or o >= 127:
            flush()
            if ch == '\n':
                parts.append('cr ')
            else:
                parts.append(f'{o} emit ')
        else:
            buf.append(ch)
    flush()
    return ''.join(parts)


def emit_r4(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    code = ': ' + _r4_emit_chunk(left) + '"' + D + '" "%s" print ' + _r4_emit_chunk(right) + ';\n'
    return _make_source(raw, code, 'r481056')


# 2. snekky (snekky81056)
def emit_snekky(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('snekky Sys.println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'Sys.println("' + _esc_dq(left) + D + _esc_dq(right) + '");\n'
    return _make_source(raw, code, 'snekky81056')


# 3. melting-lang (melt81056)
def emit_melt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('melting-lang print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'print "' + _esc_dq(left) + D + _esc_dq(right) + '";\n'
    return _make_source(raw, code, 'melt81056')


# 4. CPlatypus (cplatypus81056)
def emit_cplatypus(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CPlatypus print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = '#lang=default#\nprint("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, code, 'cplatypus81056')


# 5. feint (feint81056)
def emit_feint(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('feint print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, code, 'feint81056')


# 6. JexCompiler (jex81056)
def emit_jex(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('JexCompiler println wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'println("' + _esc_dq(left) + D + _esc_dq(right) + '");\n'
    return _make_source(raw, code, 'jex81056')


# 7. Cordy (cordy81056)
def emit_cordy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cordy print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, code, 'cordy81056')


# 8. dom (dom81056)
def emit_dom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('dom print wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = 'print("' + _esc_dq(left) + D + _esc_dq(right) + '")\n'
    return _make_source(raw, code, 'dom81056')


# Shared js_wrap / py_wrap decoding only left and right around __INSERT_TABLE__
def _wrap_half(s, marker):
    has_marker = marker in s
    ctrl = sorted({ord(c) for c in s if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})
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
    return s, has_marker, ctrl


def _js_decode_expr(s, marker):
    enc, has_marker, ctrl = _wrap_half(s, marker)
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
        if tok in enc:
            expr += f".split('{tok}').join({repl})"
    return expr


def _py_decode_expr(s, marker):
    enc, has_marker, ctrl = _wrap_half(s, marker)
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
        if tok in enc:
            expr += f".replace('{tok}', {repl})"
    return expr


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    l_expr = _js_decode_expr(left, marker)
    r_expr = _js_decode_expr(right, marker)
    res = f"std.out.puts({l_expr} + '{D}' + {r_expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    l_expr = _py_decode_expr(left, marker)
    r_expr = _py_decode_expr(right, marker)
    res = f"print(({l_expr} + '{D}' + {r_expr}), end='')\n"
    assert res.count(D) == 1
    return res


SPECS = {
    'r481056': (
        'r4',
        'ColorForth-inspired concatenative stack language (: / # / \' / | / ", ?? IF/ELSE, WHILE/UNTIL, A/B regs) / CPython WASI',
        'https://github.com/phreda4/r4',
        emit_r4,
        [
            (
                '#x 3\n#y 4\n:cuad | a -- a^2\n  dup * ;\n:dist | -- d^2\n  x cuad y cuad + ;\n:\n  dist "%d" print cr ;\n',
                '25\n',
            ),
            (
                ':\n  5 ( 1? )( dup 2 mod 0? ( "E" print )( "O" print ) drop dup "%d" print 1- ) drop cr ;\n',
                'O5E4O3E2O1\n',
            ),
            (
                '#buf 72 105 0\n:\n  \'buf >a a@+ emit a@+ emit\n  10 3 >? ( "!" print ) drop cr ;\n',
                'Hi!\n',
            ),
            (
                emit_r4('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            '1 2 + ;',
            ': 1 + ;',
            ': "unterminated ;',
            ': unknownword ;',
        ],
    ),
    'snekky81056': (
        'snekky',
        'Imperative/functional bytecode-style language (let/mut, for..in ranges, when, closures, arrays/hashes, Sys.println) / CPython WASI',
        'https://github.com/snekkylang/snekky',
        emit_snekky,
        [
            (
                'for let i in 1..6 {\n'
                '    Sys.println(when {\n'
                '        i % 3 == 0 => "Fizz"\n'
                '        i % 2 == 0 => "Even"\n'
                '        else => i\n'
                '    });\n'
                '}\n',
                '1\nEven\nFizz\nEven\n5\n',
            ),
            (
                'let makeAdder = (x) => (y) => x + y;\n'
                'let add10 = makeAdder(10);\n'
                'mut acc = 0;\n'
                'for let v in [1, 2, 3, 4] { acc += add10(v); }\n'
                'Sys.println(acc);\n',
                '50\n',
            ),
            (
                'let cfg = {a: 7, b: 6};\n'
                'let prod = cfg.a * cfg.b;\n'
                'Sys.println(if prod == 42 { "ok" } else { "no" });\n',
                'ok\n',
            ),
        ],
        [
            'let x = 1; x = 2;',
            'Sys.println("unterminated);',
            'Sys.println(missing_var);',
        ],
    ),
    'melt81056': (
        'melting-lang',
        'Melt OOP scripting language (class/method/init/this, let, if/else, while, arrays, JSON/base64, print) / CPython WASI',
        'https://github.com/melting-language/melting-lang',
        emit_melt,
        [
            (
                'class BankAccount {\n'
                '    method init(holder, bal) { this.holder = holder; this.balance = bal; }\n'
                '    method deposit(amt) { this.balance = this.balance + amt; return this.balance; }\n'
                '    method withdraw(amt) { if (amt <= this.balance) { this.balance = this.balance - amt; } return this.balance; }\n'
                '    method getBalance() { return this.balance; }\n'
                '}\n'
                'let acc = BankAccount("Ada", 1000);\n'
                'acc.deposit(500);\n'
                'acc.withdraw(200);\n'
                'print acc.getBalance();\n',
                '1300\n',
            ),
            (
                'let arr = arrayCreate();\n'
                'let i = 0;\n'
                'while (i < 5) { arrayPush(arr, i * i); i = i + 1; }\n'
                'let sum = 0;\n'
                'let j = 0;\n'
                'while (j < arrayLength(arr)) { sum = sum + arrayGet(arr, j); j = j + 1; }\n'
                'print sum;\n',
                '30\n',
            ),
            (
                'let obj = jsonDecode(\'{"k":"melt"}\');\n'
                'let b = base64Encode(obj.k);\n'
                'print base64Decode(b);\n',
                'melt\n',
            ),
        ],
        [
            'let x = ;',
            'print "unterminated;',
            'print unknown_var;',
        ],
    ),
    'cplatypus81056': (
        'CPlatypus',
        'Platypus dynamically typed imperative language (#lang=default#, var, function..end, if/else..end, while..end, print) / CPython WASI',
        'https://github.com/PlatypusLanguage/CPlatypus',
        emit_cplatypus,
        [
            (
                '#lang=default#\n'
                'function fibonacci(n)\n'
                '    if (n <= 1)\n'
                '        return n\n'
                '    else\n'
                '        return fibonacci(n - 1) + fibonacci(n - 2)\n'
                '    end\n'
                'end\n'
                'print(fibonacci(7))\n',
                '13\n',
            ),
            (
                '#lang=default#\n'
                'var s = 0\n'
                'var i = 1\n'
                'while (i <= 10)\n'
                '    s = s + i\n'
                '    i = i + 1\n'
                'end\n'
                'print(s)\n',
                '55\n',
            ),
            (
                '#lang=default#\n'
                'print("CPlatypus:" + (6 * 7))\n',
                'CPlatypus:42\n',
            ),
        ],
        [
            'print("missing header")',
            '#lang=default#\nif (1) print(1)',
            '#lang=default#\nprint(missing)',
        ],
    ),
    'feint81056': (
        'feint',
        'FeInt indentation-sensitive expression/stack language (block ->, match/@, loop, :label:/jump, => closures, print) / CPython WASI',
        'https://github.com/feint-lang/feint',
        emit_feint,
        [
            (
                'raise = (x, p) => x ^ p\n'
                'val: Int = raise(2, 10)\n'
                'print($"2^10={val}")\n',
                '2^10=1024\n',
            ),
            (
                'r = match (1, 99) ->\n'
                '    (1, @) -> "matched"\n'
                '    *      -> "no"\n'
                'print(r)\n',
                'matched\n',
            ),
            (
                'check = (x) =>\n'
                '    if x ->\n'
                '        jump done\n'
                '    print("skip")\n'
                '    :done:\n'
                '    "ok"\n'
                'print(check(true))\n',
                'ok\n',
            ),
        ],
        [
            'if 1 -> print("nonbool")',
            ':top:\njump top',
            'print("unterminated)',
        ],
    ),
    'jex81056': (
        'JexCompiler',
        'Jex imperative/first-class-function language (var, fn, object(), if/else, while, return, println/int/fact) / CPython WASI',
        'https://github.com/Furetur/JexCompiler',
        emit_jex,
        [
            (
                'fn fib(n) {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'var p = println;\n'
                'p(fib(8));\n',
                '21\n',
            ),
            (
                'var a = object();\n'
                'a.val = 10;\n'
                'var b = object();\n'
                'b.val = 32;\n'
                'a.next = b;\n'
                'println(a.val + a.next.val);\n',
                '42\n',
            ),
            (
                'println("5!=" + fact(int("5")));\n',
                '5!=120\n',
            ),
        ],
        [
            'println(1)',
            'var x = 1; println(y);',
            'if (true) { println(1);',
        ],
    ),
    'cordy81056': (
        'Cordy',
        'Cordy semi-functional/procedural language (let, fn/->, . composition, partial ops, struct, if/for/while, print) / CPython WASI',
        'https://github.com/alcatrazEscapee/Cordy',
        emit_cordy,
        [
            (
                '"10,20,12" . split(",") . map(int) . sum . print\n',
                '42\n',
            ),
            (
                '[1, 2, 3] . map((+ 10)) . sum . print\n',
                '36\n',
            ),
            (
                'struct Pt(x, y)\n'
                'let p = Pt(3, 7)\n'
                'let ans = 0\n'
                'for i in range(1, 4) {\n'
                '    ans max= p["x"] * p["y"] + i\n'
                '}\n'
                'print(ans)\n',
                '24\n',
            ),
        ],
        [
            'let x = 1 / 0',
            'print("unterminated)',
            'print(unknown_id)',
        ],
    ),
    'dom81056': (
        'dom',
        'Dom minimal scripting language (let, fn, |> pipe, loop/break/continue, if/else, lists get/set/push/pop/len, print) / CPython WASI',
        'https://github.com/chompaa/dom',
        emit_dom,
        [
            (
                '["foo"] |> push("bar") |> print()\n',
                '["foo", "bar"]\n',
            ),
            (
                'let i = 0\n'
                'let total = 0\n'
                'loop {\n'
                '    i = i + 1\n'
                '    if i == 3 { continue }\n'
                '    if i > 6 { break }\n'
                '    total = total + i\n'
                '}\n'
                'print(total)\n',
                '18\n',
            ),
            (
                'fn mul_at(xs, idx, k) {\n'
                '    set(xs, idx, get(xs, idx) * k)\n'
                '    len(xs)\n'
                '}\n'
                'let arr = [2, 5, 9]\n'
                'let n = mul_at(arr, 1, 7)\n'
                'print(get(arr, 1) + n)\n',
                '38\n',
            ),
        ],
        [
            'let x = 1 / 0',
            'if true { print(1)',
            'print(missing_var)',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}
wrap = {k: fn for k, (_, _, _, fn, _, _) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81056a.py', k], tests, ref)
