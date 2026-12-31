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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_csml(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('{{', '\\{{')
    er = _escape_c_double(right).replace('{{', '\\{{')
    prog = 'start:\n  say "' + el + D + er + '"\n  goto end\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_fluxon(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "print('" + _escape_py_str(left) + D + _escape_py_str(right) + "')\n"
    res = Source(prog)
    res.raw = raw
    return res


def emit_mapal(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'fn main() {\n    "' + _escape_c_double(left) + D + _escape_c_double(right) + '" -> print;\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_henrylang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_tiro(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('$', '\\$')
    er = _escape_c_double(right).replace('$', '\\$')
    prog = 'import std;\nfunc main() {\n    std.print("' + el + D + er + '");\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_ovum(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fun Main(args: StringArray): Int {\n'
        '    sys::Print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'csml81001': [
        'csml-engine',
        'CSML conversational chatbot language (start:/known: steps, say, remember/do, if/else, while/foreach, fn, goto, {{expr}} interpolation) / QuickJS WASI',
    ],
    'fluxon81001': [
        'fluxon',
        'Fluxon scripting language (x = ..., &x variable access, :: context calls, def functions, if/while/for expression blocks, print) / QuickJS WASI',
    ],
    'mapal81001': [
        'mapal',
        'Mapal categorical dataflow language (fn main/generic fns, -> pipelines, iota, map, fold, -true->/-false-> branches, print/println) / QuickJS WASI',
    ],
    'henrylang81001': [
        'henrylang',
        'henrylang immutable functional language (:= bindings, |params| closures, type-dispatched overloading, custom type structs, a to b ranges, reduce/all/@filter) / QuickJS WASI',
    ],
    'tiro81001': [
        'tiro',
        'Tiro dynamic scripting language (import std;, func main, const/var, tuple destructuring, expression if/else, while/for, string interpolation, std.print) / QuickJS WASI',
    ],
    'ovum81001': [
        'OvumLanguage',
        'Ovum statically typed OOP/functional language (fun Main, pure fun, class/interface/call, val/var, := copy assign, is/as/?:, sys::Print) / QuickJS WASI',
    ],
}

wrap = {
    'csml81001': emit_csml,
    'fluxon81001': emit_fluxon,
    'mapal81001': emit_mapal,
    'henrylang81001': emit_henrylang,
    'tiro81001': emit_tiro,
    'ovum81001': emit_ovum,
}

