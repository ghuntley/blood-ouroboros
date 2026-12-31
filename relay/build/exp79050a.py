D = '__INSERT_TABLE__'

class Source(str):
    pass

def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)

def _escape_dbl_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"

def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"

def _emit_lemonc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'class Relay {\n'
        '    void main() {\n'
        '        printf("%s", "' + _escape_dbl_str(left) + D + _escape_dbl_str(right) + '");\n'
        '    }\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

def _emit_blk(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_dbl_str(left) + D + _escape_dbl_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res

def _emit_joyeer(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'func main() {\n'
        '    print(value: "' + _escape_dbl_str(left) + D + _escape_dbl_str(right) + '")\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

def _emit_fulvo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'Relatar("' + _escape_dbl_str(left) + D + _escape_dbl_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res

def _emit_ryo(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import "std/fmt";\n'
        'func main() {\n'
        '    fmt.print("' + _escape_dbl_str(left) + D + _escape_dbl_str(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res

labels = {
    'lemonc79050': ['LemonC', 'C-like statically typed class/method language (int, arrays, .length, block-scoped for, printf) / QuickJS WASI'],
    'blk79050': ['blk', 'Expression-oriented dynamic systems language (::, :=, struct, enum, match, for-in, print) / QuickJS WASI'],
    'joyeer79050': ['joyeer', 'Value-semantics systems language (struct, inout, consume, Result, match, labeled params) / QuickJS WASI'],
    'fulvo79050': ['Fulvo', 'Spanish football-themed imperative language (Jugador, si/patea/gol, jugada, Relatar) / QuickJS WASI'],
    'ryo79050': ['ryo', 'Systems language with algebraic pipelines, defer, type struct, Display instances, fmt / QuickJS WASI'],
}

wrap = {
    'lemonc79050': _emit_lemonc,
    'blk79050': _emit_blk,
    'joyeer79050': _emit_joyeer,
    'fulvo79050': _emit_fulvo,
    'ryo79050': _emit_ryo,
}

tests = {
    'lemonc79050': [
        (
            'class Squares {\n'
            '    void main() {\n'
            '        int values[4];\n'
            '        for (int i = 0; i < values.length; i++) {\n'
            '            values[i] = i * i;\n'
            '            printf("%d\\n", values[i]);\n'
            '        }\n'
            '    }\n'
            '}\n',
            '0\n1\n4\n9\n',
        ),
        (
            'class Orbit {\n'
            '    int count = 0;\n'
            '    int fib(int n) {\n'
            '        count++;\n'
            '        if (n <= 1) return n;\n'
            '        return fib(n - 1) + fib(n - 2);\n'
            '    }\n'
            '    void main() {\n'
            '        int res = fib(4);\n'
            '        printf("count=%d, fib=%d\\n", count, res);\n'
            '    }\n'
            '}\n',
            'count=9, fib=3\n',
        ),
        (
            'class MatrixDemo {\n'
            '    void main() {\n'
            '        int n = 3;\n'
            '        int m[n][n];\n'
            '        int sum = 0;\n'
            '        for (int r = 0; r < n; r++) {\n'
            '            for (int c = 0; c < n; c++) {\n'
            '                m[r][c] = (r + 1) * (c + 1);\n'
            '                sum += m[r][c];\n'
            '            }\n'
            '        }\n'
            '        printf("%d%%\\n", sum);\n'
            '    }\n'
            '}\n',
            '36%\n',
        ),
    ],
    'blk79050': [
        (
            'User :: struct {\n'
            '    name,\n'
            '    age,\n'
            '    greet: fn(self) {\n'
            '        print("Hi, I\'m " + self.name + "\\n")\n'
            '    }\n'
            '}\n'
            'fn main() {\n'
            '    u := User{ name: "Ali", age: 22 }\n'
            '    u.greet()\n'
            '    msg := if u.age > 18 { "Adult" } else { "Minor" }\n'
            '    print(msg + "\\n")\n'
            '}\n',
            "Hi, I'm Ali\nAdult\n",
        ),
        (
            'Result :: enum {\n'
            '    Ok,\n'
            '    Error\n'
            '}\n'
            'r := Result.Ok\n'
            'kind := match r {\n'
            '    Result.Ok => "ok",\n'
            '    _ => "err"\n'
            '}\n'
            'age := if 22 > 18 use "Adult" else "Minor"\n'
            'print(kind + ":" + age + "\\n")\n',
            'ok:Adult\n',
        ),
        (
            'sum := 0\n'
            'for idx, val in [10, 20, 30, 40] {\n'
            '    if idx == 1 { next }\n'
            '    sum += val\n'
            '}\n'
            'print(if typeOf(sum) == types.INTEGER ? sum : -1)\n',
            '80',
        ),
    ],
    'joyeer79050': [
        (
            'struct Account {\n'
            '    let owner: String\n'
            '    var balance: Int\n'
            '}\n'
            'func deposit(account: inout Account, amount: Int): Result<Int, String> {\n'
            '    if amount <= 0 {\n'
            '        return .Err("amount must be positive")\n'
            '    }\n'
            '    &account.balance = account.balance + amount\n'
            '    return .Ok(account.balance)\n'
            '}\n'
            'func archive(account: consuming Account): String {\n'
            '    return "\\(account.owner): \\(account.balance)"\n'
            '}\n'
            'func main() {\n'
            '    var account = Account(owner: "Ada", balance: 100)\n'
            '    match deposit(account: &account, amount: 50) {\n'
            '        .Ok(balance) => print(value: "\\(balance)\\n"),\n'
            '        .Err(message) => print(value: "\\(message)\\n"),\n'
            '    }\n'
            '    let summary = archive(account: consume account)\n'
            '    print(value: "\\(summary)\\n")\n'
            '}\n',
            '150\nAda: 150\n',
        ),
        (
            'struct Counter {\n'
            '    var n: Int\n'
            '}\n'
            'func step(c: inout Counter, delta: Int) {\n'
            '    &c.n = c.n + delta\n'
            '}\n'
            'func main() {\n'
            '    var c = Counter(n: 1)\n'
            '    var i = 0\n'
            '    while i < 4 {\n'
            '        step(c: &c, delta: i + 1)\n'
            '        &i = i + 1\n'
            '    }\n'
            '    print(value: c.n)\n'
            '}\n',
            '11',
        ),
        (
            'func check(x: Int): Result<Int, String> {\n'
            '    if x < 0 {\n'
            '        return .Err("neg")\n'
            '    }\n'
            '    return .Ok(x * 2)\n'
            '}\n'
            'func main() {\n'
            '    match check(x: -5) {\n'
            '        .Ok(v) => print(value: v),\n'
            '        .Err(e) => print(value: e),\n'
            '    }\n'
            '}\n',
            'neg',
        ),
    ],
    'fulvo79050': [
        (
            'Jugador Diego = 10\n'
            'Jugador Messi = D10S\n'
            'Relatar(Messi + ":" + ("DIOS" * 2) + ":" + (Diego + 11) + "\\n")\n',
            'Maradona:DIOSDIOS:21\n',
        ),
        (
            'Jugador team = ["Messi", "Ronaldo"] + "Neymar"\n'
            'Jugador total = 0\n'
            'ArrancaPorLaDerecha i = 0 hasta Longitud(team) patea\n'
            '    si i == 1 patea\n'
            '        gambetea\n'
            '    gol\n'
            '    Jugador total = total + Longitud(team[i])\n'
            'gol\n'
            'Relatar(total)\n',
            '11',
        ),
        (
            'jugada mayor(a, b)\n'
            '    si a > b patea\n'
            '        devuelve a\n'
            '    rebote a == b patea\n'
            '        devuelve 0\n'
            '    palo\n'
            '        devuelve b\n'
            '    gol\n'
            'gol\n'
            'Relatar_ret(mayor(7, 12))\n',
            '12\n',
        ),
    ],
    'ryo79050': [
        (
            'import "std/fmt";\n'
            'import "std/iter";\n'
            'type Point struct {\n'
            '    x: i32,\n'
            '    y: i32,\n'
            '}\n'
            'instance fmt.Display for Point {\n'
            '    func write(self: Self) {\n'
            '        fmt.format("({}, {})", self.x, self.y);\n'
            '    }\n'
            '}\n'
            'func main() {\n'
            '    let values = [_]Point {\n'
            '        Point{x: 1, y: 2},\n'
            '        Point{x: 3, y: 4},\n'
            '        Point{x: 5, y: 6},\n'
            '    };\n'
            '    values.iterate()\n'
            '        |> (v) -> iter.Yield.emit(Point{x: v.x * 2, y: v.y * 2})\n'
            '        |> (v) -> fmt.format("{}\\n", v)\n'
            '        |> fmt.print;\n'
            '}\n',
            '(2, 4)\n(6, 8)\n(10, 12)\n',
        ),
        (
            'import "std/fmt";\n'
            'func run() {\n'
            '    defer fmt.print("3");\n'
            '    defer fmt.print("2");\n'
            '    fmt.print("1");\n'
            '}\n'
            'func main() {\n'
            '    run();\n'
            '}\n',
            '123',
        ),
        (
            'import "std/fmt";\n'
            'func main() {\n'
            '    sum := 0;\n'
            '    i := 1;\n'
            '    while i <= 5 {\n'
            '        sum = sum + i;\n'
            '        i = i + 1;\n'
            '    }\n'
            '    fmt.print(fmt.format("sum={}", sum));\n'
            '}\n',
            'sum=15',
        ),
    ],
}

bad = {
    'lemonc79050': (
        'class ScopeFail {\n'
        '    void main() {\n'
        '        for (int i = 0; i < 3; i++) {\n'
        '            printf("%d", i);\n'
        '        }\n'
        '        printf("%d", i);\n'
        '    }\n'
        '}\n'
    ),
    'blk79050': (
        'c :: 42\n'
        'c = 43\n'
        'print(c)\n'
    ),
    'joyeer79050': (
        'struct S { let x: Int }\n'
        'func take(s: consuming S): Int { return s.x }\n'
        'func main() {\n'
        '    let s = S(x: 7)\n'
        '    let a = take(s: consume s)\n'
        '    print(value: s.x)\n'
        '}\n'
    ),
    'fulvo79050': (
        'si 1 == 1 patea\n'
        '    Relatar(jugador_inexistente)\n'
        'gol\n'
    ),
    'ryo79050': (
        'import "std/fmt";\n'
        'func main() {\n'
        '    let x = 10;\n'
        '    x = 20;\n'
        '    fmt.print(x);\n'
        '}\n'
    ),
}

def register(reg):
    reg(
        'lemonc79050',
        'qjs',
        ['--std', '--script', '/tools/exp79050a_lemonc79050.js'],
        tests['lemonc79050'],
        'https://github.com/yananlemon/LemonC',
    )
    reg(
        'blk79050',
        'qjs',
        ['--std', '--script', '/tools/exp79050a_blk79050.js'],
        tests['blk79050'],
        'https://github.com/BelkacemYerfa/blk',
    )
    reg(
        'joyeer79050',
        'qjs',
        ['--std', '--script', '/tools/exp79050a_joyeer79050.js'],
        tests['joyeer79050'],
        'https://github.com/joyeer-lang/joyeer',
    )
    reg(
        'fulvo79050',
        'qjs',
        ['--std', '--script', '/tools/exp79050a_fulvo79050.js'],
        tests['fulvo79050'],
        'https://github.com/igorriti/Fulvo',
    )
    reg(
        'ryo79050',
        'qjs',
        ['--std', '--script', '/tools/exp79050a_ryo79050.js'],
        tests['ryo79050'],
        'https://github.com/ypyf/ryo',
    )
