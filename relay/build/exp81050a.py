D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


def _escape_c_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _escape_py_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append('\\x%02x' % o)
        else:
            out.append(c)
    return ''.join(out)


def _caie_str_expr(s):
    if '"' not in s:
        return '"' + s + '"'
    parts = []
    segs = s.split('"')
    for idx, seg in enumerate(segs):
        if seg:
            parts.append('"' + seg + '"')
        if idx < len(segs) - 1:
            parts.append('\'"\'')
    return ' & '.join(parts) if parts else '""'


def emit_caiecode(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('CAIE_Code wrapper requires trailing LF')
    lines = raw[:-1].split('\n')
    out_lines = []
    for line in lines:
        if D in line:
            left, right = line.split(D)
            l_segs = left.split('"')
            r_segs = right.split('"')
            parts = []
            for seg in l_segs[:-1]:
                if seg:
                    parts.append('"' + seg + '"')
                parts.append('\'"\'')
            parts.append('"' + l_segs[-1] + D + r_segs[0] + '"')
            for seg in r_segs[1:]:
                parts.append('\'"\'')
                if seg:
                    parts.append('"' + seg + '"')
            out_lines.append('OUTPUT ' + ' & '.join(parts) + '\n')
        else:
            out_lines.append('OUTPUT ' + _caie_str_expr(line) + '\n')
    return _make_source(raw, ''.join(out_lines), 'caiecode81050')


def emit_nozomi(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('nozomi wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    el = _escape_c_double(left).replace('#{', '\\#{')
    er = _escape_c_double(right).replace('#{', '\\#{')
    return _make_source(raw, 'print "' + el + D + er + '"\n', 'nozomi81050')


def emit_zpy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = "print('" + _escape_py_single(left) + D + _escape_py_single(right) + "', end='')\n"
    return _make_source(raw, prog, 'zpy81050')


def emit_urducompiler(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('URDU-CUSTOM-COMPILER wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'dikhao "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    return _make_source(raw, prog, 'urducompiler81050')


def emit_calhat(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = '<?calhat echo "' + _escape_c_double(left) + D + _escape_c_double(right) + '"; ?>\n'
    return _make_source(raw, prog, 'calhat81050')


def emit_ril(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('{', '\\{').replace('}', '\\}')
    er = _escape_c_double(right).replace('{', '\\{').replace('}', '\\}')
    prog = (
        'pub fn main() @Io::Console -> () {\n'
        '    Io::print("' + el + D + er + '")\n'
        '}\n'
    )
    return _make_source(raw, prog, 'ril81050')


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
    'caiecode81050': emit_caiecode,
    'nozomi81050': emit_nozomi,
    'zpy81050': emit_zpy,
    'urducompiler81050': emit_urducompiler,
    'calhat81050': emit_calhat,
    'ril81050': emit_ril,
}

SPECS = {
    'caiecode81050': (
        'CAIE_Code',
        'CAIE Pseudocode interpreter (DECLARE, CONSTANT, ARRAY, <-, IF/CASE/FOR/REPEAT/WHILE, PROCEDURE/FUNCTION, OUTPUT) / QuickJS WASI',
        'https://github.com/iewnfod/CAIE_Code',
        'qjs',
        ['--std', '--script', '/tools/exp81050a_caiecode81050.js'],
        [
            (
                'DECLARE arr : ARRAY[1:5] OF INTEGER\n'
                'DECLARE i : INTEGER\n'
                'DECLARE sum : INTEGER\n'
                'sum <- 0\n'
                'FOR i <- 1 TO 5\n'
                '    arr[i] <- i * i\n'
                '    sum <- sum + arr[i]\n'
                'NEXT i\n'
                'OUTPUT "sum=", sum\n',
                'sum=55\n',
            ),
            (
                'FUNCTION Fib(n : INTEGER) RETURNS INTEGER\n'
                '    IF n <= 1 THEN\n'
                '        RETURN n\n'
                '    ELSE\n'
                '        RETURN Fib(n - 1) + Fib(n - 2)\n'
                '    ENDIF\n'
                'ENDFUNCTION\n'
                'DECLARE k : INTEGER\n'
                'k <- 7\n'
                'CASE OF k\n'
                '    6 : OUTPUT "six";\n'
                '    7 : OUTPUT "fib7=", Fib(k);\n'
                '    OTHERWISE : OUTPUT "other";\n'
                'ENDCASE\n',
                'fib7=13\n',
            ),
            (
                'PROCEDURE Swap(BYREF a : INTEGER, BYREF b : INTEGER)\n'
                '    DECLARE t : INTEGER\n'
                '    t <- a\n'
                '    a <- b\n'
                '    b <- t\n'
                'ENDPROCEDURE\n'
                'DECLARE x : INTEGER\n'
                'DECLARE y : INTEGER\n'
                'x <- 12\n'
                'y <- 99\n'
                'CALL Swap(x, y)\n'
                'OUTPUT MID("ABCDEFGH", 2, 3) & ":" & STRING(x) & "," & STRING(y)\n',
                'BCD:99,12\n',
            ),
            (
                emit_caiecode('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'OUTPUT undeclared_var\n',
            'DECLARE x : INTEGER\nx <- 10 DIV 0\n',
            'IF 1 = 1 THEN\nOUTPUT "missing endif"\n',
        ],
    ),
    'nozomi81050': (
        'nozomi',
        'Nozomi systems language (struct, impl, let/mut, for, match, Option/Result, Vector/Map, #{...} interpolation, print) / QuickJS WASI',
        'https://github.com/nozomi-lang/nozomi',
        'qjs',
        ['--std', '--script', '/tools/exp81050a_nozomi81050.js'],
        [
            (
                'struct Board\n'
                '  trains: Vector<String>\n'
                '  log: Vector<String>\n\n'
                'impl Board\n'
                '  let note &mut self (text: String) =\n'
                '    self.log.push text\n\n'
                '  let announce &mut self =\n'
                '    for train in self.trains\n'
                '      self.note "#{train} is here"\n\n'
                'let main =\n'
                '  let mut b = Board { trains: ["Nozomi", "Hikari"], log: Vector.new }\n'
                '  b.announce\n'
                '  for entry in b.log\n'
                '    print entry\n',
                'Nozomi is here\nHikari is here\n',
            ),
            (
                'let classify (n: i64) : i64 =\n'
                '  match n\n'
                '    0 => 100\n'
                '    _ => if n > 5 then n * 2 else n +% 10\n\n'
                'let main =\n'
                '  let mut counts: Map<String, u32> = Map.new\n'
                '  for w in "Go Nozomi go".lower.words\n'
                '    counts[w] += 1\n'
                '  let a = classify 0\n'
                '  let b = classify 7\n'
                '  let c = classify 3\n'
                '  print "#{a}:#{b}:#{c}:#{counts[\'go\'] == 0 || counts.len == 2}"\n',
                '100:14:13:true\n',
            ),
            (
                'let safe_div (a: i64) (b: i64) : Result<i64, String> =\n'
                '  if b == 0 then Err "zero" else Ok (a / b)\n\n'
                'let main =\n'
                '  let xs = [10, 20, 30]\n'
                '  let x = try (safe_div 84 2)\n'
                '  if let Some v = xs.get 1 then\n'
                '    print "#{x + v}"\n'
                '  else\n'
                '    print "none"\n',
                '62\n',
            ),
            (
                emit_nozomi('a"b\\c\n#{x}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n#{x}\nZ\n',
            ),
        ],
        [
            'let main =\n  print missing_ident\n',
            'let main =\n  let x = 1 / 0\n',
            'let main =\n  if true then print 1\n  else\n',
        ],
    ),
    'zpy81050': (
        'zpy',
        'Zpy multi-language pipeline shell (| pipes, z value flow, j <js>, [for] Chain Pool, ~import, zpy scripts) / CPython WASI',
        'https://github.com/albertaleksieiev/zpy',
        'python',
        ['-B', '/tools/exp81050a_zpy81050.py'],
        [
            (
                'j [1, 2, 3, 4].map((e) => `js ${e}`) | ["py:" + x for x in z] | ",".join(z)\n',
                'py:js 1,py:js 2,py:js 3,py:js 4\n',
            ),
            (
                '[[1, 2], [3, 4]] |[for] [for] z ** 2 | j z.map((r) => r.reduce((a, b) => a + b, 0)).join(":")\n',
                '5:25\n',
            ),
            (
                '~import math\n'
                'def cube(a):\n'
                '    return a * a * a\n'
                '3 | cube | z + int(math.sqrt(16))\n'
                'zpy.add_new_script("dbl", "z * 2")\n'
                'zpy.eval("dbl", 21)\n',
                '31\n42\n',
            ),
            (
                emit_zpy('a\'b\\c\n|pipe|\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a\'b\\c\n|pipe|\nZ\n',
            ),
        ],
        [
            'undefined_zpy_symbol + 1\n',
            'j [1, 2].map((x) => unknown_js_fn(x))\n',
            '"unterminated string\n',
        ],
    ),
    'urducompiler81050': (
        'URDU-CUSTOM-COMPILER',
        'Roman Urdu custom language (rakho, dikhao, agar/warna, jabtak, khatam, functionbnao, wapisbejo, arrays) / QuickJS WASI',
        'https://github.com/H0NEYP0T-466/URDU-CUSTOM-COMPILER',
        'qjs',
        ['--std', '--script', '/tools/exp81050a_urducompiler81050.js'],
        [
            (
                'rakho x = 10\n'
                'agar x > 5\n'
                '    rakho inner = 99\n'
                '    dikhao inner\n'
                'warna\n'
                '    dikhao 0\n'
                'khatam\n'
                'dikhao x\n',
                '99\n10\n',
            ),
            (
                'functionbnao sum_list(arr, size)\n'
                '    rakho total = 0\n'
                '    rakho i = 0\n'
                '    jabtak i < size\n'
                '        rakho total = total + arr[i]\n'
                '        rakho i = i + 1\n'
                '    khatam\n'
                '    wapisbejo total\n'
                'khatam\n'
                'rakho mylist = [1, 2, 3, 4, 5]\n'
                'rakho mylist[2] = 30\n'
                'dikhao sum_list(mylist, 5)\n',
                '42\n',
            ),
            (
                'rakho a = sahi\n'
                'rakho b = ghalat\n'
                'agar a aur !b\n'
                '    dikhao "ok"\n'
                'warna\n'
                '    dikhao "no"\n'
                'khatam\n',
                'ok\n',
            ),
            (
                emit_urducompiler('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'dikhao undeclared_name\n',
            'rakho x = 10 / 0\n',
            'agar sahi\n    dikhao 1\n',
        ],
    ),
    'calhat81050': (
        'calhat',
        'Calhat PHP-inspired scripting language (<?calhat ... ?>, let, def, loop, if/else, echo) / QuickJS WASI',
        'https://github.com/Somespi/calhat',
        'qjs',
        ['--std', '--script', '/tools/exp81050a_calhat81050.js'],
        [
            (
                '<?calhat\n'
                'let total = 0;\n'
                'let i = 1;\n'
                'loop i <= 5 {\n'
                '    total = total + i * i;\n'
                '    i = i + 1;\n'
                '}\n'
                'echo "sum=" + total + "\\n";\n'
                '?>\n',
                'sum=55\n',
            ),
            (
                '<?calhat\n'
                'def fact(n) {\n'
                '    if n <= 1 {\n'
                '        return 1;\n'
                '    }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'echo "5!=" + fact(5) + "\\n";\n'
                '?>\n',
                '5!=120\n',
            ),
            (
                '<?calhat\n'
                'let x = 80;\n'
                'let y = 20;\n'
                'def step() {\n'
                '    x = x * 1.5;\n'
                '    y = y * 0.5;\n'
                '}\n'
                'step();\n'
                'echo x + ":" + y;\n'
                '?>\n',
                '120:10',
            ),
            (
                emit_calhat('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'echo "missing <?calhat";\n',
            '<?calhat echo unknown_var; ?>\n',
            '<?calhat let x = 5 / 0; ?>\n',
        ],
    ),
    'ril81050': (
        'Ril',
        'Ril statically-typed language (type, fn, derive, eff/with, defer, recur, match, @Io::Console) / QuickJS WASI',
        'https://github.com/wooloo26/Ril',
        'qjs',
        ['--std', '--script', '/tools/exp81050a_ril81050.js'],
        [
            (
                'type Counter = .{ var n: int }\n'
                'fn fresh(n: int) -> new Counter { Counter.{ var n } }\n'
                'pub fn main() @Io::Console -> () {\n'
                '    let frozen = fresh(10)\n'
                '    let next = frozen |> derive(draft) { draft.n += 5 }\n'
                '    Io::println("{frozen.n}:{next.n}")\n'
                '}\n',
                '10:15\n',
            ),
            (
                'eff Clock { fn now_ms() -> int }\n'
                'eff Audit { fn log(msg: str) -> () }\n'
                'fn charge(amount: int) @Clock @Audit -> int {\n'
                '    let ts = Clock::now_ms()\n'
                '    Audit::log("ts={ts} amount={amount}")\n'
                '    amount\n'
                '}\n'
                'pub fn main() @Io::Console -> () {\n'
                '    let mut logs: []str = []\n'
                '    let paid = {\n'
                '        with {\n'
                '            Clock::now_ms = \\-> 1700,\n'
                '            Audit::log = \\msg -> Array::push(mut logs, msg)\n'
                '        } {\n'
                '            charge(50)\n'
                '        }\n'
                '    }\n'
                '    Io::println("{paid}:{logs[0]}")\n'
                '}\n',
                '50:ts=1700 amount=50\n',
            ),
            (
                'pub fn sum_prefix(xs: []int, n: int) -> int {\n'
                '    recur 0..n as i, 0 as acc {\n'
                '        recur(i + 1, acc + xs[i])\n'
                '    } else {\n'
                '        acc\n'
                '    }\n'
                '}\n'
                'pub fn main() @Io::Console -> () {\n'
                '    let mut out = 0\n'
                '    {\n'
                '        defer Io::println("done:{out}")\n'
                '        out = sum_prefix([3, 5, 7, 9], 3)\n'
                '    }\n'
                '}\n',
                'done:15\n',
            ),
            (
                emit_ril('a"b\\c\n{not_interp}\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\n{not_interp}\nZ\n',
            ),
        ],
        [
            'pub fn main() -> () { Io::println("missing @Io::Console effect") }\n',
            'pub fn main() @Io::Console -> () { let x = 1 / 0 }\n',
            'fn not_main() -> int { 1 }\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
