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


def _esc_cstyle(s, use_unicode_ctrl=False):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\t':
            out.append('\\t')
        elif ch == '\r' and not use_unicode_ctrl:
            out.append('\\r')
        elif o < 32 or o >= 127:
            out.append(f'\\u{{{o:x}}}' if use_unicode_ctrl else f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def emit_song(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Song out() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = f'out("{_esc_cstyle(left)}{D}{_esc_cstyle(right)}")\n'
    return _make_source(raw, body, 'song84042')


def emit_vivid(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'init() {{\n    console.write("{_esc_cstyle(left)}{D}{_esc_cstyle(right)}")\n}}\n'
    return _make_source(raw, body, 'vivid84042')


def emit_respecc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('respecc print() wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    body = (
        'Hello!\n'
        f'Do me a favor and run print with ("{_esc_cstyle(left, use_unicode_ctrl=True)}{D}'
        f'{_esc_cstyle(right, use_unicode_ctrl=True)}").\n'
        'Bye Bye!\n'
    )
    return _make_source(raw, body, 'respecc84042')


def emit_phelt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'print("{_esc_cstyle(left)}{D}{_esc_cstyle(right)}");\n'
    return _make_source(raw, body, 'phelt84042')


def emit_wis(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    body = f'use "std.wis"\n"{_esc_cstyle(left)}{D}{_esc_cstyle(right)}" puts\n'
    return _make_source(raw, body, 'wis84042')


def _encode_half(s, marker, has_marker, ctrl):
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


def _wrap_expr_js(s, marker, has_marker, ctrl):
    enc = _encode_half(s, marker, has_marker, ctrl)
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


def _wrap_expr_py(s, marker, has_marker, ctrl):
    enc = _encode_half(s, marker, has_marker, ctrl)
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
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})
    lexpr = _wrap_expr_js(left, marker, has_marker, ctrl)
    rexpr = _wrap_expr_js(right, marker, has_marker, ctrl)
    res = f"std.out.puts(({lexpr}) + '{D}' + ({rexpr}));\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    has_marker = marker in left or marker in right
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})
    lexpr = _wrap_expr_py(left, marker, has_marker, ctrl)
    rexpr = _wrap_expr_py(right, marker, has_marker, ctrl)
    res = f"print(({lexpr}) + '{D}' + ({rexpr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'song84042': emit_song,
    'vivid84042': emit_vivid,
    'respecc84042': emit_respecc,
    'phelt84042': emit_phelt,
    'wis84042': emit_wis,
}

# --- Song controls ---
_SONG_FIB = (
    "0.fib = 0\n"
    "1.fib = 1\n"
    "n.fib = (n-2).fib + (n-1).fib\n"
    "out(7.fib, 15 Div 4, 15 Mod 4, -3.9.truncate)\n"
)

_SONG_PAT = (
    "[].moreThan(_) = []\n"
    "[x|xs].moreThan(n) When x > n = [x|xs.moreThan(n)]\n"
    "[_|xs].moreThan(n) = xs.moreThan(n)\n"
    "list.startsWith?([]) = Yes\n"
    "[x|xs].startsWith?([x|ps]) = xs.startsWith?(ps)\n"
    "_.startsWith?(_) = No\n"
    "out(\"hello\".startsWith?(\"he\"), [3, 8, 2, 6].moreThan(4))\n"
)

_SONG_LAMBDA = (
    "[[], []].zip = []\n"
    "[[x|xs], [y|ys]].zip = [[x, y]] + [xs, ys].zip\n"
    "[].reverse = []\n"
    "[x|xs].reverse = xs.reverse + [x]\n"
    "x.apply(f) = f(x)\n"
    "Do\n"
    "  y = 6\n"
    "  res = Do k = y + 1, k.apply(|a| a*2) End\n"
    "  out([[1, 2], ['a', 'b']].zip, [1, 2, 3].reverse, res)\n"
    "End\n"
)

# --- vivid-2 controls ---
_VIVID_LOOP = (
    "init() {\n"
    "    sum = 0\n"
    "    loop (i = 0, i < 6, i++) {\n"
    "        if i == 3 {\n"
    "            continue\n"
    "        }\n"
    "        sum += i\n"
    "    }\n"
    "    tag = when(sum) {\n"
    "        < 10 => 'low',\n"
    "        12 => 'exact',\n"
    "        else => 'high'\n"
    "    }\n"
    "    bits = ((3 <| 2) & 10) | 1\n"
    "    console.write_line(tag)\n"
    "    console.write_line(bits)\n"
    "}\n"
)

