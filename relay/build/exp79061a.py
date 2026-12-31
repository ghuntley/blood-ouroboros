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


def emit_aument(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_sword(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'import "std/io"\n\n'
        'func main() !int {\n'
        '    try io.Printf("{}", "' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


def emit_tulparlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'str t = "' + _escape_c_double(left) + D + _escape_c_double(right) + '";\nprint(t);\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_pyrow(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = "(lambda: (print('" + _escape_py_str(left) + D + _escape_py_str(right) + "', end=''),))()\n"
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'aument79061': ['aument', 'Aument dynamically-typed scripting language (func, let, if/else, while, arrays, print) / QuickJS WASI'],
    'sword79061': ['sword', 'Sword compiled systems language (mut/:=, scope/spawn, chunks, enum/switch, defer, io.Printf) / QuickJS WASI'],
    'tulparlang79061': ['TulparLang', 'TulparLang statically-typed language (int/str/json/struct/enum, match, multi-return, try/finally) / QuickJS WASI'],
    'pyrow79061': ['The-Py-Row-programming-language', 'Py-Row single-line Python subset ((lambda: (...))(), walrus :=, memory dict, comprehension loops) / CPython WASI'],
}

wrap = {
    'aument79061': emit_aument,
    'sword79061': emit_sword,
    'tulparlang79061': emit_tulparlang,
    'pyrow79061': emit_pyrow,
}

tests = {
    'aument79061': [
        (
            'func fib(n) {\n    if n <= 1 {\n        return n;\n    }\n    return fib(n - 1) + fib(n - 2);\n}\nprint fib(10);\nprint "\\n";\n',
            '55\n',
        ),
        (
            'let i = 1;\nlet s = 0;\nwhile i <= 5 {\n    if i % 2 == 1 {\n        s = s + i;\n    } else {\n        s = s + i * 2;\n    }\n    i = i + 1;\n}\nprint "sum=" + s + "\\n";\n',
            'sum=21\n',
        ),
        (
            'func dot2(a, b) {\n    return a[0] * b[0] + a[1] * b[1];\n}\nlet u = [3, 4];\nlet v = [5, -2];\nprint dot2(u, v);\n',
            '7',
        ),
    ],
    'sword79061': [
        (
            'import "std/io"\n\nfunc square(xs []i64, mut out []i64) {\n    for i in 0..out.len {\n        out[i] = xs[i] * xs[i]\n    }\n}\n\nfunc main() !int {\n    mut src := [8]i64{1, 2, 3, 4, 5, 6, 7, 8}\n    mut dst := [8]i64{0, 0, 0, 0, 0, 0, 0, 0}\n    scope {\n        for off, part in dst.chunks(4) {\n            spawn square(src[off..off+part.len], part)\n        }\n    }\n    try io.Printf("sq={} sum={}\\n", dst[7], dst[0] + dst[7])\n    return 0\n}\n',
            'sq=64 sum=65\n',
        ),
        (
            'import "std/io"\n\nenum Mode { Fast, Safe }\n\nfunc main() !int {\n    m := Mode.Safe\n    mut tag := "fast"\n    switch m {\n    case Mode.Fast:\n        tag = "fast"\n    case Mode.Safe:\n        tag = "safe"\n    }\n    try io.Printf("{} workers, {.1}ms each\\n", 8, 12.5)\n    try io.Printf("mode={}\\n", tag)\n    return 0\n}\n',
            '8 workers, 12.5ms each\nmode=safe\n',
        ),
        (
            'import "std/io"\n\nfunc fact(n i64) i64 {\n    if n <= 1 {\n        return 1\n    }\n    return n * fact(n - 1)\n}\n\nfunc main() !int {\n    defer io.Printf("done\\n")\n    try io.Printf("5!={}\\n", fact(5))\n    return 0\n}\n',
            '5!=120\ndone\n',
        ),
    ],
    'tulparlang79061': [
        (
            'enum Screen { MENU, GAME, PAUSED = 5, SETTINGS }\nfunc square(int n): int { return n * n; }\nScreen s = Screen.PAUSED;\nstr lbl = match s { Screen.MENU => "menu", _ => "other" };\nint acc = 0;\nfor (int i = 1; i <= 4; i++) { acc = acc + square(i); }\nprint(lbl + ":" + toString(acc) + "\\n");\n',
            'other:30\n',
        ),
        (
            'json user = {"name": "Ali", "address": {"city": "Istanbul"}};\nstruct Vec2 { int x; int y; }\nVec2 v = { x: 3, y: 4 };\nprint(user.address.city + ":" + toString(v.x * v.x + v.y * v.y));\n',
            'Istanbul:25',
        ),
        (
            'func pair(int a, int b): (int, int) { return a + b, a * b; }\nint s, p = pair(6, 7);\nstr fin = "";\ntry { print(upper("ok") + ":"); } finally { fin = toString(s) + "," + toString(p); }\nprint(fin + "\\n");\n',
            'OK:13,42\n',
        ),
    ],
    'pyrow79061': [
        (
            "(lambda: (memory := {'foo': lambda mem: (mem.update({'bar': 'hi'}), print(mem['bar'])), 'bar': 'Hello, World!'}, memory['foo'](memory)))()\n",
            'hi\n',
        ),
        (
            "(lambda: (s := 0, [s := s + (i * 2 if i % 2 == 0 else i) for i in range(6)], print(s, end='')))()\n",
            '21',
        ),
        (
            "(lambda: (memory := {'count': 0, 'acc': 1, 'while': lambda condition, code: __import__('functools').reduce(lambda a, b: code(), iter(condition, False))}, memory['while'](lambda: memory['count'] < 5, lambda: (memory.update({'acc': memory['acc'] * (memory['count'] + 1), 'count': memory['count'] + 1}))), print(memory['acc'])))()\n",
            '120\n',
        ),
    ],
}

bad = {
    'aument79061': 'func broken(x) { return x + ; }\nprint broken(1);\n',
    'sword79061': 'import "std/io"\nfunc main() !int {\n    x := 1\n    x = 2\n    try io.Printf("{}\\n", x)\n    return 0\n}\n',
    'tulparlang79061': 'int x = "not_an_int";\nprint(x);\n',
    'pyrow79061': 'def f():\n    return 1;\nprint(f())\n',
}


def register(reg):
    reg(
        'aument79061',
        'qjs',
        ['--std', '--script', '/tools/exp79061a_aument79061.js'],
        tests['aument79061'],
        'github.com/aument-lang/aument',
    )
    reg(
        'sword79061',
        'qjs',
        ['--std', '--script', '/tools/exp79061a_sword79061.js'],
        tests['sword79061'],
        'github.com/swordlang/sword',
    )
    reg(
        'tulparlang79061',
        'qjs',
        ['--std', '--script', '/tools/exp79061a_tulparlang79061.js'],
        tests['tulparlang79061'],
        'github.com/hamer1818/TulparLang',
    )
    reg(
        'pyrow79061',
        'python',
        ['-B', '/tools/exp79061a_pyrow79061.py'],
        tests['pyrow79061'],
        'github.com/NadavHR/The-Py-Row-programming-language',
    )
