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


def _escape_c_double(s):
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


def _escape_scripta_double(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '$': out.append('\\$')
        elif c == '{': out.append('\\{')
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


def emit_scripta(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'echo "' + _escape_scripta_double(left) + D + _escape_scripta_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_purrscript(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'MR\ntreat\nmeow("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\nPR\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_kraken(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'fn main() -> int {\n    puts("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n    0;\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_foxvc(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'say "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_cvmpp(raw):
    assert raw.count(D) == 1 and raw.isascii() and raw.endswith('\n')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_agony(raw):
    assert raw.count(D) == 1 and raw.isascii()
    lines = raw.split('\n')
    out = []
    for i, ln in enumerate(lines):
        if ln:
            out.append('prt> ' + ln + '\n')
        if i + 1 < len(lines):
            out.append('nl<>\n')
    prog = ''.join(out)
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'scripta82021': [
        'scripta',
        'PHP-inspired standalone scripting language ($vars, interpolation, String/Math/List/Map/Json, closures, try/catch/finally) / QuickJS WASI',
    ],
    'purrscript82021': [
        'PurrScript',
        'Cat-themed esoteric language (MR/treat/PR, meow, sniff/peer/other_paw, nap/bring, hunt/zoom/hiss, box, hiss_error) / QuickJS WASI',
    ],
    'kraken82021': [
        'kraken',
        'Statically typed systems language (fn main() -> int, tuples, match or/range/guard patterns, for-in ranges, struct/impl/enum, VecInt) / QuickJS WASI',
    ],
    'foxvc82021': [
        'FoxVC',
        '25-keyword deterministic scripting language (act/emit TCO, pick/alt/otherwise, spin/cycle, lock/shift, pack/mold, guard/trap, say) / QuickJS WASI',
    ],
    'cvmpp82021': [
        'CVM_plus_plus',
        'Stack-based VM scripting language (let, func/return recursion, if/else, while, string concat, print) compiled to bytecode / QuickJS WASI',
    ],
    'agony82021': [
        'AgonyWinforms',
        'AgonyScript line-oriented esoteric interpreter (sstr, sint, incr/decr, ifvv, tcon/fcon, flag/jmp>, clr>, prt>, prtv, nl<>) / QuickJS WASI',
    ],
}

wrap = {
    'scripta82021': emit_scripta,
    'purrscript82021': emit_purrscript,
    'kraken82021': emit_kraken,
    'foxvc82021': emit_foxvc,
    'cvmpp82021': emit_cvmpp,
    'agony82021': emit_agony,
}

tests = {
    'scripta82021': [
        (
            '$name = "Scripta";\n'
            '$items = ["alpha", "beta"];\n'
            '$items[] = "gamma";\n'
            '$upper = List::map($items, fn($x) => String::upper($x));\n'
            'echo "Hello, {$name}! " . String::join($upper, "-") . "\\n";\n',
            'Hello, Scripta! ALPHA-BETA-GAMMA\n',
        ),
        (
            '$scores = ["alice" => 91, "bob" => 74, "cara" => 88];\n'
            'foreach ($scores as $k => $v) {\n'
            '    if ($v >= 90) {\n'
            '        echo $k . ":A\\n";\n'
            '    } elseif ($v >= 80) {\n'
            '        echo $k . ":B\\n";\n'
            '    } else {\n'
            '        echo $k . ":C\\n";\n'
            '    }\n'
            '}\n',
            'alice:A\n'
            'bob:C\n'
            'cara:B\n',
        ),
        (
            'function make_acc($start = 10) {\n'
            '    $acc = $start;\n'
            '    return function ($d) use ($acc) {\n'
            '        return $acc + $d;\n'
            '    };\n'
            '}\n'
            '$f = make_acc(25);\n'
            'try {\n'
            '    echo str($f(17)) . "\\n";\n'
            '    throw "boom";\n'
            '} catch ($e) {\n'
            '    echo "caught:" . $e . "\\n";\n'
            '} finally {\n'
            '    echo "done\\n";\n'
            '}\n',
            '42\n'
            'caught:boom\n'
            'done\n',
        ),
        (
            emit_scripta('line1 "q" \\b $x {y}\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b $x {y}\nOK\t!\n',
        ),
    ],
    'purrscript82021': [
        (
            'MR\n'
            'treat\n'
            'nap fib(n):\n'
            '    sniff n <= 1:\n'
            '        bring n\n'
            '    other_paw:\n'
            '        bring fib(n - 1) + fib(n - 2)\n'
            'meow(fib(7), treat, YES and_paw not_paw NO)\n'
            'PR\n',
            '13 YES YES\n',
        ),
        (
            'MR\n'
            'treat\n'
            'total = 0\n'
            'zoom i in range(1, 6):\n'
            '    sniff i == 4:\n'
            '        hiss\n'
            '    total += i\n'
            'n = 3\n'
            'hunt n > 0:\n'
            '    total += n\n'
            '    n -= 1\n'
            'meow("sum=" + purr(total))\n'
            'PR\n',
            'sum=12\n',
        ),
        (
            'MR\n'
            'treat\n'
            'box Cat:\n'
            '    nap __init__(self, name):\n'
            '        self.name = name\n'
            '    nap speak(self):\n'
            '        bring self.name + ":meow"\n'
            'c = Cat("Mochi")\n'
            'hiss_error:\n'
            '    yowl "hairball"\n'
            'catch_mouse as_paw err:\n'
            '    meow(c.speak(), err)\n'
            'finally_nap:\n'
            '    meow("nap")\n'
            'PR\n',
            'Mochi:meow hairball\n'
            'nap\n',
        ),
        (
            emit_purrscript('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'kraken82021': [
        (
            'fn factorial(n: int) -> int {\n'
            '    let result: int = 1;\n'
            '    for (i in 1..=n) {\n'
            '        result = result * i;\n'
            '    }\n'
            '    result;\n'
            '}\n'
            'fn main() -> int {\n'
            '    let point: (int, int) = (10, 20);\n'
            '    let (x, y) = point;\n'
            '    puts(x + y);\n'
            '    puts(factorial(5));\n'
            '    0;\n'
            '}\n',
            '30\n'
            '120\n',
        ),
        (
            'fn classify(x: int) -> string {\n'
            '    match (x) {\n'
            '        0 -> { "zero" }\n'
            '        1 | 2 | 3 -> { "small" }\n'
            '        _ if x < 0 -> { "neg" }\n'
            '        10..100 -> { "two" }\n'
            '        _ -> { "other" }\n'
            '    }\n'
            '}\n'
            'fn main() -> int {\n'
            '    puts(classify(-4));\n'
            '    puts(classify(2));\n'
            '    puts(classify(42));\n'
            '    puts(classify(500));\n'
            '    0;\n'
            '}\n',
            'neg\n'
            'small\n'
            'two\n'
            'other\n',
        ),
        (
            'struct Point { x: int, y: int }\n'
            'impl Point {\n'
            '    fn sum(self) -> int { self.x + self.y }\n'
            '}\n'
            'fn main() -> int {\n'
            '    let p = Point { x: 7, y: 8 };\n'
            '    let Point { x, .. } = p;\n'
            '    let v = VecInt::new();\n'
            '    v.push(p.sum());\n'
            '    let add1 = |n| n + 1;\n'
            '    puts(x);\n'
            '    puts(add1(v.get(0)));\n'
            '    0;\n'
            '}\n',
            '7\n'
            '16\n',
        ),
        (
            emit_kraken('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'foxvc82021': [
        (
            'act fib(n, a, b)\n'
            '    pick n == 0\n'
            '        emit a\n'
            '    emit fib(n - 1, b, a + b)\n'
            'say "Fibonacci 50: " + fib(50, 0, 1)\n',
            'Fibonacci 50: 12586269025\n',
        ),
        (
            'lock limit = 6\n'
            'shift acc = 0\n'
            'cycle i in 1..limit\n'
            '    pick i == 2\n'
            '        skip\n'
            '    alt i == 5\n'
            '        halt\n'
            '    otherwise\n'
            '        acc = acc + i\n'
            'say acc\n'
            'say (aye also deny nay) either nay\n',
            '8\n'
            'aye\n',
        ),
        (
            'mold Box\n'
            '    w\n'
            '    h\n'
            'shift b = Box(3, 4)\n'
            'shift d = pack { "area": b.w * b.h }\n'
            'say d["area"]\n'
            'trap\n'
            '    guard 1 == 2\n'
            'otherwise err\n'
            '    say "trapped"\n',
            '12\n'
            'trapped\n',
        ),
        (
            emit_foxvc('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'cvmpp82021': [
        (
            'let i = 1;\n'
            'while (i <= 6) {\n'
            '    if (i % 15 == 0) { print("FizzBuzz"); }\n'
            '    else if (i % 3 == 0) { print("Fizz"); }\n'
            '    else if (i % 5 == 0) { print("Buzz"); }\n'
            '    else { print(i); }\n'
            '    i = i + 1;\n'
            '}\n',
            '1\n'
            '2\n'
            'Fizz\n'
            '4\n'
            'Buzz\n'
            'Fizz\n',
        ),
        (
            'func fib(n) {\n'
            '    if (n <= 1) { return n; }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'let i = 0;\n'
            'while (i <= 5) {\n'
            '    print("fib(" + i + ") = " + fib(i));\n'
            '    i = i + 1;\n'
            '}\n',
            'fib(0) = 0\n'
            'fib(1) = 1\n'
            'fib(2) = 1\n'
            'fib(3) = 2\n'
            'fib(4) = 3\n'
            'fib(5) = 5\n',
        ),
        (
            '/* logical + lexical block */\n'
            'func check(a, b) {\n'
            '    return (a < b) && !(a == 0) || (b == 99);\n'
            '}\n'
            'print(check(2, 5));\n'
            'print(check(0, 10));\n'
            'print(check(0, 99));\n',
            'true\n'
            'false\n'
            'true\n',
        ),
        (
            emit_cvmpp('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
    'agony82021': [
        (
            'sint i 0\n'
            'sint limit 4\n'
            'flag loop\n'
            'ifvv sint i < limit\n'
            'tcon prtv sint i\n'
            'tcon incr i\n'
            'ifvv sint i < limit\n'
            'tcon prt> ,\n'
            'tcon jmp> loop\n'
            'nl<>\n',
            '0,1,2,3\n',
        ),
        (
            'prt> noise\n'
            'clr>\n'
            'sstr a hello\n'
            'sstr b hello\n'
            'ifvv sstr a == b\n'
            'nl<>\n'
            'tcon prt> BAD\n'
            'fcon prt> reset_ok\n'
            'nl<>\n',
            '\n'
            'reset_ok\n',
        ),
        (
            'sstr msg Agony\n'
            'sint x 5\n'
            'decr x\n'
            'decr x\n'
            'jmp> skip_target\n'
            'prt> NEVER\n'
            'flag skip_target_full\n'
            'prtv sstr msg\n'
            'prt> :\n'
            'prtv sint x\n'
            'nl<>\n',
            'Agony:3\n',
        ),
        (
            emit_agony('line1 "q" \\b\n__INSERT_TABLE__\t!\n').replace(D, 'OK'),
            'line1 "q" \\b\nOK\t!\n',
        ),
    ],
}

bad = {
    'scripta82021': 'echo $missing_var;\n',
    'purrscript82021': 'MR\nmeow("no treat")\nPR\n',
    'kraken82021': 'fn main() -> int {\n    let x: int = "wrong";\n    0;\n}\n',
    'foxvc82021': 'lock x = 5\nshift x = 6\n',
    'cvmpp82021': 'func f(a) { return a; }\nprint(f(1, 2));\n',
    'agony82021': 'sint bad abc\n',
}


def register(reg):
    reg(
        'scripta82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_scripta82021.js'],
        tests['scripta82021'],
        'https://github.com/trafficinc/scripta',
    )
    reg(
        'purrscript82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_purrscript82021.js'],
        tests['purrscript82021'],
        'https://github.com/FelineFantasy/PurrScript',
    )
    reg(
        'kraken82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_kraken82021.js'],
        tests['kraken82021'],
        'https://github.com/kraken-lang/kraken',
    )
    reg(
        'foxvc82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_foxvc82021.js'],
        tests['foxvc82021'],
        'https://github.com/AnayUpadhyay-all/FoxVC',
    )
    reg(
        'cvmpp82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_cvmpp82021.js'],
        tests['cvmpp82021'],
        'https://github.com/UC505/CVM_plus_plus',
    )
    reg(
        'agony82021',
        'qjs',
        ['--std', '--script', '/tools/exp82021a_agony82021.js'],
        tests['agony82021'],
        'https://github.com/furduk/AgonyWinforms',
    )