_VIVID_OOP = (
    "Animal {\n"
    "    sound: u8*\n"
    "    init(s: u8*) {\n"
    "        this.sound = s\n"
    "    }\n"
    "    open speak() {\n"
    "        console.write_line(this.sound)\n"
    "    }\n"
    "}\n"
    "Animal Cat {\n"
    "    init() {\n"
    "        this.sound = 'Meow!'\n"
    "    }\n"
    "    override speak() {\n"
    "        console.write_line(this.sound)\n"
    "    }\n"
    "}\n"
    "plain Format {\n"
    "    private data: u8\n"
    "    bits => data |> 1\n"
    "    init(b: u8) {\n"
    "        this.data = b <| 1\n"
    "    }\n"
    "}\n"
    "init() {\n"
    "    a = Cat()\n"
    "    if a is Cat c {\n"
    "        c.speak()\n"
    "    }\n"
    "    f = Format(32)\n"
    "    console.write_line(f.bits)\n"
    "}\n"
)

_VIVID_DEINIT = (
    "apply(x: i64, fn: (i64) -> i64): i64 {\n"
    "    deinit { console.write('!done\n') }\n"
    "    return fn(x)\n"
    "}\n"
    "init() {\n"
    "    total = 0\n"
    "    loop k in 1..5 {\n"
    "        total += k\n"
    "    }\n"
    "    v = apply(total, (n: i64) -> n * 3)\n"
    "    console.write_line(v)\n"
    "    console.write_line(sizeof(u32))\n"
    "    console.write_line(nameof(u32))\n"
    "}\n"
)

# --- respecc controls ---
_RESPECC_POLITE = (
    "Salutations!\n"
    "Favor Fibonacci(n: Number) could you...\n"
    "  Excuse me, if n is less than or equal to 1, could you...\n"
    "    Kindly return n.\n"
    "  Thank You.\n"
    "  Kindly return the result of running Fibonacci with (n minus 1) plus the result of running Fibonacci with (n minus 2).\n"
    "Thank You.\n"
    "Please declare ans as a Number as the result of running Fibonacci with (7).\n"
    "Do me a favor and run print with (ans, respecc_score()).\n"
    "Farewell!\n"
)

_RESPECC_GCD = (
    "Hey!\n"
    "Favor GCD(a: Number, b: Number) could you...\n"
    "  Excuse me, while b is greater than 0, could you...\n"
    "    Please declare tmp as a Number as b.\n"
    "    Please populate b with a modded with b.\n"
    "    Please populate a with tmp.\n"
    "  Thank You.\n"
    "  Kindly return a.\n"
    "Thank You.\n"
    "Do me a favor and run print with (the result of running GCD with (84, 30)).\n"
    "Bye Bye!\n"
)

_RESPECC_MIXED = (
    "Hello!\n"
    "gimme acc = 0\n"
    "gimme sq = (x) -> x * x\n"
    "for (gimme i = 1; i <= 4; i++) {\n"
    "  acc = acc + sq(i)\n"
    "}\n"
    "gimme parity = acc % 2 == 0 ? \"Even\" : \"Odd\"\n"
    "gimme info = {\"sum\": acc, \"tag\": parity}\n"
    "print(info[\"sum\"], info[\"tag\"])\n"
    "Godspeed!\n"
)

# --- Phelt controls ---
_PHELT_OOP = (
    "class Vec {\n"
    "    let kind = \"vec\";\n"
    "    init(x, y) { this.x = x; this.y = y; }\n"
    "    __add(o) Vec(this.x + o.x, this.y + o.y);\n"
    "    __str() sprint(\"({}, {})\", this.x, this.y);\n"
    "}\n"
    "class Vec3 < Vec {\n"
    "    init(x, y, z) { super.init(x, y); this.z = z; }\n"
    "    __str() sprint(\"{}({}, {}, {})\", this.kind, this.x, this.y, this.z);\n"
    "}\n"
    "let v = Vec(2, 3) + Vec(5, 7);\n"
    "let v3 = Vec3(1, 2, 3);\n"
    "println(\"{} | {} | {}\", v, v3, 0 == false);\n"
)

_PHELT_CLOSURES = (
    "fun makeCounter(start) {\n"
    "    let n = start;\n"
    "    return fun() { n += 1; return n; };\n"
    "}\n"
    "fun mul(a, b) a * b;\n"
    "let c = makeCounter(10);\n"
    "let x, y = c(), c();\n"
    "let tag = \"\";\n"
    "switch (mul(x, 2)) {\n"
    "    case 22: tag = \"twenty-two\";\n"
    "    default: tag = \"other\";\n"
    "}\n"
    "println(\"{} {} {}\", x, y, tag);\n"
)

