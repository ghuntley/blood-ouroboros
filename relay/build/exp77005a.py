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


def _escape_wa_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'func main {\nprint("' + _escape_wa_str(left) + D + _escape_wa_str(right) + '")\n}\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'walang77005': ['Wa-lang', 'WebAssembly-targeted Go-inspired statically typed language (func, global, :struct, #wa:operator, pointers, for/range) / QuickJS WASI'],
}

wrap = {'walang77005': emit}

tests = {
    'walang77005': [
        (
            'import "fmt"\n\n'
            'global year: i32 = 2023\n\n'
            'func main {\n'
            '    println("hello, Wa!")\n'
            '    println(add(40, 2), year)\n'
            '    fmt.Println(1+1)\n'
            '}\n\n'
            'func add(a: i32, b: i32) => i32 {\n'
            '    return a+b\n'
            '}\n',
            'hello, Wa!\n42 2023\n2\n',
        ),
        (
            'func main {\n'
            '    for n := 2; n <= 30; n = n + 1 {\n'
            '        isPrime: int = 1\n'
            '        for i := 2; i*i <= n; i = i + 1 {\n'
            '            if x := n % i; x == 0 {\n'
            '                isPrime = 0\n'
            '            }\n'
            '        }\n'
            '        if isPrime != 0 {\n'
            '            println(n)\n'
            '        }\n'
            '    }\n'
            '}\n',
            '2\n3\n5\n7\n11\n13\n17\n19\n23\n29\n',
        ),
        (
            '#wa:operator + MyInt_add\n'
            'type MyInt :struct {\n'
            '    V: int\n'
            '}\n\n'
            'func MyInt_add(x, y: MyInt) => int {\n'
            '    return x.V + y.V\n'
            '}\n\n'
            'func main {\n'
            '    x1 := MyInt{V: 100}\n'
            '    x2 := MyInt{V: 42}\n'
            '    i, j := 42, 2701\n'
            '    p := &i\n'
            '    *p = 21\n'
            '    p = &j\n'
            '    *p = *p / 37\n'
            '    println(x1 + x2, i, j)\n'
            '}\n',
            '142 21 73\n',
        ),
        (
            'func sum(nums: ...int) {\n'
            '    print("sum=")\n'
            '    total := 0\n'
            '    for _, num := range nums {\n'
            '        total += num\n'
            '    }\n'
            '    switch total {\n'
            '    case 10:\n'
            '        println(total)\n'
            '    default:\n'
            '        println(0)\n'
            '    }\n'
            '}\n\n'
            'func main {\n'
            '    i := 1\n'
            '    i++\n'
            '    sum(i, 3, 5)\n'
            '}\n',
            'sum=10\n',
        ),
    ],
}

bad = {
    'walang77005': 'func main {\n    println(undeclared_var + 1)\n}\n',
}


def register(reg):
    reg(
        'walang77005',
        'qjs',
        ['--std', '--script', '/tools/exp77005a_walang77005.js'],
        tests['walang77005'],
        'https://pldb.io/concepts/wa.html',
    )
