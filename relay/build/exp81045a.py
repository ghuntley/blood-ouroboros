"""Builder module for Wave 810 Lane 45 (exp81045)."""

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


def _esc_str(s, escape_brace=False, escape_dollar=False):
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
        elif escape_brace and c == '{':
            out.append('\\{')
        elif escape_brace and c == '}':
            out.append('\\}')
        elif escape_dollar and c == '$':
            out.append('\\$')
        elif o < 32 or o >= 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(c)
    return ''.join(out)


def emit_gauntlet(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_str(left) + D + _esc_str(right)
    code = (
        'package main\n'
        'import "fmt" as fmt\n'
        'fun main(): Unit {\n'
        f'  fmt.print("{enc}")\n'
        '}\n'
    )
    return _make_source(raw, code, 'gauntlet81045')


def emit_lukelang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('LukeLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    enc = _esc_str(left) + D + _esc_str(right)
    return _make_source(raw, f'print("{enc}")\n', 'lukelang81045')


def emit_maxon(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_str(left, escape_brace=True) + D + _esc_str(right, escape_brace=True)
    code = (
        'function main() returns ExitCode\n'
        f'\tprint("{enc}")\n'
        '\treturn 0\n'
        "end 'main'\n"
    )
    return _make_source(raw, code, 'maxon81045')


def emit_smolt(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('smolt wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    enc = _esc_str(left, escape_dollar=True) + D + _esc_str(right, escape_dollar=True)
    return _make_source(raw, f'print("{enc}")\n', 'smolt81045')


def emit_betterlang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('betterlang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    enc = _esc_str(left) + D + _esc_str(right)
    return _make_source(raw, f'println("{enc}");\n', 'betterlang81045')


def emit_ceesafe(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    enc = _esc_str(left) + D + _esc_str(right)
    code = (
        'fn main() {\n'
        f'    Console.write("{enc}");\n'
        '}\n'
    )
    return _make_source(raw, code, 'ceesafe81045')


wrap = {
    'gauntlet81045': emit_gauntlet,
    'lukelang81045': emit_lukelang,
    'maxon81045': emit_maxon,
    'smolt81045': emit_smolt,
    'betterlang81045': emit_betterlang,
    'ceesafe81045': emit_ceesafe,
}


def _wrap_common(t):
    assert t.count(D) == 1 and t.isascii()
    left, right = t.split(D)
    marker = '@#'
    while marker in left or marker in right:
        marker = '@' + marker + '#'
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
    res = f'std.out.puts({expr});\n'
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


# ============================================================================
# Controls & Negative tests
# ============================================================================

_GAUNTLET_PIPE = (
    'package main\n'
    'import "fmt" as fmt\n'
    'import "strings" as strings\n'
    'import "strconv" as strconv\n'
    'export fun cleanLines(raw: String): ([]String, Error) {\n'
    '  let trimmed = raw |> strings.trimSpace(_) |> strings.split(_, "\\n")\n'
    '  return (trimmed, null)\n'
    '}\n'
    'fun main(): Unit {\n'
    '  let lines, err = force cleanLines("  alpha\\nbeta\\ngamma  ") with err\n'
    '  let countStr = lines |> len(_) |> strconv.itoa(_)\n'
    '  let label = @String len(lines) > 1 ? "lines" : "line"\n'
    '  fmt.println(countStr + " " + label)\n'
    '  for let i, line in lines {\n'
    '    fmt.println(strconv.itoa(i + 1) + ":" + line)\n'
    '  }\n'
    '}\n'
)

_GAUNTLET_TRY = (
    'package main\n'
    'import "fmt" as fmt\n'
    'import "strconv" as strconv\n'
    'fun main(): Unit {\n'
    '  let a, e1 = try strconv.atoi("42") with (0, err)\n'
    '  let b, e2 = try strconv.atoi("nope") with (-1, err)\n'
    '  let c = force (a + 8) with null\n'
    '  fmt.println(strconv.itoa(a) + "," + strconv.itoa(b) + "," + strconv.itoa(c))\n'
    '}\n'
)

_GAUNTLET_REC = (
    'package main\n'
    'import "fmt" as fmt\n'
    'import "strconv" as strconv\n'
    'fun fib(n: Int): Int {\n'
    '  if n <= 1 {\n'
    '    return n\n'
    '  }\n'
    '  return fib(n - 1) + fib(n - 2)\n'
    '}\n'
    'fun main(): Unit {\n'
    '  fmt.println(strconv.itoa(fib(10)))\n'
    '}\n'
)

_LUKE_REACTIVE = (
    'signal price = 100\n'
    'signal quantity = 3\n'
    'derived total = price * quantity\n'
    'effect on total {\n'
    '  print("total=" + total)\n'
    '}\n'
    'price = 200\n'
    'batch {\n'
    '  price = 150\n'
    '  quantity = 5\n'
    '}\n'
)

_LUKE_FN_STRUCT = (
    'struct Point { x: float, y: float }\n'
    'fn add(a: float, b: float) -> float {\n'
    '  return a + b\n'
    '}\n'
    'let p = Point { x: 15, y: 27 }\n'
    'print(add(p.x, p.y))\n'
)

_LUKE_LOOP = (
    'let i = 1\n'
    'let acc = 1\n'
    'while i <= 5 {\n'
    '  acc = acc * i\n'
    '  i = i + 1\n'
    '}\n'
    'print("fact5=" + acc)\n'
)

_MAXON_PORT = (
    'typealias Port = int(0 to 65535)\n'
    'function main() returns ExitCode\n'
    '\tlet port = 8080 as Port\n'
    '\tprint("listening on {port}\\n")\n'
    '\treturn 0\n'
    "end 'main'\n"
)

_MAXON_MUT_TRY = (
    'typealias Count = int(0 to 100)\n'
    'function bump(mutates x Count, delta Count) returns Count\n'
    '\tx = (x + delta) as Count\n'
    '\treturn x\n'
    "end 'bump'\n"
    'function main() returns ExitCode\n'
    '\tlet arr = [10, 20, 30]\n'
    '\tlet a = try arr.get(1) otherwise 0\n'
    '\tlet b = try arr.get(9) otherwise 7\n'
    '\tlet cur = (a + b) as Count\n'
    '\tlet res = bump(cur, delta: 5)\n'
    '\tprint("{cur},{res}\\n")\n'
    '\treturn 0\n'
    "end 'main'\n"
)

_MAXON_WHILE = (
    'function main() returns ExitCode\n'
    '\tlet i = 0\n'
    '\tlet sum = 0\n'
    "\twhile i < 6 'iterate'\n"
    '\t\tsum = sum + i\n'
    '\t\ti = i + 1\n'
    "\tend 'iterate'\n"
    '\tprint("sum={sum}\\n")\n'
    '\treturn 0\n'
    "end 'main'\n"
)

_SMOLT_CLASSES_MATCH = (
    'trait Priced {\n'
    '    price(): Money\n'
    '    times(n: number): Money {\n'
    '        return Money(self.price().pence * n)\n'
    '    }\n'
    '}\n'
    'data class Money(pence: number) {\n'
    '    compare(other) {\n'
    '        return self.pence - other.pence\n'
    '    }\n'
    '    toString() {\n'
    '        let pounds = self.pence / 100\n'
    '        return "GBP ${pounds.fixed(2)}"\n'
    '    }\n'
    '}\n'
    'data class Item(name, cost) with Priced {\n'
    '    price(): Money {\n'
    '        return self.cost\n'
    '    }\n'
    '}\n'
    'let tea = Item("Tea", Money(250))\n'
    'let cake = tea.with({ name: "Cake" })\n'
    'print(cake.cost == tea.cost)\n'
    'print(cake.times(3))\n'
    'enum Light { Red, Amber, Green }\n'
    'fun next(light) {\n'
    '    return match (light) {\n'
    '        Light.Red => Light.Green\n'
    '        Light.Green => Light.Amber\n'
    '        Light.Amber => Light.Red\n'
    '    }\n'
    '}\n'
    'print(next(Light.Green))\n'
)

_SMOLT_GEN_NUM = (
    'fun primes() {\n'
    '    let found = []\n'
    '    for (let n = 2;; n++) {\n'
    '        if (found.all(p => n % p != 0)) {\n'
    '            found.add(n)\n'
    '            yield n\n'
    '        }\n'
    '    }\n'
    '}\n'
    'print(primes().take(6))\n'
    'print(0.1 + 0.2 == 0.3)\n'
    'fun factorial(n) {\n'
    '    return n <= 1 ? 1 : n * factorial(n - 1)\n'
    '}\n'
    'print(factorial(20))\n'
    'print(str(255, 2))\n'
)

_SMOLT_PIPE_CATCH = (
    'trait Retryable {}\n'
    'data class Busy(secs) with Retryable\n'
    'fun fetch(path) {\n'
    '    match (path) {\n'
    '        "/busy" => throw Busy(30)\n'
    '        "/bug" => return [][3]\n'
    '        _ => return "ok:${path}"\n'
    '    }\n'
    '}\n'
    'for (let p in ["/", "/busy", "/bug"]) {\n'
    '    try {\n'
    '        print(fetch(p))\n'
    '    } catch (e: Retryable) {\n'
    '        print("retry:${e.secs}")\n'
    '    } catch (e: Error) {\n'
    '        print("err:${e.kind}")\n'
    '    }\n'
    '}\n'
    'let words = text => text.lower().split(" ")\n'
    'fun longerThan(xs, n) { return xs.filter(w => w.length > n) }\n'
    '"The Quick Brown Fox" |> words |> longerThan(3) |> print\n'
)

_BETTER_CLOSURE = (
    'func Counter(start) {\n'
    '    func next() {\n'
    '        start = start + 1;\n'
    '        return start;\n'
    '    }\n'
    '    return next;\n'
    '}\n'
    'var c = Counter(10);\n'
    'println(c(), ",", c(), ",", c());\n'
)

_BETTER_LOOP_HOIST = (
    'println(x);\n'
    'var x = 7;\n'
    'var i = 0;\n'
    'var acc = 0;\n'
    'while 1 {\n'
    '    i = i + 1;\n'
    '    if i == 3 { continue; }\n'
    '    if i == 6 { break; }\n'
    '    acc = acc + i;\n'
    '}\n'
    'println("x=", x, ",acc=", acc);\n'
)

_BETTER_DICT_METHOD = (
    'var obj = {\n'
    '    a: 10,\n'
    '    b: 20,\n'
    '    show: func(self) {\n'
    '        println("a:", self["a"], ",b:", self["b"]);\n'
    '        return none;\n'
    '    },\n'
    '    setA: func(self, v) {\n'
    '        self["a"] = v;\n'
    '        return none;\n'
    '    }\n'
    '};\n'
    'obj.show();\n'
    'obj.setA(30);\n'
    'obj.show();\n'
)

_CEESAFE_ACCOUNT = (
    'struct Account {\n'
    '    id: u64;\n'
    '    balance: i64;\n'
    '    public fn deposit(borrow mut this, amount: i64) {\n'
    '        this.balance += amount;\n'
    '    }\n'
    '    drop {\n'
    '        Console.write("closing account ");\n'
    '        Console.writeLine(this.id);\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    var account = Account { id: 7, balance: 0 };\n'
    '    account.deposit(100);\n'
    '    Console.writeLine(account.balance);\n'
    '}\n'
)

_CEESAFE_LIFO_DROP = (
    'struct Tag {\n'
    '    n: i64;\n'
    '    drop {\n'
    '        Console.writeLine(this.n);\n'
    '    }\n'
    '}\n'
    'fn main() {\n'
    '    var a = Tag { n: 1 };\n'
    '    var b = Tag { n: 2 };\n'
    '    if (true) {\n'
    '        var c = Tag { n: 3 };\n'
    '    }\n'
    '    var d = b;\n'
    '}\n'
)

_CEESAFE_LOOP_WRAP = (
    'fn main() {\n'
    '    var i: i64 = 1;\n'
    '    var sum: i64 = 0;\n'
    '    while (i <= 5) {\n'
    '        sum += i * i;\n'
    '        i += 1;\n'
    '    }\n'
    '    var max64: i64 = 9223372036854775807;\n'
    '    Console.write(sum);\n'
    '    Console.write(":");\n'
    '    Console.writeLine(max64.wrappingAdd(1));\n'
    '}\n'
)

SPECS = {
    'gauntlet81045': (
        'gauntlet',
        'Compile-to-Go language with |> pipes, try/with, force/with, @Type ternary, and fmt.print / CPython WASI',
        'https://github.com/gauntlet-lang/gauntlet',
        [
            (_GAUNTLET_PIPE, '3 lines\n1:alpha\n2:beta\n3:gamma\n'),
            (_GAUNTLET_TRY, '42,-1,50\n'),
            (_GAUNTLET_REC, '55\n'),
            (emit_gauntlet('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'fun main(): Unit { fmt.println("missing package") }',
            'package main\nimport "strconv" as strconv\nfun main(): Unit {\n  let x, e = force strconv.atoi("bad") with e\n}\n',
            'package main\nimport "fmt" as fmt\nfun main(): Unit {\n  fmt.println(undeclared_var)\n}\n',
        ],
    ),
    'lukelang81045': (
        'LukeLang',
        'Reactive-native language with signal, derived, effect on, batch, fn, and struct / CPython WASI',
        'https://github.com/lucasdmarshall/LukeLang',
        [
            (_LUKE_REACTIVE, 'total=600\ntotal=750\n'),
            (_LUKE_FN_STRUCT, '42\n'),
            (_LUKE_LOOP, 'fact5=120\n'),
            (emit_lukelang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'print(missing_var)\n',
            'let x = 1 / 0\n',
            'fn f(a: float) -> float { return a }\nprint(f(1, 2))\n',
        ],
    ),
    'maxon81045': (
        'maxon',
        'Statically-typed language with ranged typealias bounds, named end blocks, try/otherwise, and {expr} / CPython WASI',
        'https://github.com/maxon-lang/maxon',
        [
            (_MAXON_PORT, 'listening on 8080\n'),
            (_MAXON_MUT_TRY, '32,32\n'),
            (_MAXON_WHILE, 'sum=15\n'),
            (emit_maxon('a"b\\c{x}\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c{x}\nd\nZ\n'),
        ],
        [
            "typealias Port = int(0 to 65535)\nfunction main() returns ExitCode\n\tlet p = 70000 as Port\n\treturn 0\nend 'main'\n",
            "function main() returns ExitCode\n\treturn 0\nend 'wrong'\n",
            "function helper() returns ExitCode\n\treturn 0\nend 'helper'\n",
        ],
    ),
    'smolt81045': (
        'smolt',
        '.NET scripting language with data class, trait, match, yield generators, exact decimals, and |> pipes / CPython WASI',
        'https://github.com/mattchanner/smolt',
        [
            (_SMOLT_CLASSES_MATCH, 'true\nGBP 7.50\nAmber\n'),
            (_SMOLT_GEN_NUM, '[2, 3, 5, 7, 11, 13]\ntrue\n2432902008176640000\n11111111\n'),
            (_SMOLT_PIPE_CATCH, 'ok:/\nretry:30\nerr:Index\n[quick, brown]\n'),
            (emit_smolt('a"b\\c$x\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c$x\nd\nZ\n'),
        ],
        [
            'match (1) { 2 => 3 }\n',
            'trait T { req(): number }\ndata class Bad(x) with T {}\n',
            'assert(1 == 2, "boom")\n',
        ],
    ),
    'betterlang81045': (
        'betterlang',
        'JS-like dynamic language with var hoisting, lexical closures, dict self-methods, and println / CPython WASI',
        'https://github.com/FkjAccount123456/betterlang',
        [
            (_BETTER_CLOSURE, '11,12,13\n'),
            (_BETTER_LOOP_HOIST, 'none\nx=7,acc=12\n'),
            (_BETTER_DICT_METHOD, 'a:10,b:20\na:30,b:20\n'),
            (emit_betterlang('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'println(not_declared);\n',
            'func f(a) { return a; }\nf(1, 2);\n',
            'var x = 1 / 0;\n',
        ],
    ),
    'ceesafe81045': (
        'CeeSafe',
        'Memory-safe systems language with struct borrow/move ownership, LIFO drop blocks, and overflow checks / CPython WASI',
        'https://github.com/CeeSafe/CeeSafe',
        [
            (_CEESAFE_ACCOUNT, '100\nclosing account 7\n'),
            (_CEESAFE_LIFO_DROP, '3\n2\n1\n'),
            (_CEESAFE_LOOP_WRAP, '55:-9223372036854775808\n'),
            (emit_ceesafe('a"b\\c\nd\n__INSERT_TABLE__\n').replace(D, 'Z'), 'a"b\\c\nd\nZ\n'),
        ],
        [
            'struct S { v: i64; }\nfn main() {\n    var a = S { v: 1 };\n    var b = a;\n    Console.writeLine(a.v);\n}\n',
            'fn main() {\n    var x: i64 = 9223372036854775807;\n    var y: i64 = x + 1;\n}\n',
            'fn main() {\n    var u: u64 = 0;\n    u -= 1;\n}\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp81045a.py', k], tests, ref)
