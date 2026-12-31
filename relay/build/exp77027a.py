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


def _escape_dq_str(s):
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


def emit_hina(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'io.write("' + _escape_dq_str(left) + '" .. "' + D + '" .. "' + _escape_dq_str(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_arble(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = '"' + _escape_dq_str(left) + '".."' + D + '".."' + _escape_dq_str(right) + '"\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_jiyu(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '#clang_import """ #include <stdio.h> """;\n'
        'func main() {\n'
        '    printf("%s%s%s", "' + _escape_dq_str(left) + '", "' + D + '", "' + _escape_dq_str(right) + '");\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'hina77027': ['Hina', 'Mark Hina Lua-compiled language (named expression scopes, =>, try/else, object:extend) / QuickJS WASI'],
    'arble77027': ['ARBLE', 'ARBLE Lua golfing extension (implicit oneliner IO, callable dispatch, equa helpers) / QuickJS WASI'],
    'jiyu77027': ['jiyu', 'Josh Huelsman jiyu systems language (#clang_import, func @metaprogram, structs, multiline strings) / QuickJS WASI'],
}

wrap = {
    'hina77027': emit_hina,
    'arble77027': emit_arble,
    'jiyu77027': emit_jiyu,
}

tests = {
    'hina77027': [
        (
            'let x = {\n'
            '    let a = 4;\n'
            '    let b = 5;\n'
            '    => a + b;\n'
            '};\n'
            'print(x);\n'
            'print({\n'
            '    print({\n'
            '        return [\n'
            '            <1> => "A",\n'
            '            <2> => "B"\n'
            '        ];\n'
            '    });\n'
            '});\n',
            '9\nB\nA\n',
        ),
        (
            'let vec = object:extend();\n'
            'vec.new = (x, y) :=> {\n'
            '    self.x, self.y = x, y;\n'
            '};\n'
            'vec.__tostring = () :=> "(" .. self.x .. ", " .. self.y .. ")";\n'
            'let v = vec(3, 4);\n'
            'let bad = 123;\n'
            'let fallback = try bad() else 42;\n'
            'print(v, fallback);\n',
            '(3, 4)\t42\n',
        ),
        (
            'let s = 0;\n'
            'from 1 -> 6 by 1 with i {\n'
            '    if i == 4, continue;\n'
            '    s = s + i;\n'
            '};\n'
            'io.write("sum=" .. s);\n',
            'sum=17',
        ),
    ],
    'arble77027': [
        (
            '"Hello, World!"',
            'Hello, World!',
        ),
        (
            'sum(range(1, 10)) .. ":" .. prod({2, 3, 4})',
            '55:24',
        ),
        (
            'local function fib(n)\n'
            '    if n <= 1 then return n end\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            'end\n'
            'local out = {}\n'
            'for i = 1, 6 do\n'
            '    table.insert(out, tostring(fib(i)))\n'
            'end\n'
            'io.write(table.concat(out, ","))\n',
            '1,1,2,3,5,8',
        ),
    ],
    'jiyu77027': [
        (
            '#clang_import """\n'
            '#include <stdio.h>\n'
            '""";\n'
            'func @metaprogram main(argc: int32, argv: **uint8) {\n'
            '    printf("Hello, Sailor!\\n");\n'
            '    var file = fopen("myfile.txt", "wb");\n'
            '    fwrite("Hello, Pilot!\\n".data, 1, 14, file);\n'
            '    fclose(file);\n'
            '}\n',
            'Hello, Sailor!\n',
        ),
        (
            '#clang_import """ #include <stdio.h> """;\n'
            'func fib(n: int32) -> int32 {\n'
            '    if n <= 1 { return n; }\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'func main() {\n'
            '    printf("fib=%d\\n", fib(7));\n'
            '}\n',
            'fib=13\n',
        ),
        (
            'struct Pair { a: int32; b: int32; }\n'
            'func main() {\n'
            '    var p = Pair();\n'
            '    p.a = 10;\n'
            '    p.b = 32;\n'
            '    var msg = """ok""";\n'
            '    printf("%s:%d\\n", msg.data, p.a + p.b + msg.length);\n'
            '}\n',
            'ok:44\n',
        ),
    ],
}

bad = {
    'hina77027': 'let x = <1> {\n};\n',
    'arble77027': 'local = ;\n',
    'jiyu77027': 'func helper() { printf("no main\\n"); }\n',
}


def register(reg):
    reg(
        'hina77027',
        'qjs',
        ['--std', '--script', '/tools/exp77027a_hina77027.js'],
        tests['hina77027'],
        'github.com/markpwns1/hina',
    )
    reg(
        'arble77027',
        'qjs',
        ['--std', '--script', '/tools/exp77027a_arble77027.js'],
        tests['arble77027'],
        'github.com/TehFlaminTaco/ARBLE',
    )
    reg(
        'jiyu77027',
        'qjs',
        ['--std', '--script', '/tools/exp77027a_jiyu77027.js'],
        tests['jiyu77027'],
        'github.com/machinamentum/jiyu',
    )
