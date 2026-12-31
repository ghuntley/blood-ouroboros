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


def _escape_line_double(s):
    # Escape a single line (no \n) for double-quoted string literals
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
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


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = f'~T{i}~'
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
        "print(('"
        + _escape_py_single(a)
        + tag
        + _escape_py_single(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )


# ---------------------------------------------------------------------------
# Wrappers (emit_*)
# ---------------------------------------------------------------------------

def emit_pen(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        "import Os'File\n\n"
        "main = \\(ctx context) none {\n"
        f'  _ = File\'Write(ctx, File\'StdOut(), "{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
        "  none\n"
        "}\n"
    )
    return _make_source(raw, prog, 'pen81004')


def emit_boson(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Boson println wrapper requires trailing LF')
    parts = []
    for line in raw[:-1].split('\n'):
        if D in line:
            a, b = line.split(D)
            parts.append(f'println("{_escape_line_double(a)}{D}{_escape_line_double(b)}");\n')
        else:
            parts.append(f'println("{_escape_line_double(line)}");\n')
    return _make_source(raw, ''.join(parts), 'boson81004')


def emit_tclang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'use "stdlib/io.tc"\n\n'
        'fn i32 main: {\n'
        f'    printf("%s", "{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
        '    ret 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'tclang81004')


def emit_ocelot(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Ocelot print wrapper requires trailing LF')
    parts = ['fn main():\n']
    for line in raw[:-1].split('\n'):
        if D in line:
            a, b = line.split(D)
            parts.append(f'    print("{_escape_line_double(a)}{D}{_escape_line_double(b)}")\n')
        else:
            parts.append(f'    print("{_escape_line_double(line)}")\n')
    return _make_source(raw, ''.join(parts), 'ocelot81004')


def emit_devinia(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = f'"%s", "{_escape_c_double(left)}{D}{_escape_c_double(right)}";\n'
    return _make_source(raw, prog, 'devinia81004')


def emit_backolon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Backolon print wrapper requires trailing LF')
    parts = []
    for line in raw[:-1].split('\n'):
        if D in line:
            a, b = line.split(D)
            parts.append(f'print "{_escape_line_double(a)}{D}{_escape_line_double(b)}"\n')
        else:
            parts.append(f'print "{_escape_line_double(line)}"\n')
    return _make_source(raw, ''.join(parts), 'backolon81004')


def emit_loom(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'module main\n'
        'import console\n\n'
        'fn main() -> i64 {\n'
        f'    console.print("{_escape_c_double(left)}{D}{_escape_c_double(right)}")\n'
        '    ret 0\n'
        '}\n'
    )
    return _make_source(raw, prog, 'loom81004')


def emit_love(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('Love Language whisper wrapper requires trailing LF')
    parts = []
    for line in raw[:-1].split('\n'):
        if D in line:
            a, b = line.split(D)
            parts.append(f'whisper "{_escape_line_double(a)}{D}{_escape_line_double(b)}";\n')
        else:
            parts.append(f'whisper "{_escape_line_double(line)}";\n')
    return _make_source(raw, ''.join(parts), 'love81004')


wrap = {
    'pen81004': emit_pen,
    'boson81004': emit_boson,
    'tclang81004': emit_tclang,
    'ocelot81004': emit_ocelot,
    'devinia81004': emit_devinia,
    'backolon81004': emit_backolon,
    'loom81004': emit_loom,
    'love81004': emit_love,
}


# ---------------------------------------------------------------------------
# Controls & Negative tests
# ---------------------------------------------------------------------------

SPECS = {
    'pen81004': (
        'pen',
        "Statically-typed functional/concurrent language with go futures, lambdas, and File'Write / QuickJS WASI",
        'https://github.com/pen-lang/pen',
        [
            (
                "import Core'Number\n"
                "import Os'File\n\n"
                "findAnswer = \\(kind string) number {\n"
                "  21\n"
                "}\n\n"
                "main = \\(ctx context) none {\n"
                "  x = go(\\() number { findAnswer(\"humanity\") })\n"
                "  y = findAnswer(\"dolphins\")\n"
                "  _ = File'Write(ctx, File'StdOut(), Number'String(x() + y))\n"
                "  none\n"
                "}\n",
                '42',
            ),
            (
                "import Core'Number\n"
                "import Os'File\n\n"
                "fib = \\(n number) number {\n"
                "  if n < 2 {\n"
                "    n\n"
                "  } else {\n"
                "    fib(n - 1) + fib(n - 2)\n"
                "  }\n"
                "}\n\n"
                "main = \\(ctx context) none {\n"
                "  _ = File'Write(ctx, File'StdOut(), Number'String(fib(10)))\n"
                "  none\n"
                "}\n",
                '55',
            ),
            (
                "import Core'Number\n"
                "import Os'File\n\n"
                "applyTwice = \\(f \\(number) number, x number) number {\n"
                "  f(f(x))\n"
                "}\n\n"
                "main = \\(ctx context) none {\n"
                "  step = \\(v number) number { v * 3 + 1 }\n"
                "  _ = File'Write(ctx, File'StdOut(), Number'String(applyTwice(step, 4)))\n"
                "  none\n"
                "}\n",
                '40',
            ),
            (
                emit_pen('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            "import Core'Number\nfindAnswer = \\(k string) number { 1 }\n",
            "import Os'File\nmain = \\(ctx context) none {\n  _ = File'Write(ctx, File'StdOut(), missingVar)\n  none\n}\n",
            "import Core'Number\nimport Os'File\nmain = \\(ctx context) none {\n  _ = File'Write(ctx, File'StdOut(), Number'String(1 / 0))\n  none\n}\n",
        ],
    ),
    'boson81004': (
        'boson-lang',
        'Dynamically-typed Rust-hosted language with func/lambda closures, arrays, hashtables, and while loops / QuickJS WASI',
        'https://github.com/Narasimha1997/boson-lang',
        [
            (
                "const N = 12;\n"
                "var n0 = 0;\n"
                "var n1 = 1;\n"
                "var n2 = 0;\n"
                "var idx = 2;\n"
                "while (idx <= N) {\n"
                "    n2 = n0 + n1;\n"
                "    n0 = n1;\n"
                "    n1 = n2;\n"
                "    idx = idx + 1;\n"
                "}\n"
                "println(n1);\n",
                '144\n',
            ),
            (
                "func fib(n) {\n"
                "    if (n == 0) { return 0; }\n"
                "    if (n == 1) { return 1; }\n"
                "    return fib(n - 1) + fib(n - 2);\n"
                "}\n"
                "const adder = lambda x, y => x + y;\n"
                "func wrap_adder(x, y) {\n"
                "    const z = 30;\n"
                "    func inner() { return x + y + z; }\n"
                "    return inner;\n"
                "}\n"
                "const fn = wrap_adder(10, 20);\n"
                "println(fib(10), adder(10, 20), fn());\n",
                '55 30 60\n',
            ),
            (
                "var arr = [1, 2, 3, 4, \"Hello\"];\n"
                "var z = ((10 & 0) | 20);\n"
                "var hm = {\"name\": \"Prasanna\", \"age\": 24};\n"
                "hm[\"city\"] = \"Bengaluru\";\n"
                "println(~z, hm[\"age\"] + arr[1], hm[\"city\"]);\n",
                '-21 26 Bengaluru\n',
            ),
            (
                emit_boson('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            "const x = 10;\nx = 20;\n",
            "println(10 / 0);\n",
            "println(undefined_var);\n",
        ],
    ),
    'tclang81004': (
        'tc-lang',
        'Tig minimalistic systems language transpiling to C11 with strun, pin, slices, defer, match, and try/catch / QuickJS WASI',
        'https://github.com/alonsovm44/tc-lang',
        [
            (
                'use "stdlib/io.tc"\n\n'
                'strun Point {\n'
                '    i32 x,\n'
                '    i32 y\n'
                '    fn void printPoint: self {\n'
                '        printf("[%d, %d]\\n", self.x, self.y)\n'
                '    }\n'
                '}\n\n'
                'fn void bump: ->Point p {\n'
                '    p.>x = 10\n'
                '    (->p).y = 20\n'
                '}\n\n'
                'fn i32 main: {\n'
                '    Point p = {1, 2}\n'
                '    defer printf("bye\\n")\n'
                '    bump(&p)\n'
                '    p.printPoint()\n'
                '    ret 0\n'
                '}\n',
                '[10, 20]\nbye\n',
            ),
            (
                'use "stdlib/io.tc"\n\n'
                'fn i32 main: {\n'
                '    i32 i = 1\n'
                '    loop if (i <= 4) {\n'
                '        match (i) {\n'
                '            1 = { printf("1:one ") }\n'
                '            2 = { printf("2:two ") }\n'
                '            3 = { printf("3:three ") }\n'
                '            _ = { printf("4:other\\n") }\n'
                '        }\n'
                '        i += 1\n'
                '    }\n'
                '    ret 0\n'
                '}\n',
                '1:one 2:two 3:three 4:other\n',
            ),
            (
                'use "stdlib/io.tc"\n\n'
                'error zero_division: i32 a, i32 b {\n'
                '    printf("err:%d/%d\\n", a, b)\n'
                '}\n\n'
                'fn f64 divide: i32 a, i32 b {\n'
                '    if (b == 0) {\n'
                '        throw zero_division(a, b)\n'
                '    }\n'
                '    return (f64)a / (f64)b\n'
                '}\n\n'
                'fn i32 main: {\n'
                '    i32[4] arr = {1, 2, 3, 4}\n'
                '    =>i32 sub = arr[1:3]\n'
                '    try {\n'
                '        divide(10, 0)\n'
                '    } catch {\n'
                '        zero_division(a, b) {\n'
                '            printf("len=%d,first=%d\\n", sub.len, sub.ptr[0])\n'
                '        }\n'
                '    }\n'
                '    ret 0\n'
                '}\n',
                'err:10/0\nlen=2,first=2\n',
            ),
            (
                emit_tclang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn i32 main: {\n    i32 x = 10\n    pin x\n    x = 11\n    ret 0\n}\n',
            'fn i32 helper: { ret 1 }\n',
            'fn i32 main: {\n    i32 x = 5 / 0\n    ret x\n}\n',
        ],
    ),
    'ocelot81004': (
        'ocelot',
        'Pythonic statically-typed concurrent language with vec, seq.filter, channels, and spawn/join / QuickJS WASI',
        'https://github.com/ocelotlang/ocelot',
        [
            (
                'use std/seq\n\n'
                'fn main():\n'
                '    var fruits = vec(str)["apple", "banana", "cherry", "kiwi", "mango"]\n'
                '    var ffiltr = seq.filter(fruits, (x) => "a" in x)\n'
                '    for f in ffiltr:\n'
                '        print(f)\n',
                'apple\nbanana\nmango\n',
            ),
            (
                'fn worker(jobs chan(i32), results chan(i32)):\n'
                '    for:\n'
                '        var job = jobs.recv() else:\n'
                '            return\n'
                '        results.send(job * job)\n\n'
                'fn main():\n'
                '    var:\n'
                '        jobs = chan(i32)(16)\n'
                '        results = chan(i32)(16)\n'
                '        a = spawn worker(jobs, results)\n'
                '        b = spawn worker(jobs, results)\n'
                '    for i in range(8):\n'
                '        jobs.send(i)\n'
                '    jobs.close()\n'
                '    var total = 0\n'
                '    for i in range(8):\n'
                '        var value = results.recv() else:\n'
                '            break\n'
                '        total += value\n'
                '    a.join()\n'
                '    b.join()\n'
                '    print(total)\n',
                '140\n',
            ),
            (
                'fn main():\n'
                '    var xs = vec(f64)(10)\n'
                '    for i in range(xs.len):\n'
                '        xs[i] = sqrt(i as f64)\n'
                '    var total = 0\n'
                '    for i in range(6):\n'
                '        if i % 2 == 0:\n'
                '            total += i * i\n'
                '    print(total)\n',
                '20\n',
            ),
            (
                emit_ocelot('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'fn helper():\n    print("no main")\n',
            'fn main():\n    print(10 / 0)\n',
            'fn main():\n    var x = 1\n      var y = 2\n',
        ],
    ),
    'devinia81004': (
        'Devinia-C',
        'HolyC-derived ECS programming language with class, Spawn/Add, system/each queries, pointers, and string print statements / QuickJS WASI',
        'https://github.com/AbsentiousVespera/Devinia-C',
        [
            (
                'class Pos { F64 x, y; };\n'
                'class Vel { F64 dx, dy; };\n'
                'for (I64 i = 0; i < 5; i++) {\n'
                '    Entity e = Spawn;\n'
                '    Add(e, Pos);\n'
                '    Add(e, Vel);\n'
                '    e.Pos.x = i;\n'
                '    e.Vel.dx = 2.0;\n'
                '}\n'
                'system Move : reads(Vel), writes(Pos) {\n'
                '    each (Entity e : Pos, Vel) e.Pos.x += e.Vel.dx;\n'
                '}\n'
                'Move;\n'
                'Move;\n'
                'F64 sum = 0;\n'
                'each (Entity e : Pos) sum += e.Pos.x;\n'
                '"entities=%d,sum=%g\\n", EntityCount, sum;\n',
                'entities=5,sum=30\n',
            ),
            (
                'I64 Fib(I64 n, I64 scale = 1) {\n'
                '    if (n <= 1) return n * scale;\n'
                '    return Fib(n - 1, scale) + Fib(n - 2, scale);\n'
                '}\n'
                '"%d %d\\n", Fib(9), Fib(6, 2);\n',
                '34 16\n',
            ),
            (
                'I64 *p = MAlloc(5);\n'
                'I64 sum = 0;\n'
                'for (I64 i = 0; i < 5; i++) {\n'
                '    p[i] = (i + 1) * 3;\n'
                '    sum += p[i];\n'
                '}\n'
                '"sum=%d\\n", sum;\n',
                'sum=45\n',
            ),
            (
                emit_devinia('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'I64 *p = 0;\np[7] = 1;\n',
            'I64 x = 10 / 0;\n',
            '"missing=%d\\n", unknownVar;\n',
        ],
    ),
    'backolon81004': (
        'backolon',
        'Homoiconic scripting language with pipelines (|?>/|*>|+>), quasiquote/quote, string interpolation, and fn / QuickJS WASI',
        'https://github.com/r47onfire/backolon',
        [
            (
                'print [1, 2, 3, 4, 5] |?> it % 2 == 1 |*> it * it |+>[0] _ + it\n',
                '35\n',
            ),
            (
                'let fizzbuzz = fn(n) n % 15 == 0 ? "fizzbuzz" : n % 5 == 0 ? "buzz" : n % 3 == 0 ? "fizz" : "\\(n)"\n'
                'let i = 1\n'
                'while i <= 5\n'
                '    print fizzbuzz(i)\n'
                '    i += 1\n'
                'end\n',
                '1\n2\nfizz\n4\nbuzz\n',
            ),
            (
                'let x = 2\n'
                'let form = { 1 + $x }\n'
                'let greet = fn(name, punct = "!") "hello, \\(name)\\(punct)"\n'
                'print form()\n'
                'print greet("Backolon")\n',
                '3\nhello, Backolon!\n',
            ),
            (
                emit_backolon('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'print undefined_name\n',
            'print 10 / 0\n',
            'while true\n    print 1\n',
        ],
    ),
    'loom81004': (
        'loom-programming-language',
        'Statically-typed three-address systems language with struct, fn, pointers, jmp labels, and console/math modules / QuickJS WASI',
        'https://github.com/pirwu/loom-programming-language',
        [
            (
                'module main\n'
                'import console\n\n'
                'struct Point {\n'
                '    x: i64\n'
                '    y: i64\n'
                '}\n\n'
                'fn fib(n: i64) -> i64 {\n'
                '    if n < 2 {\n'
                '        ret n\n'
                '    }\n'
                '    a: i64 = fib(n - 1)\n'
                '    b: i64 = fib(n - 2)\n'
                '    ret a + b\n'
                '}\n\n'
                'fn main() -> i64 {\n'
                '    p: Point\n'
                '    p.x = 10\n'
                '    p.y = 20\n'
                '    console.print_int(p.x + p.y)\n'
                '    console.print("\\n")\n'
                '    console.print_int(fib(10))\n'
                '    console.print("\\n")\n'
                '    ret 0\n'
                '}\n',
                '30\n55\n',
            ),
            (
                'module main\n'
                'import console\n\n'
                'fn main() -> i64 {\n'
                '    i: i64 = 0\n'
                '    acc: i64 = 0\n'
                '    loop_start:\n'
                '    if i < 5 {\n'
                '        acc = acc + ((1 << i) | 1)\n'
                '        i = i + 1\n'
                '        jmp loop_start\n'
                '    }\n'
                '    console.print_int(acc)\n'
                '    console.print("\\n")\n'
                '    ret 0\n'
                '}\n',
                '35\n',
            ),
            (
                'module main\n'
                'import console\n'
                'import math\n'
                'import string\n\n'
                'fn main() -> i64 {\n'
                '    s: Str = string.from_cstr("Hello, LOOM!")\n'
                '    console.println(s.p)\n'
                '    console.print_int(math.gcd(48, 18))\n'
                '    console.print("\\n")\n'
                '    ret 0\n'
                '}\n',
                'Hello, LOOM!\n6\n',
            ),
            (
                emit_loom('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'module main\nimport console\nfn helper() -> i64 { ret 0 }\n',
            'module main\nimport console\nfn main() -> i64 {\n    console.print_int(1 / 0)\n    ret 0\n}\n',
            'module main\nimport console\nfn main() -> i64 {\n    console.print_int(missing)\n    ret 0\n}\n',
        ],
    ),
    'love81004': (
        'love-language',
        'Love-themed imperative/functional language with heart/forever/devotion/crush/butterflies/dating/whisper / QuickJS WASI',
        'https://github.com/starc007/love-language',
        [
            (
                'devotion add(x: number, y: number) -> number {\n'
                '    promise x cuddle y;\n'
                '}\n'
                'forever BASE match 10;\n'
                'heart b match 5;\n'
                'heart res match add(BASE, b);\n'
                'whisper res;\n',
                '15\n',
            ),
            (
                'heart count match 0;\n'
                'dating (count envies 5) {\n'
                '    whisper count;\n'
                '    count match count cuddle 1;\n'
                '}\n'
                'crush (count soulmate 5) {\n'
                '    whisper "done";\n'
                '} butterflies {\n'
                '    whisper "fail";\n'
                '}\n',
                '0\n1\n2\n3\n4\ndone\n',
            ),
            (
                'devotion fact(n: number) -> number {\n'
                '    crush (n soulmate 0) {\n'
                '        promise 1;\n'
                '    } butterflies {\n'
                '        promise n kiss fact(n breakup 1);\n'
                '    }\n'
                '}\n'
                'whisper fact(6);\n',
                '720\n',
            ),
            (
                emit_love('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'forever LOVE match 100;\nLOVE match 200;\n',
            'whisper 10 split 0;\n',
            'whisper unknown_var;\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'qjs', ['--std', '--script', f'/tools/exp81004a_{k}.js'], tests, ref)
