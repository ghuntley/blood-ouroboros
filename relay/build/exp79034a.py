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


def emit_wrench(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_bleach(raw):
    assert raw.count(D) == 1 and raw.isascii()
    if not raw.endswith('\n'):
        raise ValueError('Bleach print statement requires a trailing newline')
    body = raw[:-1]
    left, right = body.split(D)
    prog = 'print "' + _escape_c_str(left) + D + _escape_c_str(right) + '";\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_dietcoke(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'fn main() = print("' + _escape_c_str(left) + D + _escape_c_str(right) + '")\n'
    res = Source(prog)
    res.raw = raw
    return res


def _bf2_emit_lit(s):
    if not s:
        return ''
    parts = []
    idx = 0
    while idx < len(s):
        hit = s.find("''", idx)
        if hit == -1:
            seg = s[idx:]
            idx = len(s)
        else:
            seg = s[idx:hit + 1]
            idx = hit + 1
        parts.append("P+''" + seg[::-1] + "''" + '"(' + '"X' + "'>" + ')"' + 'P-')
    return ''.join(parts)


def emit_brainfunge2(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        _bf2_emit_lit(left)
        + "''" + D + "''"
        + '"(P+"X)"'
        + "X('>P-)X"
        + _bf2_emit_lit(right)
        + '\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'wrench79034': ['wrench', 'C-like embedded scripting language (var, struct, switch, functions, arrays) / QuickJS WASI'],
    'bleach79034': ['Bleach', 'Educational OOP/functional language (let, function, class, inherits, lambda, std::io) / QuickJS WASI'],
    'dietcoke79034': ['diet-coke', 'Koka-inspired functional language with Hindley-Milner type & effect inference / QuickJS WASI'],
    'brainfunge279034': ['BrainFunge2', 'Two-character opcode tape + string-queue esolang / QuickJS WASI'],
}

wrap = {
    'wrench79034': emit_wrench,
    'bleach79034': emit_bleach,
    'dietcoke79034': emit_dietcoke,
    'brainfunge279034': emit_brainfunge2,
}

tests = {
    'wrench79034': [
        (
            'print("Hello World!\\n");\n'
            'for (var i = 0; i < 10; i++) {\n'
            '    print(i);\n'
            '}\n'
            'print("\\n");\n',
            'Hello World!\n0123456789\n',
        ),
        (
            'function step(n) {\n'
            '    var acc = 0;\n'
            '    var i = 0;\n'
            '    do {\n'
            '        switch (i % 3) {\n'
            '            case 0: acc += 10; break;\n'
            '            case 1: acc += 2; break;\n'
            '            default: acc += 1;\n'
            '        }\n'
            '        i++;\n'
            '    } while (i < n);\n'
            '    return acc;\n'
            '}\n'
            'print(step(5));\n',
            '25',
        ),
        (
            'struct Pt { x; y; }\n'
            'function fib(n) {\n'
            '    if (n <= 1) return n;\n'
            '    return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'var p = new Pt();\n'
            'p.x = fib(7);\n'
            'p.y = [3, 5, 8];\n'
            'print(p.x + p.y[1]);\n',
            '18',
        ),
    ],
    'bleach79034': [
        (
            'function fibonacci(n) {\n'
            '    if (n <= 0) {\n'
            '        return 0;\n'
            '    } elif (n == 1) {\n'
            '        return 1;\n'
            '    } else {\n'
            '        return fibonacci(n - 1) + fibonacci(n - 2);\n'
            '    }\n'
            '}\n'
            'let n = 10;\n'
            'let result = fibonacci(n);\n'
            'std::io::print("The", n, "th Fibonacci number is:", result);\n',
            'The 10 th Fibonacci number is: 55\n',
        ),
        (
            'class Shape {\n'
            '    method init(name) { self.name = name; }\n'
            '    method area() { return 0; }\n'
            '    method describe() { return "This is a " + self.name; }\n'
            '}\n'
            'class Rect inherits Shape {\n'
            '    method init(w, h) {\n'
            '        super.init("Rect");\n'
            '        self.w = w;\n'
            '        self.h = h;\n'
            '    }\n'
            '    method area() { return self.w * self.h; }\n'
            '}\n'
            'let r = Rect(4, 6);\n'
            'std::io::print(r.describe(), "area:", r.area(), "pow:", std::math::pow(2, 5));\n',
            'This is a Rect area: 24 pow: 32\n',
        ),
        (
            'let fn = lambda -> (x) { return x > 2 ? x * 10 : x; };\n'
            'let sum = 0;\n'
            'for (let i = 0; i < 6; i = i + 1) {\n'
            '    if (i == 1) { continue; }\n'
            '    if (i == 5) { break; }\n'
            '    sum = sum + fn(i);\n'
            '}\n'
            'let k = 0;\n'
            'do {\n'
            '    sum = sum + 1;\n'
            '    k = k + 1;\n'
            '} while (k < 2);\n'
            'print sum;\n',
            '74\n',
        ),
    ],
    'dietcoke79034': [
        (
            'fn fact(x) =\n'
            '  if x < 0 then\n'
            '    error "undefined"\n'
            '  else if x == 0 then\n'
            '    1\n'
            '  else\n'
            '    x * fact(x - 1)\n'
            'fn main() = {\n'
            '  println(show(fact(5)));\n'
            '  println(show(fact(10)))\n'
            '}\n',
            '120\n3628800\n',
        ),
        (
            'type double :: num -> num\n'
            'let double = x => x + x\n'
            'let sumTo = fix f => n => if n <= 0 then 0 else n + f(n - 1)\n'
            'fn main() = {\n'
            '  let a = double(21);\n'
            '  let b = sumTo(6);\n'
            '  let c = catch(u => error "boom", msg => msg);\n'
            '  print(show(a));\n'
            '  print(":");\n'
            '  print(show(b));\n'
            '  print(":");\n'
            '  println(c)\n'
            '}\n',
            '42:21:boom\n',
        ),
        (
            'fn trace(x) = ({ println(show(x)); x })\n'
            'fn main() = {\n'
            '  let ok = (3 /= 4) && !(false || false);\n'
            '  if ok then trace(14) else 0;\n'
            '  print(show(inject(7 * 6)))\n'
            '}\n',
            '14\n42',
        ),
    ],
    'brainfunge279034': [
        (
            "''\n!dlroW olleH''\"(\"X'>)\"\n",
            'Hello World!\n',
        ),
        (
            'X+X+X+X+X+X+'
            'X(X-P+X+X+X+X+X+X+X+P-)X'
            'P+9>X+X+X+F>\n',
            '422d',
        ),
        (
            'X+' * 65 + 'XEP+EXX+X"X+X""X\'>"X\'>P+XE--X+\'>\n',
            'BC',
        ),
    ],
}

bad = {
    'wrench79034': 'var x = ; print(x);\n',
    'bleach79034': 'while (true) print 1;\n',
    'dietcoke79034': 'fn main() = 1 + true\n',
    'brainfunge279034': "''unterminated\n",
}


def register(reg):
    reg(
        'wrench79034',
        'qjs',
        ['--std', '--script', '/tools/exp79034a_wrench79034.js'],
        tests['wrench79034'],
        'https://github.com/jingoro2112/wrench',
    )
    reg(
        'bleach79034',
        'qjs',
        ['--std', '--script', '/tools/exp79034a_bleach79034.js'],
        tests['bleach79034'],
        'https://github.com/vmmc2/Bleach',
    )
    reg(
        'dietcoke79034',
        'qjs',
        ['--std', '--script', '/tools/exp79034a_dietcoke79034.js'],
        tests['dietcoke79034'],
        'https://github.com/aatxe/diet-coke',
    )
    reg(
        'brainfunge279034',
        'qjs',
        ['--std', '--script', '/tools/exp79034a_brainfunge279034.js'],
        tests['brainfunge279034'],
        'https://esolangs.org/wiki/BrainFunge2',
    )