tests = {
    'csml81001': [
        (
            'start:\n'
            '  remember user = "Ada"\n'
            '  if (missing_flag) {\n'
            '    goto skip\n'
            '  } else {\n'
            '    goto known\n'
            '  }\n'
            'skip:\n'
            '  say "unreachable"\n'
            '  goto end\n'
            'known:\n'
            '  say "hi {{user}}!"\n'
            '  goto end\n',
            'hi Ada!',
        ),
        (
            'fn fib(n) {\n'
            '  if (n <= 1) return n\n'
            '  return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'start:\n'
            '  do items = [2, 4, 6]\n'
            '  do total = 0\n'
            '  foreach (x in items) {\n'
            '    total += x\n'
            '  }\n'
            '  say "fib6=" + fib(6) + ",sum=" + total\n'
            '  goto end\n',
            'fib6=8,sum=12',
        ),
        (
            'start:\n'
            '  remember acc = 0\n'
            '  remember k = 1\n'
            '  goto loop\n'
            'loop:\n'
            '  while (k <= 10) {\n'
            '    remember acc = acc + k\n'
            '    remember k = k + 1\n'
            '  }\n'
            '  goto done\n'
            'done:\n'
            '  say "acc={{acc}}\\n"\n'
            '  goto end\n',
            'acc=55\n',
        ),
    ],
    'fluxon81001': [
        (
            'x = 1\n'
            'y = 2\n'
            'def sq(n) = &n * &n\n'
            "print(&x + &y * 3)\n"
            "print(' sq=' + str(sq(5)))\n",
            '7 sq=25',
        ),
        (
            'total = 0\n'
            'for i in range(1, 6) {\n'
            '    total += &i\n'
            '}\n'
            'best = if &total > 10 {\n'
            '    &total * 2\n'
            '} else {\n'
            '    &total\n'
            '}\n'
            "print('sum=' + str(&total) + ';max=' + str(&best))\n",
            'sum=15;max=30',
        ),
        (
            "n = 'Fluxon' :: length()\n"
            "joined = [10, 20, 30] :: join('-')\n"
            "print(str(&n) + ':' + &joined)\n",
            '6:10-20-30',
        ),
    ],
    'mapal81001': [
        (
            'fn softmax<n>(scores: [f32; n]) -> [f32; n] {\n'
            '    n -> iota -> positions;\n'
            '    (scores[0], positions) -> fold {\n'
            '        top, i -> (scores[i] > top) -> {\n'
            '            -true-> scores[i];\n'
            '            -false-> top;\n'
            '        }\n'
            '    } -> largest;\n'
            '    positions -> map {\n'
            '        i -> scores[i] - largest -> exp\n'
            '    } -> weights;\n'
            '    (0.0, positions) -> fold {\n'
            '        sum, i -> sum + weights[i]\n'
            '    } -> total;\n'
            '    positions -> map {\n'
            '        i -> weights[i] / total\n'
            '    } -> ret;\n'
            '}\n'
            'fn main() {\n'
            '    [1.0, 2.0, 3.0, 4.0] -> softmax -> probabilities;\n'
            '    probabilities[3] -> print;\n'
            '}\n',
            '0.6439143',
        ),
        (
            'fn sum_squares<n>(xs: [f32; n]) -> f32 {\n'
            '    n -> iota -> positions;\n'
            '    positions -> map {\n'
            '        i -> xs[i] * xs[i]\n'
            '    } -> sq;\n'
            '    (0, sq) -> fold {\n'
            '        acc, v -> acc + v\n'
            '    } -> ret;\n'
            '}\n'
            'fn main() {\n'
            '    [1, 2, 3, 4, 5] -> sum_squares -> println;\n'
            '}\n',
            '55\n',
        ),
        (
            'fn main() {\n'
            '    [2, 4, 5, 10] -> map {\n'
            '        x -> (x > 5) -> {\n'
            '            -true-> x * 2;\n'
            '            -false-> x + 10;\n'
            '        }\n'
            '    } -> print;\n'
            '}\n',
            '[12, 14, 15, 20]',
        ),
    ],
    'henrylang81001': [
        (
            'is_prime := |n: Int| {\n'
            '    if n = 2 { true }\n'
            '    else {\n'
            '        sqrt_n := int(sqrt(float(n))) + 1\n'
            '        all(|p: Int| { mod(n, p) != 0 } -> 2 to sqrt_n)\n'
            '    }\n'
            '}\n'
            'print(@filter(is_prime, 2 to 20))\n',
            '[2, 3, 5, 7, 11, 13, 17, 19]',
        ),
        (
            'Complex := type { re: Float, im: Float }\n'
            'norm2 := |z: Complex| {\n'
            '    z.re * z.re + z.im * z.im\n'
            '}\n'
            'z := Complex(3.0, 4.0)\n'
            'mysum := |iter: Iter(Int)| {\n'
            '    reduce(|acc, x| { acc + x }, iter, 0)\n'
            '}\n'
            'print("sum=" + str(mysum(1 to 5)) + ",n2=" + str(int(norm2(z))))\n',
            'sum=15,n2=25',
        ),
        (
            'pow := |a: Str, b: Int| {\n'
            '    reduce(|acc: Str, _: Int| { acc + a }, 1 to b, "")\n'
            '}\n'
            'pow := |a: Int, b: Int| {\n'
            '    reduce(|acc: Int, _: Int| { acc * a }, 1 to b, 1)\n'
            '}\n'
            'func_sum := |f: Func, g: Func, x: Int| {\n'
            '    f(x) + g(x)\n'
            '}\n'
            'r := func_sum(|x: Int| { x + 1 }, |x: Int| { x + 2 }, 1)\n'
            'print(pow("Hi", 3) + ":" + str(pow(2, 3)) + ":" + str(r))\n',
            'HiHiHi:8:5',
        ),
    ],
    'tiro81001': [
        (
            'import std;\n'
            'func fibonacci(i) {\n'
            '    if i <= 1 {\n'
            '        return i;\n'
            '    }\n'
            '    var a = 0;\n'
            '    var b = 1;\n'
            '    while i >= 2 {\n'
            '        (a, b) = (b, a + b);\n'
            '        i -= 1;\n'
            '    }\n'
            '    return b;\n'
            '}\n'
            'func main() {\n'
            '    const res = fibonacci(10);\n'
            '    std.print("fib(10)=${res}");\n'
            '}\n',
            'fib(10)=55',
        ),
        (
            'import std;\n'
            'func main() {\n'
            '    var out = "";\n'
            '    for var i = 1; i <= 15; i += 1 {\n'
            '        const message = if i % 15 == 0 {\n'
            '            "FizzBuzz";\n'
            '        } else if i % 3 == 0 {\n'
            '            "Fizz";\n'
            '        } else if i % 5 == 0 {\n'
            '            "Buzz";\n'
            '        } else {\n'
            '            "$i";\n'
            '        };\n'
            '        if i > 1 {\n'
            '            out += ",";\n'
            '        }\n'
            '        out += message;\n'
            '    }\n'
            '    std.print(out);\n'
            '}\n',
            '1,2,Fizz,4,Buzz,Fizz,7,8,Fizz,Buzz,11,Fizz,13,14,FizzBuzz',
        ),
        (
            'import std;\n'
            'func main() {\n'
            '    var arr = [];\n'
            '    var total = 0;\n'
            '    for var i = 1; i <= 10; i += 1 {\n'
            '        if i % 2 == 1 {\n'
            '            continue;\n'
            '        }\n'
            '        if i > 8 {\n'
            '            break;\n'
            '        }\n'
            '        arr.append(i);\n'
            '        total += i;\n'
            '    }\n'
            '    std.print("len=${arr.size()},sum=$total");\n'
            '}\n',
            'len=4,sum=20',
        ),
    ],
    'ovum81001': [
        (
            'pure fun Fib(n: int): int {\n'
            '    if (n <= 1) return n\n'
            '    val fib1: int = Fib(n - 1)\n'
            '    val fib2: int = Fib(n - 2)\n'
            '    return fib1 + fib2\n'
            '}\n'
            'fun Main(args: StringArray): Int {\n'
            '    var i: int = 1\n'
            '    while (i <= 5) {\n'
            '        sys::Print(Int(i).ToString() + " ")\n'
            '        i = i + 1\n'
            '    }\n'
            '    sys::Print("fib=" + Int(Fib(5)).ToString())\n'
            '    return 0\n'
            '}\n',
            '1 2 3 4 5 fib=5',
        ),
        (
            'interface ICalculator {\n'
            '    fun Calculate(a: Int, b: Int): Int\n'
            '}\n'
            'class Adder implements ICalculator {\n'
            '    public override fun Calculate(a: Int, b: Int): Int {\n'
            '        return a + b\n'
            '    }\n'
            '}\n'
            'class Multiplier implements ICalculator {\n'
            '    public override fun Calculate(a: Int, b: Int): Int {\n'
            '        return a * b\n'
            '    }\n'
            '}\n'
            'pure fun ProcessNumbers(calc: ICalculator, numbers: IntArray): int {\n'
            '    var result: int = 0\n'
            '    for (num in numbers) {\n'
            '        val calcResult: Int = calc.Calculate(num, 2)\n'
            '        result = result + calcResult\n'
            '    }\n'
            '    return result\n'
            '}\n'
            'fun Main(args: StringArray): int {\n'
            '    val numbers: IntArray = IntArray(3)\n'
            '    numbers[0] := 5\n'
            '    numbers[1] := 10\n'
            '    numbers[2] := 15\n'
            '    val adder: ICalculator = Adder()\n'
            '    val multiplier: ICalculator = Multiplier()\n'
            '    val s: int = ProcessNumbers(adder, numbers)\n'
            '    val p: int = ProcessNumbers(multiplier, numbers)\n'
            '    sys::Print("Sum=" + Int(s).ToString() + ",Prod=" + Int(p).ToString())\n'
            '    return 0\n'
            '}\n',
            'Sum=36,Prod=60',
        ),
        (
            'interface CustomFunctional {\n'
            '    call(a: Int?, b: Int?): Int\n'
            '}\n'
            'class DefinedFunctional {\n'
            '    public var Multiplier: Int\n'
            '    public fun DefinedFunctional(multiplier: Int): DefinedFunctional {\n'
            '        this.Multiplier = multiplier\n'
            '        return this\n'
            '    }\n'
            '    public call(secondMultiplier: Int): Int = fun(secondMultiplier: Int): Int {\n'
            '        return Multiplier * secondMultiplier\n'
            '    }\n'
            '}\n'
            'val AddNullable: CustomFunctional = pure fun(a: Int?, b: Int?): Int {\n'
            '    val aVal: int = a ?: 0\n'
            '    val bVal: int = b ?: 0\n'
            '    return Int(aVal + bVal)\n'
            '}\n'
            'fun Main(args: StringArray): Int {\n'
            '    val v: int = AddNullable(20, DefinedFunctional(-3)(2))\n'
            '    sys::Print("ok:" + Int(v).ToString())\n'
            '    return 0\n'
            '}\n',
            'ok:14',
        ),
    ],
}

