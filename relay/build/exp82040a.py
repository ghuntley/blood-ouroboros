D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_omni(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    el = _escape_c_double(left).replace('${', '\\${')
    er = _escape_c_double(right).replace('${', '\\${')
    prog = (
        'import std\n'
        'func main():int {\n'
        '    std.io.print("' + el + D + er + '")\n'
        '    return 0\n'
        '}\n'
    )
    return _make_source(raw, prog)


def emit_optic(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'function main() {\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '}\n'
    )
    return _make_source(raw, prog)


def emit_baralang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('BaraLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = (
        'chol bara\n'
        'bol bara("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        'tham bara\n'
    )
    return _make_source(raw, prog)


def emit_foolangc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    cap = max(33554432, len(raw) + 65536)
    prog = (
        f'byte[{cap}] buf = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
        'int n = 0;\n'
        'loop {\n'
        '    if buf[n] == 0 {\n'
        '        break;\n'
        '    }\n'
        '    n = n + 1;\n'
        '}\n'
        '@syscall(1, 1, &buf, n, 0, 0, 0);\n'
        '@exit(0);\n'
    )
    return _make_source(raw, prog)


def emit_inths(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'int main() {\n'
        '    printStr("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    return _make_source(raw, prog)


labels = {
    'omni82040': [
        'omni',
        'OmniLang statically typed language (func, let/var, struct, enum, closures, try/catch, ${...} interpolation, std.io) / QuickJS WASI',
    ],
    'optic82040': [
        'optic-language',
        'Optic systems language (function -> ret, int/array[int], if/else, while, .size(), print) / QuickJS WASI',
    ],
    'baralang82040': [
        'BaraLang',
        'BaraLang Bengali-inspired indentation language (chol/tham bara, dhor, bol, jodi, jotokhon, proti, kaj, mone rakh) / QuickJS WASI',
    ],
    'foolangc82040': [
        'foolangc',
        'FooLangC compiled systems language (func, int/byte/pointers/struct, zero-fill byte[N], loop, @syscall/@exit) / QuickJS WASI',
    ],
    'inths82040': [
        'interpreterHaskell',
        'Instrumented C-like language (int/bool/string, arrays, nested funcs, printStr, count/get read_cost/write_cost/op cost) / QuickJS WASI',
    ],
}

wrap = {
    'omni82040': emit_omni,
    'optic82040': emit_optic,
    'baralang82040': emit_baralang,
    'foolangc82040': emit_foolangc,
    'inths82040': emit_inths,
}

tests = {
    'omni82040': [
        (
            'import std\n'
            'struct Point { x: int, y: int }\n'
            'enum Status { OK, ERR }\n'
            'func dbl(x: int): int => x * 2\n'
            'func main(): int {\n'
            '    let p = Point{ x: 3, y: 4 }\n'
            '    let factor = 5\n'
            '    let scale = |v: int| v * factor\n'
            '    let st = Status.OK\n'
            '    std.io.println("sum=${dbl(p.x) + scale(p.y)} st=${st}")\n'
            '    return 0\n'
            '}\n',
            'sum=26 st=Status.OK\n',
        ),
        (
            'import std\n'
            'func main(): int {\n'
            '    let nums: array<int> = [10, 20, 30]\n'
            '    var acc = 0\n'
            '    for item in nums { acc += item }\n'
            '    for i: int = 0; i < 4; i++ { acc += i }\n'
            '    let g = std.math.gcd(48, 72)\n'
            '    let f = std.math.factorial(5)\n'
            '    std.io.println("${acc}:${g}:${f}")\n'
            '    return 0\n'
            '}\n',
            '66:24:120\n',
        ),
        (
            'import std\n'
            'func risky(x: int): int {\n'
            '    if x < 0 { throw "neg" }\n'
            '    return (x & 0b1100) | (x ^ 0b0011)\n'
            '}\n'
            'func main(): int {\n'
            '    try {\n'
            '        std.io.print(std.int_to_string(risky(10)) + ":")\n'
            '        risky(-1)\n'
            '    } catch (e) {\n'
            '        std.io.print(e)\n'
            '    } finally {\n'
            '        std.io.print(":done")\n'
            '    }\n'
            '    return 0\n'
            '}\n',
            '9:neg:done',
        ),
    ],
    'optic82040': [
        (
            'function fibonacci(n: int) -> int {\n'
            '    if n <= 1 {\n'
            '        return n\n'
            '    }\n'
            '    return fibonacci(n - 1) + fibonacci(n - 2)\n'
            '}\n'
            'function main() {\n'
            '    println(fibonacci(7))\n'
            '}\n',
            '13\n',
        ),
        (
            'function binary_search(arr: array[int], x: int) -> int {\n'
            '    int low = 0\n'
            '    int high = arr.size() - 1\n'
            '    while (low <= high) {\n'
            '        int mid = low + (high - low) / 2\n'
            '        if arr[mid] == x {\n'
            '            return mid\n'
            '        }\n'
            '        if arr[mid] < x {\n'
            '            low = mid + 1\n'
            '        } else {\n'
            '            high = mid - 1\n'
            '        }\n'
            '    }\n'
            '    return -1\n'
            '}\n'
            'function main() {\n'
            '    array[int] xs = [2, 5, 8, 12, 16]\n'
            '    print(binary_search(xs, 12))\n'
            '    print(":")\n'
            '    print(binary_search(xs, 9))\n'
            '}\n',
            '3:-1',
        ),
        (
            'function main() {\n'
            '    int a = 15\n'
            '    int b = 4\n'
            '    if a > b && b != 0 {\n'
            '        print(a / b)\n'
            '        print(" ")\n'
            '        print(a % b)\n'
            '    }\n'
            '}\n',
            '3 3',
        ),
    ],
    'baralang82040': [
        (
            'chol bara\n'
            'mone rakh kaj bara fib(n):\n'
            '    jodi bara (n <= 1):\n'
            '        niye cho bara n\n'
            '    nahole bara:\n'
            '        niye cho bara fib(n - 1) + fib(n - 2)\n'
            'bol bara(fib(10), Ki re bara(5), Ki re bara(thik bara), olobdho bara)\n'
            'tham bara\n',
            '55 Purno Sonkha Satyabhash olobdho bara\n',
        ),
        (
            'chol bara\n'
            'dhor bara nums = [1, 2, 3]\n'
            'nums e dhoka bara(10)\n'
            'nums theke ber koro bara(2)\n'
            'dhor bara s = 0\n'
            'proti i er jonno bara jokhon i in (0 theke 10 dhap 2):\n'
            '    dhor bara s += i\n'
            'dhor bara a, b = 4, 9\n'
            'dhor bara a, b = b, a\n'
            'bol bara(Doirgho bara(nums), nums[2], s, a, b)\n'
            'tham bara\n',
            '3 10 20 9 4\n',
        ),
        (
            'chol bara\n'
            'kaj bara greet(name, greeting="Hi"):\n'
            '    niye cho bara greeting + " " + name\n'
            'chesta kor bara:\n'
            '    chure mar bara("bad")\n'
            'dhore fel bara (err):\n'
            '    bol bara(greet("Sam"), err, 5 > 3 ebong 2 > 1)\n'
            'tham bara\n',
            'Hi Sam bad thik bara\n',
        ),
    ],
    'foolangc82040': [
        (
            'func print(int ptr, int size) {\n'
            '    @syscall(1, 1, ptr, size, 0, 0, 0);\n'
            '}\n'
            'struct foo {\n'
            '    int a;\n'
            '    int b;\n'
            '}\n'
            'func bar(int arg0, struct foo arg1, struct foo* arg2) = int {\n'
            '    return arg0 + arg1.a + arg2.b;\n'
            '}\n'
            'struct foo e = 0;\n'
            'e.a = 12;\n'
            'e.b = 30;\n'
            'int res = bar(23, e, &e);\n'
            'byte[2] out = \\0;\n'
            'out[0] = res;\n'
            'out[1] = 10;\n'
            'print(&out, 2);\n'
            '@exit(0);\n',
            'A\n',
        ),
        (
            'byte[8] a = 0x1122334455667788;\n'
            'byte[10] z = \\0;\n'
            'byte[4] msg = "OK:";\n'
            'if a[0] == 0x88 and a[7] == 0x11 and z[9] == 0 {\n'
            '    msg[3] = 89;\n'
            '} else {\n'
            '    msg[3] = 78;\n'
            '}\n'
            '@syscall(1, 1, &msg, 4, 0, 0, 0);\n'
            '@exit(0);\n',
            'OK:Y',
        ),
        (
            'int i = 0;\n'
            'int acc = 0;\n'
            'loop {\n'
            '    i = i + 1;\n'
            '    if not (i < 10) {\n'
            '        break;\n'
            '    } elif i == 4 and 1 == 1 {\n'
            '        continue;\n'
            '    } else {\n'
            '        acc = acc + i;\n'
            '    }\n'
            '}\n'
            'byte[3] buf = \\0;\n'
            'buf[0] = 48 + (acc / 10);\n'
            'buf[1] = 48 + (acc % 10);\n'
            'buf[2] = 10;\n'
            '@syscall(1, 1, &buf, 3, 0, 0, 0);\n'
            '@exit(0);\n',
            '41\n',
        ),
    ],
    'inths82040': [
        (
            'int x = 0, a = 0, counter = 0;\n'
            'count x read_cost 1 with counter;\n'
            'a = x + x;\n'
            'print(counter);\n',
            '2\n',
        ),
        (
            'int counter = 0;\n'
            'count < cost 2 + 2 with counter;\n'
            'if (3 < 2) {\n'
            '    print("what?");\n'
            '}\n'
            'print(get cost <);\n'
            'print(counter);\n',
            '4\n4\n',
        ),
        (
            'int fact(int n) {\n'
            '    if (n <= 1) return 1;\n'
            '    return n * fact(n - 1);\n'
            '}\n'
            'int main() {\n'
            '    int grid[2][3];\n'
            '    grid[1][2] = fact(5);\n'
            '    int w = 0;\n'
            '    int k = 0;\n'
            '    count k write_cost 2 with w;\n'
            '    for (int i = 0; i < 3; i = i + 1) {\n'
            '        k = k + 1;\n'
            '    }\n'
            '    printInt(grid[1][2]);\n'
            '    printStr(":");\n'
            '    printInt(w);\n'
            '    return 0;\n'
            '}\n',
            '120:6',
        ),
    ],
}

bad = {
    'omni82040': 'import std\nfunc main(): int { std.io.println(missing_var) return 0 }\n',
    'optic82040': 'function main() { print(undefined_ident) }\n',
    'baralang82040': 'chol bara\nbol bara(missing_var)\ntham bara\n',
    'foolangc82040': 'int x = missing_sym;\n@exit(0);\n',
    'inths82040': 'int main() { printInt(missing_var); return 0; }\n',
}


def register(reg):
    reg(
        'omni82040',
        'qjs',
        ['--std', '--script', '/tools/exp82040a_omni82040.js'],
        tests['omni82040'],
        'https://github.com/omni-lang/omni',
    )
    reg(
        'optic82040',
        'qjs',
        ['--std', '--script', '/tools/exp82040a_optic82040.js'],
        tests['optic82040'],
        'https://github.com/levtcode/optic-language',
    )
    reg(
        'baralang82040',
        'qjs',
        ['--std', '--script', '/tools/exp82040a_baralang82040.js'],
        tests['baralang82040'],
        'https://github.com/opsonusdh/BaraLang',
    )
    reg(
        'foolangc82040',
        'qjs',
        ['--std', '--script', '/tools/exp82040a_foolangc82040.js'],
        tests['foolangc82040'],
        'https://github.com/liona24/foolangc',
    )
    reg(
        'inths82040',
        'qjs',
        ['--std', '--script', '/tools/exp82040a_inths82040.js'],
        tests['inths82040'],
        'https://github.com/mikipacman/interpreterHaskell',
    )
