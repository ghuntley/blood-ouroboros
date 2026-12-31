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


def _escape_dq(s):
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


def _escape_dq_braces(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '{':
            out.append('{{')
        elif ch == '}':
            out.append('}}')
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


def emit_sesterl(raw):
    left, right = raw.split(D)
    code = f'module Main = struct\n  val main() = print("{_escape_dq(left)}{D}{_escape_dq(right)}")\nend\n'
    return _make_source(raw, code, 'sesterl81047')


def emit_blazex(raw):
    left, right = raw.split(D)
    code = f'printf("%s", "{_escape_dq(left)}{D}{_escape_dq(right)}");\n'
    return _make_source(raw, code, 'blazex81047')


def emit_rpython(raw):
    left, right = raw.split(D)
    code = f'print("{_escape_dq(left)}{D}{_escape_dq(right)}");\n'
    return _make_source(raw, code, 'rpython81047')


def emit_cuffscript(raw):
    if not raw.endswith('\n'):
        raise ValueError('cuffscript wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'print("{_escape_dq(left)}{D}{_escape_dq(right)}")\n'
    return _make_source(raw, code, 'cuffscript81047')


def emit_rotomlang(raw):
    if not raw.endswith('\n'):
        raise ValueError('rotom-lang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'fn main() {{\n    print "{_escape_dq(left)}{D}{_escape_dq(right)}";\n}}\n'
    return _make_source(raw, code, 'rotomlang81047')


def emit_dream(raw):
    if not raw.endswith('\n'):
        raise ValueError('dream wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'fn main() needs Out {{\n    Out.println("{_escape_dq_braces(left)}{D}{_escape_dq_braces(right)}")\n}}\n'
    return _make_source(raw, code, 'dream81047')


def emit_pyscript(raw):
    left, right = raw.split(D)
    code = f'print("{_escape_dq(left)}{D}{_escape_dq(right)}", end="")\n'
    return _make_source(raw, code, 'pyscript81047')


def emit_zerg(raw):
    if not raw.endswith('\n'):
        raise ValueError('zerg.archive wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    code = f'fn main() {{\n    print "{_escape_dq(left)}{D}{_escape_dq(right)}"\n}}\n'
    return _make_source(raw, code, 'zerg81047')


def _wrap_common(t):
    assert isinstance(t, str) and t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker
    ctrl = sorted({ord(c) for c in left + right if ord(c) < 32 or ord(c) >= 127} - {10, 13, 9})

    def encode_half(s):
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
    return enc, marker, ctrl


def js_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".split('{tok}').join({repl})"
    res = f"std.out.puts({expr});\n"
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    enc, marker, ctrl = _wrap_common(t)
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
    expr = f"'{enc}'"
    for tok, repl in rules:
        if tok in enc or tok == marker + 'n':
            expr += f".replace('{tok}', {repl})"
    res = f"print(({expr}), end='')\n"
    assert res.count(D) == 1
    return res


wrap = {
    'sesterl81047': emit_sesterl,
    'blazex81047': emit_blazex,
    'rpython81047': emit_rpython,
    'cuffscript81047': emit_cuffscript,
    'rotomlang81047': emit_rotomlang,
    'dream81047': emit_dream,
    'pyscript81047': emit_pyscript,
    'zerg81047': emit_zerg,
}

SPECS = {
    'sesterl81047': (
        'Sesterl',
        'ML-like statically-typed functional language with modules, ADTs, case matching, and records / CPython WASI',
        'https://github.com/gfngfn/Sesterl',
        [
            (
                'module Main = struct\n'
                '  val rec fact(n) =\n'
                '    if n <= 0 then 1 else n * fact(n - 1)\n'
                '  val is_even_nat(n) =\n'
                '    let rec odd(k) = if k == 0 then false else even(k - 1)\n'
                '    and even(k) = if k == 0 then true else odd(k - 1)\n'
                '    in if n < 0 then false else even(n)\n'
                '  val main() = print_debug({fact(6), is_even_nat(7)})\n'
                'end\n',
                '{720, false}\n',
            ),
            (
                'module Main = struct\n'
                '  type bintree<$b> =\n'
                '    | Node($b, bintree<$b>, bintree<$b>)\n'
                '    | Empty\n'
                '  val reverse<$a>(xs : list<$a>) : list<$a> =\n'
                '    let rec aux(acc, xs) =\n'
                '      case xs of\n'
                '      | [] -> acc\n'
                '      | x :: tail -> aux(x :: acc, tail)\n'
                '      end\n'
                '    in aux([], xs)\n'
                '  val rec tree_size<$a>(t : bintree<$a>) =\n'
                '    case t of\n'
                '    | Empty -> 0\n'
                '    | Node(_, t1, t2) -> 1 + tree_size(t1) + tree_size(t2)\n'
                '    end\n'
                '  val main() =\n'
                '    let t = Node(1, Node(2, Empty, Empty), Node(3, Empty, Empty)) in\n'
                '    print_debug({tree_size(t), reverse([1, 2, 3])})\n'
                'end\n',
                '{3, [3, 2, 1]}\n',
            ),
            (
                'module Helper = struct\n'
                '  val get_foo(x) = x.foo\n'
                '  val apply(f, x) = f(x)\n'
                'end\n'
                'module Main = struct\n'
                '  val main() =\n'
                '    let r = {foo = 21, bar = true} in\n'
                '    print_debug(Helper.apply(fun(n) -> n * 2 end, Helper.get_foo(r)))\n'
                'end\n',
                '42\n',
            ),
            (
                emit_sesterl('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'),
                'a"b\\c\nd\nZ\n',
            ),
        ],
        [
            'module Main = struct val main() = print(unknown_var) end\n',
            'module Main = struct val add(x, y) = x + y val main() = add(1) end\n',
            'module Main = struct val main() = case 5 of | 1 -> 10 end end\n',
            'module Main = struct val main( = 1 end\n',
        ],
    ),
    'blazex81047': (
        'blazex',
        'Gradually-typed OOP language with classes, soul, object literals, and printf/println / CPython WASI',
        'https://github.com/Blazify/blazex',
        [
            (
                '@ Fibonacci recursion\n'
                'fun fib(n) {\n'
                '    if (n <= 1) { return n; }\n'
                '    return fib(n - 1) + fib(n - 2);\n'
                '}\n'
                'println("%i", fib(10));\n',
                '55\n',
            ),
            (
                '@@ Class and soul test @@\n'
                'class Main {\n'
                '    var a = 10;\n'
                '    fun() { soul.a = 5; }\n'
                '    fun sum_to_a(b) {\n'
                '        soul.a = soul.a + b;\n'
                '        return soul.a;\n'
                '    }\n'
                '}\n'
                'var ins = new Main();\n'
                'println("%i", ins.sum_to_a(7));\n',
                '12\n',
            ),
            (
                'var obj = { prop: 5 };\n'
                'printf("%i->", obj.prop);\n'
                'obj.prop = 10;\n'
                'var k = 0;\n'
                'while (k < 3) { obj.prop = obj.prop + k; k = k + 1; }\n'
                'println("%i", obj.prop);\n',
                '5->13\n',
            ),
            (
                emit_blazex('100% "ok" \\!\n__INSERT_TABLE__\n').replace(D, 'X9'),
                '100% "ok" \\!\nX9\n',
            ),
        ],
        [
            'println("%i", missing_var);\n',
            'var x = 10 / 0;\n',
            '@@ unterminated comment\n',
            'var x = new Ghost();\n',
        ],
    ),
    'rpython81047': (
        'r-python',
        'Statically-typed Python-like language with end delimiters, Maybe/Result, and lambdas / CPython WASI',
        'https://github.com/UnBCIC-TP2/r-python',
        [
            (
                'def factorial(n: Int) -> Int:\n'
                '    if n <= 1:\n'
                '        return 1;\n'
                '    else:\n'
                '        return n * factorial(n - 1);\n'
                '    end;\n'
                'end;\n'
                'val result = factorial(5);\n'
                'asserttrue(result == 120, "5! should be 120");\n'
                'print_line(to_string(result));\n',
                '120\n',
            ),
            (
                'def apply(f: fn(Int, Int) -> Int, a: Int, b: Int) -> Int:\n'
                '    return f(a, b);\n'
                'end;\n'
                'val sum = apply(lambda (a: Int, b: Int) -> Int: return a + b end, 10, 7);\n'
                'val m = Just(sum);\n'
                'val n = Nothing;\n'
                'print_line(str_concat(to_string(unwrap(m)), str_concat(":", to_string(isNothing(n)))));\n',
                '17:True\n',
            ),
            (
                'var parts = [];\n'
                'for x in [0, 1, 2, 3, 4]:\n'
                '    if x == 1:\n'
                '        continue;\n'
                '    end;\n'
                '    if x == 4:\n'
                '        break;\n'
                '    end;\n'
                '    print(to_string(x));\n'
                'end;\n'
                'print_line(str_concat(":", tuple_get((10, "hi", True), 1)));\n',
                '023:hi\n',
            ),
            (
                emit_rpython('a"b\\c\n__INSERT_TABLE__\n').replace(D, 'RPY'),
                'a"b\\c\nRPY\n',
            ),
        ],
        [
            'val x = 1;\nx = 2;\n',
            'def f(x: Int) -> Int: return "bad"; end;\nval y = f(1);\n',
            '# comments are unsupported\nprint("x");\n',
            'asserttrue(1 == 2, "boom");\n',
        ],
    ),
    'cuffscript81047': (
        'cuffscript',
        'Lightweight scripting language with typed variables, classes, f-strings, and pattern matching / CPython WASI',
        'https://github.com/cuffscript/cuffscript',
        [
            (
                'list scores = [72, 95, 88, 61]\n'
                'number total = 0\n'
                'loop each number score in scores do:\n'
                '    if score >= 70 do:\n'
                '        total = total + 1\n'
                '    end\n'
                'end\n'
                'print(f"{total} of {length(scores)} passed")\n',
                '3 of 4 passed\n',
            ),
            (
                'class Player do:\n'
                '    str name = "unknown"\n'
                '    number points = 0\n'
                '    func init(str name) do:\n'
                '        self.name = name\n'
                '    end\n'
                '    func score(number n) do:\n'
                '        self.points = self.points + n\n'
                '    end\n'
                'end\n'
                'Player ann = Player("Ann")\n'
                'ann.score(30)\n'
                'print(f"{ann.name} has {ann.points} points")\n',
                'Ann has 30 points\n',
            ),
            (
                'func fact(number n) do:\n'
                '    if n <= 1 do: return 1 end\n'
                '    return n * fact(n - 1)\n'
                'end\n'
                'str code = "AB-1234"\n'
                'bool ok = code matches p"[up]2-[num]4"\n'
                'print(f"ok={ok},5!={fact(5)}")\n',
                'ok=true,5!=120\n',
            ),
            (
                emit_cuffscript('{braces}"quote"\n__INSERT_TABLE__\n').replace(D, 'CUFF'),
                '{braces}"quote"\nCUFF\n',
            ),
        ],
        [
            'number x = "not_a_number"\n',
            'if true do:\nprint("unclosed")\n',
            'print(undefined_fn(1))\n',
            'class A do: number x = 1 end\nA a = A()\nprint(a.missing)\n',
        ],
    ),
    'rotomlang81047': (
        'rotom-lang',
        'JS-transpiled language with arrow functions, ternary a if c else b, and let/let mut / CPython WASI',
        'https://github.com/samueldsr99/rotom-lang',
        [
            (
                'fn fact(x) -> 1 if x == 0 else x * fact(x - 1)\n'
                'fn main() {\n'
                '    let mut i = 0;\n'
                '    let n = 5;\n'
                '    while i < n {\n'
                '        print "fact(" + i + "): " + fact(i);\n'
                '        i = i + 1;\n'
                '    }\n'
                '}\n',
                'fact(0): 1\nfact(1): 1\nfact(2): 2\nfact(3): 6\nfact(4): 24\n',
            ),
            (
                'fn parity(n) -> "even" if n % 2 == 0 else "odd"\n'
                'fn main() {\n'
                '    print parity(4) + ":" + parity(7) + ":" + parity(0);\n'
                '}\n',
                'even:odd:even\n',
            ),
            (
                'fn sum_to(n) {\n'
                '    let mut acc = 0;\n'
                '    let mut k = 1;\n'
                '    while k <= n {\n'
                '        acc = acc + k;\n'
                '        k = k + 1;\n'
                '    }\n'
                '    return acc;\n'
                '}\n'
                'fn main() {\n'
                '    print "sum=" + sum_to(10);\n'
                '}\n',
                'sum=55\n',
            ),
            (
                emit_rotomlang('line1"q"\n__INSERT_TABLE__\n').replace(D, 'RTM'),
                'line1"q"\nRTM\n',
            ),
        ],
        [
            'fn main() { let x = 1; x = 2; }\n',
            'fn main() { let x = 1 print x; }\n',
            'fn main() { print nope; }\n',
            'fn main() { print 1 / 0; }\n',
        ],
    ),
    'dream81047': (
        'dream',
        'Systems language with requires contracts, needs effect tracking, fails/try/catch, and Out.println / CPython WASI',
        'https://github.com/zeronsh/dream',
        [
            (
                'struct Empty {}\n'
                'fn average(xs: [f64]) -> f64\n'
                '    requires xs.len > 0\n'
                '{\n'
                '    return xs.iter().sum() / xs.len as f64\n'
                '}\n'
                'fn report(line: str)\n'
                '    needs Alloc, Out\n'
                '    fails Empty\n'
                '{\n'
                '    var numbers: Vec<f64> = []\n'
                '    for word in line.split(" ") {\n'
                '        if word.to_f64() is Some(n) { numbers.push(n) }\n'
                '    }\n'
                '    if numbers.is_empty() { fail Empty {} }\n'
                '    Out.println("{numbers.len} numbers, {average(numbers)} on average")\n'
                '}\n'
                'fn main()\n'
                '    needs Alloc, Out\n'
                '{\n'
                '    report("3 4 8") catch { _ => Out.println("none") }\n'
                '    report("nothing here") catch { _ => Out.println("there are no numbers") }\n'
                '}\n',
                '3 numbers, 5 on average\nthere are no numbers\n',
            ),
            (
                'struct Boom {}\n'
                'fn fail_if(x: i64) -> i64 fails Boom {\n'
                '    if x < 0 { fail Boom {} }\n'
                '    return x * 2\n'
                '}\n'
                'fn main() needs Out {\n'
                '    let a = (try fail_if(-1)) is Err(_)\n'
                '    var b = 0\n'
                '    if (try fail_if(3)) is Ok(v) { b = v }\n'
                '    Out.println("err:{a},ok:{b}")\n'
                '}\n',
                'err:true,ok:6\n',
            ),
            (
                'struct Point { x: i64, y: i64 }\n'
                'fn main() needs Out {\n'
                '    let p = Point { x: 4, y: 9 }\n'
                '    Out.println("Point={p.x + p.y}")\n'
                '}\n',
                'Point=13\n',
            ),
            (
                emit_dream('{a}"b"\\c\n__INSERT_TABLE__\n').replace(D, 'DRM'),
                '{a}"b"\\c\nDRM\n',
            ),
        ],
        [
            'fn head(xs: [f64]) -> f64 requires xs.len > 0 { return xs[0] }\nfn main() { var a: Vec<f64> = [] head(a) }\n',
            'fn main() { Out.println("missing needs Out") }\n',
            'struct E {}\nfn bad() { fail E {} }\nfn main() { bad() }\n',
            'fn main( { }\n',
        ],
    ),
    'pyscript81047': (
        'pyscript',
        'Python/JS hybrid language with func, switch/case/default, ternary ?:, and .format / CPython WASI',
        'https://github.com/azzammuhyala/pyscript',
        [
            (
                'func add(a, b) { return a + b }\n'
                'func floordiv(a, b) { return b != 0 ? a / b : none }\n'
                'op = "+"\n'
                'switch (op.strip()) {\n'
                '    case "+":\n'
                '        res = add(1000, 234)\n'
                '        print("{:,}".format(res))\n'
                '        break\n'
                '    default:\n'
                '        print("unknown")\n'
                '}\n'
                'r2 = floordiv(10, 0)\n'
                'print(r2 is not none ? r2 : "div0")\n',
                '1,234\ndiv0\n',
            ),
            (
                'func fib(n) {\n'
                '    if n <= 1 { return n }\n'
                '    elif n == 2 { return 1 }\n'
                '    else { return fib(n - 1) + fib(n - 2) }\n'
                '}\n'
                'print(fib(8))\n',
                '21\n',
            ),
            (
                's = 0\n'
                'for i in range(1, 6) {\n'
                '    if i == 3 { continue }\n'
                '    if i == 5 { break }\n'
                '    s = s + i\n'
                '}\n'
                'print("sum=" + str(s))\n',
                'sum=7\n',
            ),
            (
                emit_pyscript('p\'q"r\\s\n__INSERT_TABLE__\n').replace(D, 'PYS'),
                'p\'q"r\\s\nPYS\n',
            ),
        ],
        [
            'func f(x) { return x\n',
            'print(missing_name)\n',
            'print(10 / 0)\n',
            'return 5\n',
        ],
    ),
    'zerg81047': (
        'zerg.archive',
        'Self-hosted Go/C17-like compiled language with #[derive(Eq)], :=/mut, break if, and f-strings / CPython WASI',
        'https://github.com/cmj0121/zerg.archive',
        [
            (
                '#[derive(Eq)]\n'
                'struct Point {\n'
                '    pub x: int\n'
                '    pub y: int\n'
                '}\n'
                'fn main() {\n'
                '    mut count := 0\n'
                '    for p in [Point(1, 2), Point(1, 2), Point(3, 4)] {\n'
                '        break if p == Point(3, 4)\n'
                '        count = count + 1\n'
                '    }\n'
                '    print f"{count} items"\n'
                '}\n',
                '2 items\n',
            ),
            (
                'fn fact(n: int) -> int {\n'
                '    if n <= 1 {\n'
                '        return 1\n'
                '    } else {\n'
                '        return n * fact(n - 1)\n'
                '    }\n'
                '}\n'
                'fn main() {\n'
                '    print "7!=" + str(fact(7))\n'
                '}\n',
                '7!=5040\n',
            ),
            (
                'fn main() {\n'
                '    mut i := 0\n'
                '    mut odd := 0\n'
                '    while i < 10 {\n'
                '        i = i + 1\n'
                '        if i % 2 == 0 { continue }\n'
                '        odd = odd + i\n'
                '    }\n'
                '    print f"odd_sum={odd}"\n'
                '}\n',
                'odd_sum=25\n',
            ),
            (
                emit_zerg('{x}"y"\\z\n__INSERT_TABLE__\n').replace(D, 'ZRG'),
                '{x}"y"\\z\nZRG\n',
            ),
        ],
        [
            'fn main() {\n    x := 1\n    x = 2\n}\n',
            'struct S { pub a: int }\nfn main() {\n    s := S(1)\n    print str(s == S(1))\n}\n',
            'fn main() {\n    print "a" + 1\n}\n',
            'fn main( {\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81047a.py', k], tests, ref)