bad = {
    'csml81001': 'start:\n  goto nonexistent_step\n',
    'fluxon81001': 'print(&missing_variable + 1)\n',
    'mapal81001': 'fn main() {\n    missing_var -> println;\n}\n',
    'henrylang81001': 'x := 1\nx := 2\n',
    'tiro81001': 'import std;\nfunc main() {\n    const x = 1;\n    x = 2;\n}\n',
    'ovum81001': 'fun Main(args: StringArray): Int {\n    val x: int = 1\n    x = 2\n    return 0\n}\n',
}


def register(reg):
    reg(
        'csml81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_csml81001.js'],
        tests['csml81001'],
        'https://github.com/CSML-by-Clevy/csml-engine',
    )
    reg(
        'fluxon81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_fluxon81001.js'],
        tests['fluxon81001'],
        'https://github.com/TabooLib/fluxon',
    )
    reg(
        'mapal81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_mapal81001.js'],
        tests['mapal81001'],
        'https://github.com/LessComplexity/mapal',
    )
    reg(
        'henrylang81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_henrylang81001.js'],
        tests['henrylang81001'],
        'https://github.com/quevivasbien/henrylang',
    )
    reg(
        'tiro81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_tiro81001.js'],
        tests['tiro81001'],
        'https://github.com/mbeckem/tiro',
    )
    reg(
        'ovum81001',
        'qjs',
        ['--std', '--script', '/tools/exp81001a_ovum81001.js'],
        tests['ovum81001'],
        'https://github.com/Ovum-Programming-Language/OvumLanguage',
    )
