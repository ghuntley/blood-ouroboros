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


def _emit_basic09_chunk(s):
    lines = []
    buf = []

    def flush():
        if buf:
            lines.append('PRINT "' + ''.join(buf).replace('"', '""') + '";')
            buf.clear()

    for ch in s:
        o = ord(ch)
        if 32 <= o <= 126:
            buf.append(ch)
            if len(buf) >= 8192:
                flush()
        else:
            flush()
            lines.append('PRINT CHR$(%d);' % o)
    flush()
    return '\n'.join(lines)


def emit_basic09(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = [_emit_basic09_chunk(left), 'PRINT "' + D + '";', _emit_basic09_chunk(right)]
    prog = '\n'.join(p for p in parts if p) + '\nEND\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_dragon(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'show("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_huwcode(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    res = Source(prog)
    res.raw = raw
    return res


def emit_owenlang(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'namespace Relay\n\n'
        'function main\n'
        '    output i32\n'
        '    print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
        '    return 0\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'basic097700': [
        'BASIC09',
        'Microware/Motorola OS-9 structured BASIC09 (PROCEDURE/PARAM/RUN, TYPE/DIM, IF/ENDIF, LOOP/EXITIF/ENDLOOP, PRINT) / QuickJS WASI',
    ],
    'dragon77000': [
        'Dragon',
        'Aavesh Jilani Dragon dynamic OOP/imperative language (class, func, new, this, show/showln) / QuickJS WASI',
    ],
    'huwcode77000': [
        'HuwCode',
        'Huw Pritchard HuwCode scoped imperative scripting language (function, double, string, associative arrays, print) / QuickJS WASI',
    ],
    'owenlang77000': [
        'owen-lang',
        'Paw Moller owen-lang systems language (namespace, function/output/end, print, typed procedures) / QuickJS WASI',
    ],
}

wrap = {
    'basic097700': emit_basic09,
    'dragon77000': emit_dragon,
    'huwcode77000': emit_huwcode,
    'owenlang77000': emit_owenlang,
}

tests = {
    'basic097700': [
        (
            'PROCEDURE main\n'
            '  DIM x, sum: INTEGER\n'
            '  sum := 0\n'
            '  FOR x = 1 TO 5\n'
            '    sum := sum + x\n'
            '  NEXT x\n'
            '  IF sum > 10 THEN\n'
            '    PRINT "sum=" ; sum\n'
            '  ELSE\n'
            '    PRINT "small"\n'
            '  ENDIF\n'
            'END\n',
            'sum=15\n',
        ),
        (
            'TYPE employee_record=name:STRING;number(2):INTEGER;former:BOOLEAN\n'
            'DIM employees(3):employee_record\n'
            'employees(2).name="Bob"\n'
            'employees(2).number(1):=42\n'
            'employees(2).former:=TRUE\n'
            'PRINT employees(2).name; ":"; employees(2).number(1); ":"; employees(2).former;\n',
            'Bob:42:TRUE',
        ),
        (
            'DIM a, i: INTEGER\n'
            'a := 3\n'
            'RUN double_it(a)\n'
            'i := 0\n'
            'LOOP\n'
            '  i := i + 1\n'
            '  EXITIF i > 3 THEN PRINT a;\n'
            '  a := a + 1\n'
            'ENDLOOP\n'
            'END\n'
            'PROCEDURE double_it\n'
            '  PARAM n\n'
            '  n := n * 2\n'
            'END\n',
            '9',
        ),
    ],
    'dragon77000': [
        (
            'class Animal {\n'
            '  func init(name) {\n'
            '    this.name = name;\n'
            '  }\n'
            '  func speak() {\n'
            '    showln(this.name, "speaks");\n'
            '  }\n'
            '}\n'
            'animal = new Animal("Dragon");\n'
            'animal.speak();\n',
            'Dragon speaks\n',
        ),
        (
            'func fib(n) {\n'
            '  if (n <= 1) { return n; }\n'
            '  return fib(n - 1) + fib(n - 2);\n'
            '}\n'
            'vals = [];\n'
            'for (i = 0; i < 6; i += 1) {\n'
            '  push(vals, fib(i));\n'
            '}\n'
            'show(vals);\n',
            '[0, 1, 1, 2, 3, 5]',
        ),
        (
            'func makeAdder(base) {\n'
            '  return func(x) { return base + x; };\n'
            '}\n'
            'add10 = makeAdder(10);\n'
            'show(add10(7), add10(25));\n',
            '17 35',
        ),
    ],
    'huwcode77000': [
        (
            'function fac(n)\n'
            '{\n'
            '    return facRec(1, n);\n'
            '}\n'
            'function facRec(acc, n)\n'
            '{\n'
            '    if (n < 2)\n'
            '    {\n'
            '        return acc;\n'
            '    }\n'
            '    return facRec(n * acc, n - 1);\n'
            '}\n'
            'print(fac(14));\n',
            '87178291200',
        ),
        (
            'arr = {"a": 10, "b": 20};\n'
            'arr["c"] = arr["a"] + arr["b"];\n'
            'x = 1;\n'
            'function shadowTest(x) {\n'
            '    x = x + 5;\n'
            '    return x;\n'
            '}\n'
            'y = shadowTest(3);\n'
            'println(arr["c"], "-", x, "-", y);\n',
            '30-1-8\n',
        ),
        (
            's = "huwcode";\n'
            'out = "";\n'
            'for (i = length(s) - 1; i >= 0; i--) {\n'
            '    out += substr(s, i, 1);\n'
            '}\n'
            'print(out);\n',
            'edocwuh',
        ),
    ],
    'owenlang77000': [
        (
            '// Hello World from owen-lang\n'
            'namespace Hello.Owen\n\n'
            'function main\n'
            '    output i32\n'
            '    print("Hello World\\n")\n'
            '    return 0\n'
            'end\n',
            'Hello World\n',
        ),
        (
            'namespace Math.Test\n\n'
            'function sumRange(n: i32)\n'
            '    output i32\n'
            '    let acc: i32 = 0\n'
            '    for i = 1 to n\n'
            '        if i % 2 == 0 then\n'
            '            acc += i\n'
            '        end\n'
            '    end\n'
            '    return acc\n'
            'end\n\n'
            'function main\n'
            '    output i32\n'
            '    print("even_sum=", sumRange(10))\n'
            '    return 0\n'
            'end\n',
            'even_sum=30',
        ),
        (
            'namespace Mem.Buf\n\n'
            'function main\n'
            '    output i32\n'
            '    let buf = alloc(4)\n'
            '    buf[0] = 7\n'
            '    buf[1] = 11\n'
            '    let k = 0\n'
            '    while k < 2\n'
            '        print(buf[k], ":")\n'
            '        k += 1\n'
            '    end\n'
            '    free(buf)\n'
            '    return 0\n'
            'end\n',
            '7:11:',
        ),
    ],
}

bad = {
    'basic097700': 'IF 1 = 1 THEN\n  PRINT "missing endif"\n',
    'dragon77000': 'show(undefined_symbol);\n',
    'huwcode77000': 'print("unterminated;\n',
    'owenlang77000': 'namespace Bad\nfunction helper\n    output i32\n    return 1\nend\n',
}


def register(reg):
    reg(
        'basic097700',
        'qjs',
        ['--std', '--script', '/tools/exp77000a_basic097700.js'],
        tests['basic097700'],
        'https://en.wikipedia.org/wiki/BASIC09',
    )
    reg(
        'dragon77000',
        'qjs',
        ['--std', '--script', '/tools/exp77000a_dragon77000.js'],
        tests['dragon77000'],
        'https://rosettacode.org/wiki/Category:Dragon',
    )
    reg(
        'huwcode77000',
        'qjs',
        ['--std', '--script', '/tools/exp77000a_huwcode77000.js'],
        tests['huwcode77000'],
        'https://github.com/huwdp/huwinterpreter',
    )
    reg(
        'owenlang77000',
        'qjs',
        ['--std', '--script', '/tools/exp77000a_owenlang77000.js'],
        tests['owenlang77000'],
        'https://github.com/pawwkm/owen',
    )
