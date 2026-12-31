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


def _escape_titania_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'module Relay;\n'
        'begin\n'
        f'  print("{_escape_titania_str(left)}", "{D}", "{_escape_titania_str(right)}")\n'
        'end\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'titania77023': ['Titania', 'Ginger Bill 2025 Oberon-07 teaching language (module, proc/var params, switch/while-elseif/for, sets, records, print/println) / QuickJS WASI'],
}

wrap = {'titania77023': emit}

tests = {
    'titania77023': [
        (
            'module Squares;\n'
            'var i, acc: int;\n'
            'proc add_sq(var sum: int; n: int);\n'
            'begin\n'
            '  sum := sum + n * n\n'
            'end;\n'
            'begin\n'
            '  acc := 0;\n'
            '  for i := 1 to 5 by 2 then\n'
            '    add_sq(acc, i)\n'
            '  end;\n'
            '  println("sum=", acc)\n'
            'end\n',
            'sum=35\n',
        ),
        (
            'module ControlFlow;\n'
            'var a, b: int;\n'
            'begin\n'
            '  a := 12; b := 18;\n'
            '  while a > b then\n'
            '    a := a - b\n'
            '  elseif b > a then\n'
            '    b := b - a\n'
            '  end;\n'
            '  switch a then\n'
            '    case 1 ..< 5: print("small:")\n'
            '    case 5 ..= 10: print("mid:")\n'
            '  end;\n'
            '  print(a, ":", odd(a))\n'
            'end\n',
            'mid:6:false',
        ),
        (
            'module SetsAndRecords;\n'
            'const base = 65;\n'
            'type Pair: record\n'
            '  tag: int;\n'
            '  flags: set;\n'
            'end;\n'
            'var p: Pair;\n'
            'begin\n'
            '  p.tag := base + 1;\n'
            '  p.flags := {1 ..< 4, 7};\n'
            '  incl(p.flags, 0);\n'
            '  excl(p.flags, 2);\n'
            '  if 3 in p.flags then\n'
            '    println(chr(p.tag), " ", ord("A"), " ", p.flags)\n'
            '  end\n'
            'end\n',
            'B 65 {0, 1, 3, 7}\n',
        ),
        (
            'module SemicolonAndBits\n'
            'var x: int\n'
            'begin\n'
            '  x := 1\n'
            '  repeat\n'
            '    x := lsl(x, 1)\n'
            '  until x >= 16\n'
            '  println(x xor 3, " ", abs(-7), " ", floor(3.9), " ", ceil(3.1))\n'
            'end\n',
            '19 7 3 4\n',
        ),
    ],
}

bad = {
    'titania77023': (
        'module Bad;\n'
        'var x: int;\n'
        'begin\n'
        '  x := 1;\n'
        '  if 1 < 2 < 3 then\n'
        '    print("nope")\n'
        '  end\n'
        'end\n'
    ),
}


def register(reg):
    reg(
        'titania77023',
        'qjs',
        ['--std', '--script', '/tools/exp77023a_titania77023.js'],
        tests['titania77023'],
        'github.com/gingerBill/titania',
    )
