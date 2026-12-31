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


def emit_saha(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'function main() int {\n'
        '    print(text = "' + _escape_dq_str(left) + D + _escape_dq_str(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_aquascript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'write "' + _escape_dq_str(left) + D + _escape_dq_str(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'saha79008': ['saha', 'Statically-typed OOP language (function, behavior, class/implements, generics, keyword args) / QuickJS WASI'],
    'aquascript79008': ['aquascript', 'Statically-typed procedural language (id: expr, functions, if/else, for, write) / QuickJS WASI'],
}

wrap = {
    'saha79008': emit_saha,
    'aquascript79008': emit_aquascript,
}

tests = {
    'saha79008': [
        (
            'function main() int {\n'
            '    print_line("Hello world!");\n'
            '    return 0;\n'
            '}\n',
            'Hello world!\n',
        ),
        (
            'behavior Runnable {\n'
            '    run() Result<int, str>;\n'
            '}\n'
            'class Application {\n'
            '    implements Runnable;\n'
            '    pub prop app_name\'str;\n'
            '    pub method run() Result<int, str> {\n'
            '        print_line(text = self->getRunMessage());\n'
            '        var ret\'Result<int, str> = new Result<int, str>();\n'
            '        ret->succeed(value = 0);\n'
            '        return ret;\n'
            '    }\n'
            '    method getRunMessage() str {\n'
            '        return "Hello from " + self->app_name;\n'
            '    }\n'
            '}\n'
            'function handle_run_result(result\'Result<int, str>) int {\n'
            '    if (result->isSuccess()) {\n'
            '        return result->unwrap();\n'
            '    } else {\n'
            '        print_line(text = result->unwrap());\n'
            '        return 1;\n'
            '    }\n'
            '}\n'
            'function main() int {\n'
            '    var app\'Runnable = new Application(app_name = "TestApp");\n'
            '    return handle_run_result(result = app->run());\n'
            '}\n',
            'Hello from TestApp\n',
        ),
        (
            'class Box<T> {\n'
            '    prop val\'T;\n'
            '    pub method get() T {\n'
            '        return self->val;\n'
            '    }\n'
            '}\n'
            'function sum_to(int\'n) int {\n'
            '    var acc\'int = 0;\n'
            '    var i\'int = 1;\n'
            '    while (i <= n) {\n'
            '        acc = acc + i;\n'
            '        i = i + 1;\n'
            '    }\n'
            '    return acc;\n'
            '}\n'
            'function main() int {\n'
            '    var b\'Box<int> = new Box<int>(val = sum_to(n = 5));\n'
            '    if (b->get() == 15) {\n'
            '        print(text = "ok:15");\n'
            '    } else {\n'
            '        print(text = "fail");\n'
            '    }\n'
            '    return 0;\n'
            '}\n',
            'ok:15',
        ),
    ],
    'aquascript79008': [
        (
            'factorial: (x) {\n'
            '    if (x < 2) {\n'
            '        return 1;\n'
            '    }\n'
            '    return x * factorial(x - 1);\n'
            '}\n'
            'write factorial(5);\n',
            '120',
        ),
        (
            'the_bigger: (x, y) {\n'
            '    if (x > y) {\n'
            '        return x;\n'
            '    } else {\n'
            '        return y;\n'
            '    }\n'
            '}\n'
            'write the_bigger(5, 6.5);\n',
            '6.5',
        ),
        (
            'say_hello: (name) {\n'
            '    return "Hello, " + name + "!";\n'
            '}\n'
            '/* count with break and boolean ops */\n'
            'g: true;\n'
            'h: !g;\n'
            'for (i: 1; i < 10 and (g or h); i++) {\n'
            '    if (i = 4) {\n'
            '        break;\n'
            '    }\n'
            '    write i;\n'
            '}\n'
            'write ":" + say_hello("Petter");\n',
            '123:Hello, Petter!',
        ),
    ],
}

bad = {
    'saha79008': (
        'function hello(int\'value) int {\n'
        '    print(text = value);\n'
        '    return 1;\n'
        '}\n'
        'function main() int {\n'
        '    return hello(value = 42);\n'
        '}\n'
    ),
    'aquascript79008': (
        'a: 3;\n'
        'a: "type change disallowed";\n'
        'write a;\n'
    ),
}


def register(reg):
    reg(
        'saha79008',
        'qjs',
        ['--std', '--script', '/tools/exp79008a_saha79008.js'],
        tests['saha79008'],
        'github.com/rask/saha',
    )
    reg(
        'aquascript79008',
        'qjs',
        ['--std', '--script', '/tools/exp79008a_aquascript79008.js'],
        tests['aquascript79008'],
        'github.com/davidsonbrsilva/aquascript',
    )
