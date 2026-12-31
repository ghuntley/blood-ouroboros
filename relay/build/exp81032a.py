D = '__INSERT_TABLE__'


class Source(str):
    pass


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


def _escape_c_str(s):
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
        elif c == '\x07':
            out.append('\\a')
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
        + "'))\n"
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


def emit_bluebird(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'function main() is print("' + _escape_c_str(left) + D + _escape_c_str(right) + '"); end main;\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_piccodescript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('PiccodeScript IO::println wrapper requires a trailing newline')
    body = raw[:-1]
    left, right = body.split(D)
    prog = 'import std.io\nmain :: () = IO::println("' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'bluebird81032': [
        'bluebird',
        'Ada/C++-inspired strongly typed imperative language (range types, constant, while/if, recursion) / QuickJS WASI',
    ],
    'piccodescript81032': [
        'PiccodeScript',
        'Functional scripting language (import std.io, :: functions, default args, when/is/else, := bindings) / QuickJS WASI',
    ],
}

wrap = {
    'bluebird81032': emit_bluebird,
    'piccodescript81032': emit_piccodescript,
}

tests = {
    'bluebird81032': [
        (
            'type Positive is range 1 thru 20;\n'
            'function main() is\n'
            '    let n: Positive := 1;\n'
            '    while n <= 15 do\n'
            '        if n mod 15 = 0 do\n'
            '            print("fizzbuzz");\n'
            '        else if n mod 3 = 0 do\n'
            '            print("fizz");\n'
            '        else if n mod 5 = 0 do\n'
            '            print("buzz")\n'
            '        else\n'
            '            print_num(n);\n'
            '        end if;\n'
            '        print(" ");\n'
            '        n := n + 1;\n'
            '    end while;\n'
            'end main;\n',
            '1 2 fizz 4 buzz fizz 7 8 fizz buzz 11 fizz 13 14 fizzbuzz ',
        ),
        (
            'function main() is\n'
            '    let original_amt: Dalmation_Count := 96;\n'
            '    let puppy_amt: Dalmation_Count := 5;\n'
            '    let total: Dalmation_Count := original_amt + puppy_amt;\n'
            '    let bonus: constant Integer := fib(8);\n'
            '    print_num(Integer(total) + bonus);\n'
            'end main;\n'
            'type Dalmation_Count is range 1 upto 102;\n'
            'function fib(n: Integer) -> Integer is\n'
            '    if n <= 1 do\n'
            '        return n;\n'
            '    else\n'
            '        return fib(n - 1) + fib(n - 2);\n'
            '    end if;\n'
            'end fib;\n',
            '122',
        ),
        (
            'let offset: Integer := 6;\n'
            'function sum_arr(xs: [Integer]) -> Integer is\n'
            '    let i: Integer := 0;\n'
            '    let acc: Integer := 0;\n'
            '    while i < len(xs) do\n'
            '        acc := acc + xs[i];\n'
            '        i := i + 1;\n'
            '    end while;\n'
            '    return acc + offset;\n'
            'end sum_arr;\n'
            'function main() is\n'
            '    let nums: [Integer] := {3, 7, 15};\n'
            '    let ch: Character := \'A\';\n'
            '    print(ch);\n'
            '    print(":");\n'
            '    print_num(sum_arr(nums));\n'
            'end main;\n',
            'A:31',
        ),
    ],
    'piccodescript81032': [
        (
            'import std.io\n'
            'fact :: (x=1) =\n'
            '  when x {\n'
            '    is 0 -> 1\n'
            '    is 1 -> 1\n'
            '    else -> x * fact(x - 1)\n'
            '  }\n'
            'result := fact(5)\n'
            'base := fact()\n'
            'IO::println(result, base)\n',
            '120 1\n',
        ),
        (
            'import std.io\n'
            'gcd :: (a, b) =\n'
            '  when b {\n'
            '    is 0 -> a\n'
            '    else -> gcd(b, a % b)\n'
            '  }\n'
            'main :: () = {\n'
            '  g := gcd(48, 18);\n'
            '  v := 20 + 22;\n'
            '  IO::println("gcd=" + g + " val=" + v)\n'
            '}\n',
            'gcd=6 val=42\n',
        ),
        (
            'import std.io\n'
            'classify :: (n) =\n'
            '  when n {\n'
            '    is 0, 1 -> "small"\n'
            '    else -> if n > 50 "big" else "mid"\n'
            '  }\n'
            'arr := [10, 20, 30]\n'
            'total := arr[0] + arr[1] + arr[2]\n'
            'IO::println(total, classify(total))\n',
            '60 big\n',
        ),
    ],
}

bad = {
    'bluebird81032': (
        'type Dalmation_Count is range 1 thru 101;\n'
        'function main() is\n'
        '    let original_amt: Dalmation_Count := 96;\n'
        '    let pupp_amt2: Integer := 5;\n'
        '    let new_amt2: Dalmation_Count := original_amt + pupp_amt2;\n'
        'end main;\n'
    ),
    'piccodescript81032': (
        'main :: () = IO::println("missing import")\n'
    ),
}


def register(reg):
    reg(
        'bluebird81032',
        'qjs',
        ['--std', '--script', '/tools/exp81032a_bluebird81032.js'],
        tests['bluebird81032'],
        'https://github.com/csb6/bluebird',
    )
    reg(
        'piccodescript81032',
        'qjs',
        ['--std', '--script', '/tools/exp81032a_piccodescript81032.js'],
        tests['piccodescript81032'],
        'https://github.com/SolarisStudio/PiccodeScript',
    )