_PHELT_STDLIB = (
    "let arr = module(\"array\");\n"
    "let str = module(\"string\");\n"
    "let js = module(\"json\");\n"
    "let xs = [1, 2] + [3, 4, 5];\n"
    "let ys = arr.map(xs[1..-1], fun(n) n * n);\n"
    "let tbl = { a: 1 } + { b: 2 };\n"
    "let i = 0;\n"
    "do { i += 1; } while (i < 3);\n"
    "println(\"{} {} {} {}\", js.encode(ys), str.upper(\"ok\"), tbl.b, i);\n"
)

# --- wis controls ---
_WIS_BIND_IF = (
    "use \"std.wis\"\n"
    "bind print-sum + put end\n"
    "34 35 print-sum\n"
    "34 35 + 69 == if\n"
    "  100 put\n"
    "else\n"
    "  0 put\n"
    "end\n"
)

_WIS_WHILE_STACK = (
    "1 while copy 4 <= do\n"
    "  copy put\n"
    "  1 +\n"
    "end drop\n"
    "10 20 30 rot put put put\n"
)

_WIS_MEM_SYSCALL = (
    "65 mem !8\n"
    "66 mem 1 + !8\n"
    "0 mem 2 + !8\n"
    "mem strlen put\n"
    "mem @8 mem 1 + @8 + put\n"
    "\"hi\\n\" 1 1 syscall3 drop\n"
    "0 60 syscall1\n"
)

SPECS = {
    'song84042': (
        'Song',
        'Terse functional pattern-matching esolang with Do/End scopes and lambdas / CPython WASI',
        'https://github.com/dcutting/Song',
        [
            (_SONG_FIB, '13 3 3 -3\n'),
            (_SONG_PAT, 'Yes [8, 6]\n'),
            (_SONG_LAMBDA, "[[1, 'a'], [2, 'b']] [3, 2, 1] 14\n"),
            (
                emit_song('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            "0.fib = 0\nout(2.fib)\n",
            "out(4.0 Eq 4.0)\n",
            "out(5.0 Div 2)\n",
            "out(\"unterminated\n",
        ],
    ),
    'vivid84042': (
        'vivid-2',
        'Self-hosted imperative/OOP language with when-blocks, ranges, lambdas, and deinit / CPython WASI',
        'https://github.com/lehtojo/vivid-2',
        [
            (_VIVID_LOOP, 'exact\n9\n'),
            (_VIVID_OOP, 'Meow!\n32\n'),
            (_VIVID_DEINIT, '!done\n30\n4\nu32\n'),
            (
                emit_vivid('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            "main() { console.write_line('no init') }\n",
            "init() { console.write_line(missing_var) }\n",
            "init() { x = 1 / 0 }\n",
            "init() { console.write_line('unterminated) }\n",
        ],
    ),
    'respecc84042': (
        'respecc',
        'Dual polite/rude etiquette language with politeness score and Ohm grammar / CPython WASI',
        'https://github.com/jmaiocco/respecc',
        [
            (_RESPECC_POLITE, '13 125\n'),
            (_RESPECC_GCD, '6\n'),
            (_RESPECC_MIXED, '30 Even\n'),
            (
                emit_respecc('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            "Hello!\nDo me a favor and run print with (undeclared).\nBye Bye!\n",
            "gimme x = 1\ngimme x = 2\n",
            "break\n",
            "return 5\n",
        ],
    ),
    'phelt84042': (
        'Phelt',
        'Extended Lox-derived scripting language with classes, dunders, modules, and slices / CPython WASI',
        'https://github.com/benphelps/Phelt',
        [
            (_PHELT_OOP, '(7, 10) | vec(1, 2, 3) | false\n'),
            (_PHELT_CLOSURES, '11 12 twenty-two\n'),
            (_PHELT_STDLIB, '[4, 9, 16] OK 2 3\n'),
            (
                emit_phelt('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            "let a, b = 1, 2, 3;\n",
            "println(unknown_var);\n",
            "let x = 10 / 0;\n",
            "print(\"unterminated);\n",
        ],
    ),
    'wis84042': (
        'wis',
        'Forth/Porth-inspired concatenative stack language with bind macros, mem, and syscalls / CPython WASI',
        'https://github.com/jus1d/wis',
        [
            (_WIS_BIND_IF, '69\n100\n'),
            (_WIS_WHILE_STACK, '1\n2\n3\n4\n20\n10\n30\n'),
            (_WIS_MEM_SYSCALL, '2\n131\nhi\n'),
            (
                emit_wis('a"b\\c\nd\t__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\tZ\n',
            ),
        ],
        [
            "+\n",
            "unknown_word\n",
            "1 if 42 put\n",
            "\"unterminated puts\n",
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp84042a.py', k], tests, ref)
