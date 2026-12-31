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


def _escape_py_str(s):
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


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == "'":
            out.append("\\'")
        elif c == '"':
            out.append('\\x22')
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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return (
        "print('"
        + _escape_py_str(a)
        + tag
        + _escape_py_str(b)
        + "'.replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


def emit_cstar(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('C* wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'cstar81034')


def emit_pragmascript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'let main = fun () => void\n'
        '{\n'
        '    print_string("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '}\n'
    )
    return _make_source(raw, prog, 'pragmascript81034')


def emit_trc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'trc81034')


def emit_jamo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Jamo wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'func main()\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\nend\n'
    return _make_source(raw, prog, 'jamo81034')


def emit_poniescript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('PonieScript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fun init() {\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n}\n'
    return _make_source(raw, prog, 'poniescript81034')


def emit_telvax(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Telvax wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'fn main():\n    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'telvax81034')


SPECS = {
    'cstar81034': (
        'C-Asterisk-Alpha',
        'C* (C-Asterisk) statically-typed Python-like compiled language (let/func/class/self/for-in/while/arrays/print) / QuickJS WASI',
        'https://github.com/TheJudge26/C-Asterisk-Alpha',
        emit_cstar,
        [
            (
                'class Counter {\n'
                '    let count: int = 0\n'
                '    func increment() -> int {\n'
                '        self.count = self.count + 1\n'
                '        return self.count\n'
                '    }\n'
                '    func reset() -> int {\n'
                '        self.count = 0\n'
                '        return 0\n'
                '    }\n'
                '}\n'
                'let c = Counter()\n'
                'c.increment()\n'
                'c.increment()\n'
                'print(c.count)\n'
                'c.reset()\n'
                'print(c.count)\n',
                '2\n0\n',
            ),
            (
                'func add(a: int, b: int) -> int {\n'
                '    return a + b\n'
                '}\n'
                'func fib(n: int) -> int {\n'
                '    if n <= 1 {\n'
                '        return n\n'
                '    }\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                '}\n'
                'let res: int = add(3, 7) + fib(7)\n'
                'print(res)\n',
                '23\n',
            ),
            (
                'let scores: [int] = [95, 87, 73, 100]\n'
                'scores[2] = 77\n'
                'let total: int = 0\n'
                'for s in scores {\n'
                '    total = total + s\n'
                '}\n'
                'let acc: int = 0\n'
                'for i in 5 {\n'
                '    acc = acc + i\n'
                '}\n'
                'print(total)\n'
                'print(acc)\n'
                'print(sqrt(144.0))\n',
                '359\n10\n12\n',
            ),
        ],
        [
            'let x: int = missing_sym\nprint(x)\n',
            'class Broken {\n    let x: int = 1\n',
        ],
    ),
    'pragmascript81034': (
        'PragmaScript',
        'PragmaScript C-like statically-typed language (let main = fun () => void/var/for/if/++i/print_string/print_i32) / QuickJS WASI',
        'https://github.com/pragmascript/PragmaScript',
        emit_pragmascript,
        [
            (
                'import "preamble.prag"\n'
                '[\n'
                '    "compile.output": "hello_world.exe",\n'
                '    "compile.entry": "true"\n'
                ']\n'
                'let main = fun () => void\n'
                '{\n'
                '    print_string("hello, world!\\n");\n'
                '    for (var i = 0; i < 12; ++i) {\n'
                '        print_i32(i + 1);\n'
                '        if (i != 11) {\n'
                '            print_string(", ");\n'
                '        }\n'
                '    }\n'
                '    print_string("\\n");\n'
                '}\n',
                'hello, world!\n1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12\n',
            ),
            (
                'let fact = fun (n: i32) => i32\n'
                '{\n'
                '    if (n <= 1) {\n'
                '        return 1;\n'
                '    }\n'
                '    return n * fact(n - 1);\n'
                '}\n'
                'let main = fun () => void\n'
                '{\n'
                '    var x = 5;\n'
                '    print_string("fact="); print_i32(fact(x)); print_string("\\n");\n'
                '}\n',
                'fact=120\n',
            ),
            (
                'let main = fun () => void\n'
                '{\n'
                '    var a = 10;\n'
                '    var sum = 0;\n'
                '    while (a > 0) {\n'
                '        if (a % 2 == 0 && a > 2) {\n'
                '            sum += a;\n'
                '        } else {\n'
                '            sum += 1;\n'
                '        }\n'
                '        --a;\n'
                '    }\n'
                '    print_i32(sum);\n'
                '}\n',
                '34',
            ),
        ],
        [
            'let main = fun () => void { print_i32(undeclared); }\n',
            'let helper = fun () => void { print_string("no main"); }\n',
        ],
    ),
    'trc81034': (
        'trc',
        'Trc imperative language (func/return/:=/if-else/while///%/print/println with {} formatting) / QuickJS WASI',
        'https://github.com/limuy2022/trc',
        emit_trc,
        [
            (
                'func fastpow(a: int, b: int) int {\n'
                '    if b == 0 {\n'
                '        return 1\n'
                '    }\n'
                '    tmp := fastpow(a, b // 2)\n'
                '    tmp = tmp * tmp\n'
                '    if b % 2 != 0 {\n'
                '        tmp = tmp * a\n'
                '    }\n'
                '    return tmp\n'
                '}\n'
                'print("{} {}", fastpow(2, 3), fastpow(3, 5))\n',
                '8 243',
            ),
            (
                'a := 6\n'
                'while a > 0 {\n'
                '    if a % 2 == 0 {\n'
                '        println("{}", a)\n'
                '    }\n'
                '    a = a - 1\n'
                '}\n',
                '6\n4\n2\n',
            ),
            (
                'func gcd(x: int, y: int) int {\n'
                '    while y != 0 {\n'
                '        t := x % y\n'
                '        x = y\n'
                '        y = t\n'
                '    }\n'
                '    return x\n'
                '}\n'
                'println("gcd={}", gcd(84, 30))\n',
                'gcd=6\n',
            ),
        ],
        [
            'println("{}", missing_var)\n',
            'func broken(x: int) int {\n    return x\n',
        ],
    ),
    'jamo81034': (
        'jamo',
        'Jamo statically-typed block-end language (struct/func/var/for-in range/if-elif-else/while/f-strings/print) / QuickJS WASI',
        'https://github.com/jamolang/jamo',
        emit_jamo,
        [
            (
                'struct Player\n'
                '    name: string\n'
                '    lives: int\n'
                'end\n'
                'func Player.hit()\n'
                '    self.lives -= 1\n'
                'end\n'
                'func main()\n'
                '    var sam = Player{name: "Sam", lives: 3}\n'
                '    sam.hit()\n'
                '    print(f"{sam.name} has {sam.lives} lives left")\n'
                '    for i in 1..4\n'
                '        print(f"Wave {i}!")\n'
                '    end\n'
                'end\n',
                'Sam has 2 lives left\nWave 1!\nWave 2!\nWave 3!\n',
            ),
            (
                'func fib(n: int): int\n'
                '    if n < 2\n'
                '        return n\n'
                '    end\n'
                '    return fib(n - 1) + fib(n - 2)\n'
                'end\n'
                'func main()\n'
                '    var total = 0\n'
                '    var k = 1\n'
                '    while k <= 6\n'
                '        total += fib(k)\n'
                '        k += 1\n'
                '    end\n'
                '    print(total)\n'
                'end\n',
                '20\n',
            ),
            (
                'func classify(x: int): string\n'
                '    if x < 0\n'
                '        return "neg"\n'
                '    elif x == 0\n'
                '        return "zero"\n'
                '    else\n'
                '        return "pos"\n'
                '    end\n'
                'end\n'
                'func main()\n'
                '    var xs = [-3, 0, 7]\n'
                '    for item in xs\n'
                '        print(classify(item))\n'
                '    end\n'
                'end\n',
                'neg\nzero\npos\n',
            ),
        ],
        [
            'func main()\n    print(undefined_name)\nend\n',
            'func main()\n    var x = 10\n',
        ],
    ),
    'poniescript81034': (
        'poniescript',
        'PonieScript C-like game scripting language (fun/->/implicit return/class/new/var/if/while/multi-arg print) / QuickJS WASI',
        'https://github.com/HoneyPony/poniescript',
        emit_poniescript,
        [
            (
                'fun fib(n: int) -> int {\n'
                '    if n < 2 { return n; }\n'
                '    fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'fun helper(n: int) {\n'
                '    print("fib(", n, ") = ", fib(n));\n'
                '}\n'
                'fun init() {\n'
                '    helper(5);\n'
                '    helper(10);\n'
                '}\n',
                'fib(5) = 5\nfib(10) = 55\n',
            ),
            (
                'class Pony {\n'
                '    var greeting = "neigh";\n'
                '    fun greet() {\n'
                '        print(greeting);\n'
                '    }\n'
                '}\n'
                'fun init() {\n'
                '    var pony0 = new Pony{};\n'
                '    var pony1 = new Pony { greeting: "good afternoon" };\n'
                '    pony0.greet();\n'
                '    pony1.greet();\n'
                '}\n',
                'neigh\ngood afternoon\n',
            ),
            (
                'fun sum_evens(limit: int) -> int {\n'
                '    var i = 1;\n'
                '    var acc = 0;\n'
                '    while i <= limit {\n'
                '        if i % 2 == 0 {\n'
                '            acc = acc + i;\n'
                '        }\n'
                '        i = i + 1;\n'
                '    }\n'
                '    acc\n'
                '}\n'
                'fun init() {\n'
                '    print("evens=", sum_evens(10));\n'
                '}\n',
                'evens=30\n',
            ),
        ],
        [
            'fun init() { print(unknown_var); }\n',
            'fun other() { print("no init"); }\n',
        ],
    ),
    'telvax81034': (
        'telvax',
        'Telvax indentation-based statically-typed language (fn/type/let/for-in/|> pipeline/Result/Option/if is Some/f-strings/print) / QuickJS WASI',
        'https://github.com/telvax/telvax',
        emit_telvax,
        [
            (
                'fn main():\n'
                '    let names = ["Ada", "Alan", "Grace"]\n'
                '    for name in names:\n'
                '        print(f"hello, {name}")\n',
                'hello, Ada\nhello, Alan\nhello, Grace\n',
            ),
            (
                'fn clean(s: Text) -> Text:\n'
                '    return s.trim()\n'
                'fn tag(s: Text, p: Text) -> Text:\n'
                '    return f"{p}:{s.upper()}"\n'
                'fn lookup(k: i32) -> Option[i32]:\n'
                '    if k > 0:\n'
                '        return Some(k * 10)\n'
                '    return None\n'
                'fn main():\n'
                '    let msg = "  telvax  " |> clean() |> tag("OK")\n'
                '    print(msg)\n'
                '    let r = lookup(4)\n'
                '    if r is Some(v):\n'
                '        print(f"found={v}")\n',
                'OK:TELVAX\nfound=40\n',
            ),
            (
                'type Pair:\n'
                '    a: i32\n'
                '    b: i32\n'
                'fn fact(n: i32) -> i32:\n'
                '    if n <= 1:\n'
                '        return 1\n'
                '    return n * fact(n - 1)\n'
                'fn main():\n'
                '    let p = Pair(4, 5)\n'
                '    let x = fact(p.a) + p.b\n'
                '    print(x)\n',
                '29\n',
            ),
        ],
        [
            'fn main():\n    print(missing_sym)\n',
            'fn main():\nprint("bad indent")\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _, _) in SPECS.items()}
wrap = {k: emit_fn for k, (_, _, _, emit_fn, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, _, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp81034a_{k}.js'], tests, ref)
