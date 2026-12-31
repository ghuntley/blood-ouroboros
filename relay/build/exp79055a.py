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


def _escape_c_double(s, escape_dollar=False):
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
        elif escape_dollar and c == '$':
            out.append('\\$')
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


def emit_lox2(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'print("' + _escape_c_double(left, escape_dollar=True)
        + '" + "' + D + '" + "'
        + _escape_c_double(right, escape_dollar=True) + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_ayc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'print("' + _escape_c_double(left)
        + '" + "' + D + '" + "'
        + _escape_c_double(right) + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_redblue(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'print "' + _escape_c_double(left)
        + '" + "' + D + '" + "'
        + _escape_c_double(right) + '"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_molang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'dikhao("' + _escape_c_double(left)
        + '" + "' + D + '" + "'
        + _escape_c_double(right) + '")\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'lox279055': ['Lox2', 'HallofFamer Lox2 superset (val/var, classes, traits, lambdas, string interpolation, try/catch) / QuickJS WASI'],
    'ayc79055': ['ayc', 'PThorpe92 Ayc typed-Go-like toy language (def, let, if/else, while, recursion, print) / QuickJS WASI'],
    'redblue79055': ['redblue', 'authorss81 Redblue English-like language (set, say/print, for each, object, try/catch, test/expect) / QuickJS WASI'],
    'molang79055': ['MoLang', 'abhiraj-ku MoLang Hindi-keyword toy language (yaha, dikhao, arithmetic precedence, unary ops) / QuickJS WASI'],
}

wrap = {
    'lox279055': emit_lox2,
    'ayc79055': emit_ayc,
    'redblue79055': emit_redblue,
    'molang79055': emit_molang,
}

tests = {
    'lox279055': [
        (
            'trait Tag { tag() { return "lox2" } }\n'
            'class Base {\n'
            '    __init__(name: String) { this.name = name }\n'
            '    greet() { return "hi " + this.name }\n'
            '}\n'
            'class Sub extends Base with Tag {\n'
            '    __init__(name: String, n: Int) { super.__init__(name); this.n = n }\n'
            '    greet() { return "${super.greet()}#${this.n}:${this.tag()}" }\n'
            '}\n'
            'val obj = Sub("ada", 7)\n'
            'println(obj.greet())\n',
            'hi ada#7:lox2\n',
        ),
        (
            'var total = 0\n'
            'for (val i in 1..5) {\n'
            '    if (i == 3) continue\n'
            '    total = total + i\n'
            '}\n'
            'var msg = ""\n'
            'try {\n'
            '    throw Exception("boom")\n'
            '} catch (e) {\n'
            '    msg = e.message\n'
            '} finally {\n'
            '    msg = msg + ":done"\n'
            '}\n'
            'println("${total}:${msg}")\n',
            '12:boom:done\n',
        ),
        (
            'fun makeAdder(k: Int) {\n'
            '    return { |x| return x + k }\n'
            '}\n'
            'val add5 = makeAdder(5)\n'
            'val xs = [add5(1), add5(2)]\n'
            'val d = ["a": 10, "b": nil]\n'
            'val v = d["b"] ?? 99\n'
            'println("${xs[0]}-${xs[1]}-${v}")\n',
            '6-7-99\n',
        ),
    ],
    'ayc79055': [
        (
            'def fib(n: int) -> int {\n'
            '    if (n <= 1) {\n'
            '        return n\n'
            '    }\n'
            '    return fib(n - 1) + fib(n - 2)\n'
            '}\n'
            'println(fib(8))\n',
            '21\n',
        ),
        (
            'def fizz(n: int, acc: int) -> int {\n'
            '    if (acc == 0) { return 0 }\n'
            '    if ((n % 3) == 0 && (n % 5) == 0) {\n'
            '        print("FB,")\n'
            '    } else if ((n % 3) == 0) {\n'
            '        print("F,")\n'
            '    } else if ((n % 5) == 0) {\n'
            '        print("B,")\n'
            '    } else {\n'
            '        print(n)\n'
            '        print(",")\n'
            '    }\n'
            '    return fizz(n + 1, acc - 1)\n'
            '}\n'
            'fizz(1, 6)\n',
            '1,2,F,4,B,F,',
        ),
        (
            'let x: int = 2 + 3 * 4\n'
            'let y = (2 + 3) * 4\n'
            'let z = -(-5)\n'
            'while (x > 10) {\n'
            '    x = x - 2\n'
            '}\n'
            'println(x + y + z)\n',
            '35\n',
        ),
    ],
    'redblue79055': [
        (
            'set total to 0\n'
            'for each n in [1, 2, 3, 4]\n'
            '    if n is 2 then\n'
            '        skip\n'
            '    end\n'
            '    set total to total + n\n'
            'end\n'
            'say total\n',
            '8\n',
        ),
        (
            'test "division by zero is caught"\n'
            '    set caught to no\n'
            '    try\n'
            '        say 1 / 0\n'
            '    catch err\n'
            '        set caught to yes\n'
            '    end\n'
            '    expect caught to be yes\n'
            'end\n'
            'say "recovered"\n',
            'recovered\n',
        ),
        (
            'object Animal\n'
            '    has name = "anon"\n'
            '    to speak()\n'
            '        give back text.uppercase(self.name)\n'
            '    end\n'
            'end\n'
            'object Dog extends Animal\n'
            '    to greet(prefix)\n'
            '        give back prefix + ":" + self.speak()\n'
            '    end\n'
            'end\n'
            'set d to Dog("rex")\n'
            'say d.greet("hi")\n',
            'hi:REX\n',
        ),
    ],
    'molang79055': [
        (
            '// precedence test\n'
            'yaha x = 2 + 3 * 4\n'
            'yaha y = (2 + 3) * 4\n'
            'dikhao(x)\n'
            'dikhao(",")\n'
            'dikhao(y)\n',
            '14,20',
        ),
        (
            'yaha a = -5\n'
            'yaha b = --5\n'
            'yaha c = 2 * -3\n'
            'dikhao(a + b + c)\n',
            '-6',
        ),
        (
            'yaha s1 = "Mo"\n'
            'yaha s2 = "Lang"\n'
            'dikhao(s1 + s2 + "!")\n',
            'MoLang!',
        ),
    ],
}

bad = {
    'lox279055': 'val x = 1\nx = 2\n',
    'ayc79055': 'let x: int = 10\nprint(missing_var)\n',
    'redblue79055': 'test "failing expectation"\n    expect 1 + 1 to be 3\nend\n',
    'molang79055': 'yaha x = 10\ndikhao(x / 0)\n',
}

REFS = {
    'lox279055': 'https://github.com/HallofFamer/Lox2',
    'ayc79055': 'https://github.com/PThorpe92/ayc',
    'redblue79055': 'https://github.com/authorss81/redblue',
    'molang79055': 'https://github.com/abhiraj-ku/MoLang',
}


def register(reg):
    for k in ('lox279055', 'ayc79055', 'redblue79055', 'molang79055'):
        reg(
            k,
            'qjs',
            ['--std', '--script', f'/tools/exp79055a_{k}.js'],
            tests[k],
            REFS[k],
        )
