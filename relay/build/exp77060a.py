"""Builder module for Wave 770 Lane 60 (exp77060): silk."""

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


def _escape_silk_str(s):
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


def emit_silk(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    left, right = raw.split(D)
    prog = (
        'extern func printf(fmt *i8, s *i8) void;\n'
        'func main() i32 {\n'
        '  printf("%s", "' + _escape_silk_str(left) + D + _escape_silk_str(right) + '");\n'
        '  return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'silk77060': [
        'silk',
        'Ajay Tatachar Silk statically typed systems language (func, extern, val/var, mut*, struct/packed, :[$t] generics) / QuickJS WASI',
    ],
}

wrap = {'silk77060': emit_silk}

tests = {
    'silk77060': [
        (
            'extern func printf(s *i8) void;\n'
            '\n'
            'func main() i32 {\n'
            '  printf("hello, world\\n");\n'
            '  return 0;\n'
            '}\n',
            'hello, world\n',
        ),
        (
            'extern func printf(fmt *i8, n i32, c i8) void;\n'
            '\n'
            'func add:[$t] (a $t, b $t) $t {\n'
            '  return a + b;\n'
            '}\n'
            '\n'
            'func main() i32 {\n'
            '  val a = add:[i32](10, 32);\n'
            "  val b = add:[i8]('A', '\\x01');\n"
            '  printf("%d,%c\\n", a, b);\n'
            '  return 0;\n'
            '}\n',
            '42,B\n',
        ),
        (
            'extern func printf(fmt *i8, x i32, y i32) void;\n'
            '\n'
            'type my_type = struct(a i32, b i32);\n'
            '\n'
            'func main() i32 {\n'
            '  var bar = my_type(4, 5);\n'
            '  val bar_addr mut*my_type = &bar;\n'
            '  @bar_addr.b = 7;\n'
            '  var x = bar.a;\n'
            '  var y = bar.b;\n'
            '  (x, y) = (y, x);\n'
            '  printf("%d:%d", x, y);\n'
            '  return 0;\n'
            '}\n',
            '7:4',
        ),
        (
            'extern func printf(fmt *i8, s i32) void;\n'
            '\n'
            'func sum_arr(p *i32, n i32) i32 {\n'
            '  var i = 0;\n'
            '  var total = 0;\n'
            '  while i < n {\n'
            '    total = total + @(p + i);\n'
            '    i = i + 1;\n'
            '  }\n'
            '  return total;\n'
            '}\n'
            '\n'
            'func main() i32 {\n'
            '  val a = { 3, 5, 8, 13 };\n'
            '  printf("sum=%d", sum_arr(&a[0], 4));\n'
            '  return 0;\n'
            '}\n',
            'sum=29',
        ),
    ],
}

bad = {
    'silk77060': (
        'extern func printf(s *i8) void;\n'
        '\n'
        'func f(p *i32) void {\n'
        '  @p = 12;\n'
        '}\n'
        '\n'
        'func main() i32 {\n'
        '  var a = 1;\n'
        '  f(&a);\n'
        '  return 0;\n'
        '}\n'
    ),
}


def register(reg):
    reg(
        'silk77060',
        'qjs',
        ['--std', '--script', '/tools/exp77060a_silk77060.js'],
        tests['silk77060'],
        'https://github.com/AjayMT/silk',
    )
