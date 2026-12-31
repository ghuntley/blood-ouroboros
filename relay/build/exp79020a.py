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


def emit_maxc(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if right.endswith('\n'):
        prog = 'println("' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '");\n'
    else:
        prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_oko(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    if right.endswith('\n'):
        body = 'io::println("' + _escape_c_double(left) + D + _escape_c_double(right[:-1]) + '");\n'
    else:
        body = 'io::print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source('import io;\n' + body)
    res.raw = raw
    return res


labels = {
    'maxc79020': ['maxc', 'k-mrm maxc statically-typed scripting language (def, let, for-in, [N; V], UFCS, math@sqrt) / QuickJS WASI'],
    'okolang79020': ['oko-lang', 'tixonochekAscended oko-lang dynamic scripting language (:=, =, mod::fn, fun closures, while, for) / QuickJS WASI'],
}

wrap = {
    'maxc79020': emit_maxc,
    'okolang79020': emit_oko,
}

tests = {
    'maxc79020': [
        (
            'println("Hello, World!");\n',
            'Hello, World!\n',
        ),
        (
            'for s in ["morning", "evening", "night"] {\n'
            '  println "Good ", s;\n'
            '}\n',
            'Good morning\nGood evening\nGood night\n',
        ),
        (
            'def fibo(n: int): int {\n'
            '  if n <= 1 {\n'
            '    return n;\n'
            '  }\n'
            '  return fibo(n - 2) + fibo(n - 1);\n'
            '}\n'
            '10.fibo().println();\n'
            '12.fibo.println;\n',
            '55\n144\n',
        ),
        (
            'use math@sqrt;\n'
            'let n = 16.0;\n'
            'let arr = [4; 7];\n'
            'println(n.sqrt, " ", arr[2]);\n',
            '4 7\n',
        ),
    ],
    'okolang79020': [
        (
            'import io;\n'
            'import tu;\n'
            'if ("") {\n'
            '  io::println("Steak");\n'
            '} elif ([]) {\n'
            '  io::println("Trophy");\n'
            '} elif (tu::getNil()) {\n'
            '  io::println("Cat");\n'
            '} elif (1) {\n'
            '  io::println("Omega");\n'
            '} else {\n'
            '  io::println("Princess");\n'
            '}\n',
            'Omega\n',
        ),
        (
            'import io;\n'
            'j := 1;\n'
            'while (j <= 3) {\n'
            '  io::println(j);\n'
            '  j += 1;\n'
            '}\n'
            'items := ["Apple", "Pear"];\n'
            'for (el) (items) {\n'
            '  io::println(el);\n'
            '}\n',
            '1\n2\n3\nApple\nPear\n',
        ),
        (
            'import io;\n'
            'import stru;\n'
            'import arru;\n'
            'fun outer(a, b) {\n'
            '  fun inner(c) {\n'
            '    return a + b + c;\n'
            '  }\n'
            '  return inner(5);\n'
            '}\n'
            'parts := stru::split("x,y,z", ",");\n'
            'io::println(outer(2, 3), arru::join(parts, "-"));\n',
            '10 x-y-z\n',
        ),
    ],
}

bad = {
    'maxc79020': (
        'def add(a: int, b: int): int {\n'
        '  return a + b;\n'
        '}\n'
        'println(add(1, "two"));\n'
    ),
    'okolang79020': (
        'import io;\n'
        'msg := "Hello, World!";\n'
        'msg = -0.13;\n'
        'io::println(msg);\n'
    ),
}


def register(reg):
    reg(
        'maxc79020',
        'qjs',
        ['--std', '--script', '/tools/exp79020a_maxc79020.js'],
        tests['maxc79020'],
        'github.com/k-mrm/maxc',
    )
    reg(
        'okolang79020',
        'qjs',
        ['--std', '--script', '/tools/exp79020a_okolang79020.js'],
        tests['okolang79020'],
        'github.com/tixonochekAscended/oko-lang',
    )
