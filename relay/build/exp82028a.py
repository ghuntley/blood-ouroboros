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


def _esc_c_double(s, esc_dollar=False):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif esc_dollar and c == '$':
            out.append('\\$')
        elif c == '\n':
            out.append('\\n')
        elif c == '\r':
            out.append('\\r')
        elif c == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def _esc_rust_fmt(s):
    return _esc_c_double(s).replace('{', '{{').replace('}', '}}')


def emit_cereal(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Cereal print() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'common bowl TableRelay {\n'
        '    important {\n'
        '        common ingredient main(args: _String[]) => _void {\n'
        f'            print("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
        '        }\n'
        '    }\n'
        '}\n'
    )
    return _make_source(raw, prog, 'cereal82028')


def emit_nihon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'kansuu shu() {\n'
        f'    shutsuryoku!("{_esc_rust_fmt(left)}{D}{_esc_rust_fmt(right)}");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'nihon82028')


def emit_ysharp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('YSharp PRINT() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'PRINT("{_esc_c_double(left)}{D}{_esc_c_double(right)}")\n'
    return _make_source(raw, prog, 'ysharp82028')


def emit_rustmini(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'fn main() {\n'
        f'    print!("{_esc_rust_fmt(left)}{D}{_esc_rust_fmt(right)}");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'rustmini82028')


def emit_pura(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Pura print appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'main : Unit\n'
        'let main = {\n'
        f'  print "{_esc_c_double(left)}{D}{_esc_c_double(right)}";\n'
        '} REQUIRES ConsoleWrite\n'
    )
    return _make_source(raw, prog, 'pura82028')


def emit_luffy(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Luffy gum() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'gum("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
    return _make_source(raw, prog, 'luffy82028')


def _ibraces_emit_literal_side(s):
    out = []
    buf = []
    for ch in s:
        if ch == '"':
            if buf:
                out.append(f'0i"{"".join(buf)}";(:?{{,)}}$')
                buf.clear()
            out.append('34,')
        elif ch == '\0':
            if buf:
                out.append(f'0i"{"".join(buf)}";(:?{{,)}}$')
                buf.clear()
            out.append('0,')
        else:
            buf.append(ch)
    if buf:
        out.append(f'0i"{"".join(buf)}";(:?{{,)}}$')
    return ''.join(out)


def emit_ibraces(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        _ibraces_emit_literal_side(left)
        + f'0i"{D}";(:?{{,)}}$'
        + _ibraces_emit_literal_side(right)
    )
    return _make_source(raw, prog, 'ibraces82028')


def emit_chinoscript(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ChinoScript puts() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'puts("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
    return _make_source(raw, prog, 'chinoscript82028')


def emit_mathfp(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('MathFP println() appends trailing LF')
    left, right = raw[:-1].split(D)
    prog = f'println("{_esc_c_double(left)}{D}{_esc_c_double(right)}");\n'
    return _make_source(raw, prog, 'mathfp82028')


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
    'cereal82028': emit_cereal,
    'nihon82028': emit_nihon,
    'ysharp82028': emit_ysharp,
    'rustmini82028': emit_rustmini,
    'pura82028': emit_pura,
    'luffy82028': emit_luffy,
    'ibraces82028': emit_ibraces,
    'chinoscript82028': emit_chinoscript,
    'mathfp82028': emit_mathfp,
}


# ---------------------------------------------------------------------------
# Language Specifications (Tests, Negative Controls, Labels, Refs)
# ---------------------------------------------------------------------------

SPECS = {
    'cereal82028': (
        'Cereal',
        'Java-compiling OOP esolang (common bowl, important, post, ingredient, add, <<, print) / CPython WASI',
        'https://github.com/Schrotty/Cereal',
        'python',
        ['-B', '/tools/exp82028a.py', 'cereal82028'],
        [
            (
                'common bowl myFirstCereal {\n'
                '    important {\n'
                '        /* NAME OF THE CEREAL */\n'
                '        _String myName << "Herman";\n'
                '        <!--\n'
                '        public static void mainer() {}\n'
                '        --!>\n'
                '        common ingredient main(args: _String[]) => _void {\n'
                '            print(test());\n'
                '        }\n'
                '        delicious ingredient test() => _String {\n'
                '            add mySecondCereal("I love cookies!");\n'
                '            return "mySecondCereal:" + myName;\n'
                '        }\n'
                '        post {\n'
                '            delicious ingredient postMessage() {\n'
                '                print("I\'m done!");\n'
                '            }\n'
                '        }\n'
                '    }\n'
                '}\n'
                'bowl mySecondCereal {\n'
                '    common ingredient mySecondCereal(str: _String) {\n'
                '        print("ctor:" + str);\n'
                '    }\n'
                '}\n',
                'ctor:I love cookies!\nmySecondCereal:Herman\n',
            ),
            (
                'common bowl MathBowl {\n'
                '    important {\n'
                '        delicious ingredient fact(n: _int) => _int {\n'
                '            if (n <= 1) {\n'
                '                return 1;\n'
                '            }\n'
                '            return n * fact(n - 1);\n'
                '        }\n'
                '        common ingredient main(args: _String[]) => _void {\n'
                '            _int acc << 0;\n'
                '            _int i << 1;\n'
                '            while (i <= 5) {\n'
                '                acc << acc + fact(i);\n'
                '                i << i + 1;\n'
                '            }\n'
                '            print(acc);\n'
                '        }\n'
                '    }\n'
                '}\n',
                '153\n',
            ),
            (
                'bowl Counter {\n'
                '    _int v << 0;\n'
                '    common ingredient Counter(start: _int) {\n'
                '        v << start;\n'
                '    }\n'
                '    common ingredient inc(d: _int) => _int {\n'
                '        v << v + d;\n'
                '        return v;\n'
                '    }\n'
                '}\n'
                'common bowl App {\n'
                '    important {\n'
                '        common ingredient main(args: _String[]) => _void {\n'
                '            _Counter c << add Counter(10);\n'
                '            print(c.inc(5));\n'
                '            print(c.inc(7));\n'
                '        }\n'
                '    }\n'
                '}\n',
                '15\n22\n',
            ),
            (
                emit_cereal('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'common bowl NoMain { important { _int x << 1; } }\n',
            'common bowl Bad { important { common ingredient main(args: _String[]) => _void { print(missing()); } } }\n',
            'bowl Broken {\n',
        ],
    ),
    'nihon82028': (
        'nihon',
        'Rust-inspired Japanese/romaji systems language (kouzoutai, rekkyogata, jissou, shougou, moshi, shutsuryoku!) / CPython WASI',
        'https://github.com/p-r-p-e-p/nihon',
        'python',
        ['-B', '/tools/exp82028a.py', 'nihon82028'],
        [
            (
                'kouzoutai ten {\n'
                '    x: sei32,\n'
                '    y: sei32,\n'
                '}\n'
                'jissou ten {\n'
                '    koukai kansuu genten() -> ten {\n'
                '        ten { x: 0, y: 0 }\n'
                '    }\n'
                '}\n'
                'kansuu shu() {\n'
                '    sokubaku p = ten::genten();\n'
                '    moshi p.x == 0 {\n'
                '        hyouji!("genten desu");\n'
                '    }\n'
                '}\n',
                'genten desu\n',
            ),
            (
                'rekkyogata katachi {\n'
                '    en(jitsu64),\n'
                '    shikaku(jitsu64, jitsu64),\n'
                '    nashi,\n'
                '}\n'
                'jissou katachi {\n'
                '    kansuu menseki(jibun) -> jitsu64 {\n'
                '        shougou jibun {\n'
                '            katachi::en(r) => r * r * 3.0,\n'
                '            katachi::shikaku(w, h) => w * h,\n'
                '            katachi::nashi => 0.0,\n'
                '        }\n'
                '    }\n'
                '}\n'
                'kansuu shu() {\n'
                '    sokubaku f = katachi::shikaku(2.0, 3.0);\n'
                '    hyouji!("{}: {}", f, f.menseki());\n'
                '}\n',
                'shikaku(2, 3): 6\n',
            ),
            (
                'kansuu shu() {\n'
                '    sokubaku kahen sum: sei64 = 0;\n'
                '    kaku i naka 1..=4 {\n'
                '        sum += i * i;\n'
                '    }\n'
                '    sokubaku r = &kahen sum;\n'
                '    *r = *r + 12;\n'
                '    shutsuryoku!("sum={}", sum);\n'
                '}\n',
                'sum=42',
            ),
            (
                emit_nihon('a{b}"c\\d\n__INSERT_TABLE__\ne\n').replace(D, 'Z'),
                'a{b}"c\\d\nZ\ne\n',
            ),
        ],
        [
            'kansuu shu() {\n    sokubaku x = 1;\n    x = 2;\n}\n',
            'rekkyogata E { A, B }\nkansuu shu() {\n    sokubaku e = E::A;\n    shougou e { E::A => 1 }\n}\n',
            'kansuu helper() { hyouji!("no shu"); }\n',
        ],
    ),
    'ysharp82028': (
        'YSharp',
        'Lightweight .NET-hosted scripting language (FUN...END, VAR, PRINT, IF/ELIF/ELSE, WHILE/FOR, lists) / CPython WASI',
        'https://github.com/xXrederXx/YSharp',
        'python',
        ['-B', '/tools/exp82028a.py', 'ysharp82028'],
        [
            (
                'FUN greet(name)\n'
                '    PRINT("Hello, " + name)\n'
                'END\n'
                'greet("World")\n',
                'Hello, World\n',
            ),
            (
                'FUN fib(n)\n'
                '    IF n <= 1 THEN\n'
                '        RETURN n\n'
                '    END\n'
                '    RETURN fib(n - 1) + fib(n - 2)\n'
                'END\n'
                'VAR x = 5\n'
                'PRINT(x + fib(6))\n',
                '13\n',
            ),
            (
                'VAR xs = [2, 4, 6]\n'
                'APPEND(xs, 8)\n'
                'VAR acc = 0\n'
                'FOR v IN xs\n'
                '    IF v > 3\n'
                '        acc = acc + v\n'
                '    END\n'
                'END\n'
                'PRINT(acc)\n',
                '18\n',
            ),
            (
                emit_ysharp('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'FUN broken()\n    PRINT("missing end")\n',
            'PRINT(undefined_var)\n',
            'PRINT(1 / 0)\n',
        ],
    ),
    'rustmini82028': (
        'rust-mini',
        'Rust-inspired .rmini scripting language with move/borrow checker (fn main, let mut, struct, enum, match, vec!, &mut, print!) / CPython WASI',
        'https://github.com/RubyPaws39/rust-mini',
        'python',
        ['-B', '/tools/exp82028a.py', 'rustmini82028'],
        [
            (
                'fn damage(value: &mut i64) {\n'
                '    *value = *value - 1;\n'
                '}\n'
                'fn main() {\n'
                '    let mut hp: i64 = 10;\n'
                '    damage(&mut hp);\n'
                '    println!("hp {}", hp);\n'
                '}\n',
                'hp 9\n',
            ),
            (
                'struct Pair { a: i64, b: i64 }\n'
                'fn sum_pair(p: Pair) -> i64 { p.a + p.b }\n'
                'fn main() {\n'
                '    let mut xs = vec![10, 20];\n'
                '    xs.push(12);\n'
                '    let mut total = 0;\n'
                '    for x in xs {\n'
                '        total += x;\n'
                '    }\n'
                '    let p = Pair { a: total, b: 8 };\n'
                '    let opt = Some(sum_pair(p));\n'
                '    let res = match opt {\n'
                '        Some(v) => v,\n'
                '        None => 0,\n'
                '    };\n'
                '    print!("res={}", res);\n'
                '}\n',
                'res=50',
            ),
            (
                'fn main() {\n'
                '    let pair = (6, 7);\n'
                '    let (a, b) = pair;\n'
                '    let s = "  hello  ".trim().to_uppercase();\n'
                '    println!("{}:{}", s, a * b);\n'
                '}\n',
                'HELLO:42\n',
            ),
            (
                emit_rustmini('a{b}"c\\d\n__INSERT_TABLE__\ne\n').replace(D, 'Z'),
                'a{b}"c\\d\nZ\ne\n',
            ),
        ],
        [
            'fn main() {\n    let name: String = "Ruby";\n    let other = name;\n    print(name);\n}\n',
            'fn main() {\n    let x: i64 = 5;\n    let r = &mut x;\n}\n',
            'fn not_main() { println!("hi"); }\n',
        ],
    ),
    'pura82028': (
        'pura-compiler',
        'Statically-typed effectful functional UI language (Int/String/Bool/Unit/->, let...=>, REQUIRES ConsoleWrite, print) / CPython WASI',
        'https://github.com/Axarva/pura-compiler',
        'python',
        ['-B', '/tools/exp82028a.py', 'pura82028'],
        [
            (
                'makeString : Int -> String -> String\n'
                'drawRow : Int -> Int -> Unit\n'
                'main : Unit\n'
                'let makeString = n => ch =>\n'
                '  if n <= 0 then "" else ch ++ (makeString (n - 1) ch)\n'
                'let drawRow = indent => stars =>\n'
                '  print ((makeString indent ".") ++ (makeString stars "*")) REQUIRES ConsoleWrite\n'
                'let main = {\n'
                '  drawRow 2 1;\n'
                '  drawRow 1 3;\n'
                '} REQUIRES ConsoleWrite\n',
                '..*\n.***\n',
            ),
            (
                'add : Int -> Int -> Int\n'
                'applyTwice : (Int -> Int) -> Int -> Int\n'
                'main : Unit\n'
                'let add = x => y => x + y\n'
                'let applyTwice = f => x => f (f x)\n'
                'let main = {\n'
                '  print (applyTwice (add 10) 22);\n'
                '} REQUIRES ConsoleWrite\n',
                '42\n',
            ),
            (
                'fact : Int -> Int\n'
                'main : Unit\n'
                'let fact = n => if n <= 1 then 1 else n * (fact (n - 1))\n'
                'let main = {\n'
                '  print (fact 6);\n'
                '} REQUIRES ConsoleWrite\n',
                '720\n',
            ),
            (
                emit_pura('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'main : Unit\nlet main = {\n  print "missing effect";\n}\n',
            'let main = {\n  print "missing type sig";\n} REQUIRES ConsoleWrite\n',
            'bad : Int\nmain : Unit\nlet bad = 1 + "oops"\nlet main = { (); }\n',
        ],
    ),
    'luffy82028': (
        'luffy',
        'Dynamically-typed interpreted scripting language (let, fn/closures, arrays, hashmaps, while/for, ++/--, gum) / CPython WASI',
        'https://github.com/akoken/luffy',
        'python',
        ['-B', '/tools/exp82028a.py', 'luffy82028'],
        [
            (
                'let newAdder = fn(x) {\n'
                '  fn(y) { x + y; };\n'
                '};\n'
                'let addTwo = newAdder(2);\n'
                'let arr = [1, 2, 3, 4];\n'
                'let m = {"name": "Luffy", "sum": addTwo(first(arr) + last(arr))};\n'
                'gum(m["name"] + ":" + "ok");\n'
                'gum(m["sum"]);\n',
                'Luffy:ok\n7\n',
            ),
            (
                'let sum = 0;\n'
                'for (let i = 0; i < 5; i++) {\n'
                '  sum = sum + i;\n'
                '}\n'
                'let x = 10;\n'
                'let y = x++;\n'
                'gum(sum * 100 + y);\n',
                '1010\n',
            ),
            (
                'let i = 0;\n'
                'let xs = [10, 20, 30];\n'
                'while (i < 2) {\n'
                '  xs = rest(xs);\n'
                '  i++;\n'
                '}\n'
                'gum(xs);\n',
                '[30]\n',
            ),
            (
                emit_luffy('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'gum(undefined_var);\n',
            'let x = [1, 2];\nx(3);\n',
            'let broken = ;\n',
        ],
    ),
    'ibraces82028': (
        'interlocking-braces',
        'Dual-stack brace-jumping esolang (()[]{} jumps, ?/;/~/^/v/:/\\/i"..."/./,) / QuickJS WASI',
        'https://github.com/aaronjanse/interlocking-braces',
        'qjs',
        ['--std', '--script', '/tools/exp82028a_ibraces82028.js'],
        [
            (
                '(hello world)\n'
                '0i"Hello, world!";(:?{,)}$',
                'Hello, world!',
            ),
            (
                '(factorial of 5)\n'
                '1~5v;[1+:^\\v~^*~v:^=?]~.',
                '120',
            ),
            (
                '10_3/10_3%+:.:65+,',
                '4E',
            ),
            (
                emit_ibraces('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            '(unclosed',
            '"unterminated',
            '',
        ],
    ),
    'chinoscript82028': (
        'ChinoScript-old',
        'C-like statically-typed scripting language with generic functions and eternal variables (int[], append, delete, eq<A>, puts) / CPython WASI',
        'https://github.com/long-long-float/ChinoScript-old',
        'python',
        ['-B', '/tools/exp82028a.py', 'chinoscript82028'],
        [
            (
                'int[] ary1 = int[]{1, 2, 3};\n'
                'ary1[2] = 2;\n'
                'append(ary1, 10);\n'
                'delete(ary1, 0);\n'
                'for (int i = 0; i < len(ary1); i += 1) {\n'
                '  puts(ary1[i]);\n'
                '}\n',
                '2\n2\n10\n',
            ),
            (
                'bool eq<A>(A x, A y) {\n'
                '  return x == y;\n'
                '}\n'
                'eternal int base = 7;\n'
                'puts(eq(base, 7));\n'
                'puts(eq("pyon", "chino"));\n',
                'true\nfalse\n',
            ),
            (
                'for (int i = 1; i <= 5; i += 1) {\n'
                '  if (i % 3 == 0) { puts("Fizz"); }\n'
                '  else { puts(i); }\n'
                '}\n',
                '1\n2\nFizz\n4\n5\n',
            ),
            (
                emit_chinoscript('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'bool eq<A>(A x, A y) { return x == y; }\nputs(eq(1, "A"));\n',
            'int[] ary = int[]{1, 2, 3};\nary[114514] = 2;\n',
            'int x = ;\n',
        ],
    ),
    'mathfp82028': (
        'mathfp-rs',
        'Functional expression-oriented math language (:=, =, |-> curried lambdas, if-then-else, match, map/filter/range, println) / CPython WASI',
        'https://github.com/VarunVF/mathfp-rs',
        'python',
        ['-B', '/tools/exp82028a.py', 'mathfp82028'],
        [
            (
                'fibonacci := n |-> match {\n'
                '    n < 2  => n,\n'
                '    n >= 2 => fibonacci(n-1) + fibonacci(n-2)\n'
                '};\n'
                'println(map(fibonacci, range(0, 8)))\n',
                '[0, 1, 1, 2, 3, 5, 8, 13]\n',
            ),
            (
                'items := [2, 5, -1, -3]\n'
                'take_positive := filter(x |-> x > 0)\n'
                'println(take_positive(items))\n',
                '[2, 5]\n',
            ),
            (
                'hypotenuse := a |-> b |-> {\n'
                '    a2 := a * a;\n'
                '    b2 := b * b;\n'
                '    sqrt(a2 + b2)\n'
                '};\n'
                'x := 3;\n'
                'x = x + 0;\n'
                'res := if 0 then 5;\n'
                'println(hypotenuse(x, 4));\n'
                'println(res)\n',
                '5\nnil\n',
            ),
            (
                emit_mathfp('a"b\\c\n__INSERT_TABLE__\nd\n').replace(D, 'Z'),
                'a"b\\c\nZ\nd\n',
            ),
        ],
        [
            'x := 10;\nx := 20;\n',
            'y := (2 * (3 + 4);\n',
            'println(missing_fn(1))\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, vm, args, tests, _) in SPECS.items():
        reg(k, vm, args, tests, ref)
