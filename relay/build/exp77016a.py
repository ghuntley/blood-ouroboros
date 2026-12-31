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


def emit_solid(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    parts = []
    if left:
        parts.append('print("' + _escape_c_double(left) + '");\n')
    parts.append('print("' + D + '");\n')
    if right:
        parts.append('print("' + _escape_c_double(right) + '");\n')
    res = Source(''.join(parts))
    res.raw = raw
    return res


def emit_hivemind(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    lines = ['module Relay:\n']
    if left:
        lines.append('    write("' + _escape_c_double(left) + '")\n')
    lines.append('    write("' + D + '")\n')
    if right:
        lines.append('    write("' + _escape_c_double(right) + '")\n')
    res = Source(''.join(lines))
    res.raw = raw
    return res


def emit_tawa(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'funk Haupt(): Zeichenkette\n'
        '    "' + _escape_c_double(left) + D + _escape_c_double(right) + '"\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'solid77016': ['solid', 'Samuel Breese minimalist scripting language (do/end, fn, $, ns, cons lists) / QuickJS WASI'],
    'hivemind77016': ['hivemind', 'Alexander Ivanov multi-syntax AST language (Pythonic & Lisp-like module/class/method) / QuickJS WASI'],
    'tawa77016': ['Tawa', 'Jan Blackquill functional language (funk, passt..zu..beende, tagged unions) / QuickJS WASI'],
}

wrap = {
    'solid77016': emit_solid,
    'hivemind77016': emit_hivemind,
    'tawa77016': emit_tawa,
}

tests = {
    'solid77016': [
        (
            'c = 0;\nwhile c < 3 do\n    print(c);\n    c = c + 1;\nend;\nif 1 == 1 print("ok");\n',
            '012ok',
        ),
        (
            'Math = ns do\n    ^ = fn a, b do\n        if b == 0 return 1;\n        a * $(a, b - 1);\n    end;\nend;\nM2 = clone(Math);\n^ = M2.^;\nprint(10 ^ 2);\n',
            '100',
        ),
        (
            'x = [2, 3, 4];\ny = 1 : x;\nt = fn ~ +(y !! 0, y !! 2);\nprint(t());\n',
            '4',
        ),
    ],
    'hivemind77016': [
        (
            'module Demo:\n    class Box:\n        method init(v):\n            self.val = v\n        method get():\n            return self.val\n    b = Box(42)\n    print(b.get())\n',
            '42\n',
        ),
        (
            'module Fib:\n    method calc(n):\n        if n < 2:\n            return n\n        else:\n            return calc(n - 1) + calc(n - 2)\n    xs = [calc(5), calc(6)]\n    write(xs[0] + xs[1])\n',
            '13',
        ),
        (
            '(module LispDemo\n    (define nums _(10 20 30))\n    (define ok (if (== (+ 2 3) 5) "yes" "no"))\n    (! write ok)\n    (! write (! len nums)))\n',
            'yes3',
        ),
    ],
    'tawa77016': [
        (
            'funk Haupt(): Zeichenkette\n    "Hallo welt!"\n',
            'Hallo welt!',
        ),
        (
            'funk Oder[A](wert: Vielleicht[A], defaultWert: A): A\n    passt wert zu\n        #Nur(a) =>\n            a.\n        #Nichts =>\n            defaultWert.\n    beende\n\nfunk Haupt(): Zeichenkette\n    Oder(#Nur("alpha"), "fallback")\n',
            'alpha',
        ),
        (
            'funk Oder[A](wert: Vielleicht[A], defaultWert: A): A\n    passt wert zu\n        #Nur(a) =>\n            a.\n        #Nichts =>\n            defaultWert.\n    beende\n\nfunk Auspacken(x: Vielleicht[Zeichenkette]): Zeichenkette\n    passt x zu\n        #Nur(v) =>\n            Oder(#Nichts, v).\n        #Nichts =>\n            "leer".\n    beende\n\nfunk Haupt(): Zeichenkette\n    Auspacken(#Nur("beta"))\n',
            'beta',
        ),
    ],
}

bad = {
    'solid77016': 'x = 1;\nif x == 1 do\n    print(missing_var);\n',
    'hivemind77016': 'module Broken:\n    if 1 == 1:\n      x = 1\n   y = 2\n',
    'tawa77016': 'funk Haupt(): Zeichenkette\n    passt #Nur("x") zu\n        #Nur(a) =>\n            a.\n',
}


def register(reg):
    reg(
        'solid77016',
        'qjs',
        ['--std', '--script', '/tools/exp77016a_solid77016.js'],
        tests['solid77016'],
        'github.com/chameco/Solid',
    )
    reg(
        'hivemind77016',
        'qjs',
        ['--std', '--script', '/tools/exp77016a_hivemind77016.js'],
        tests['hivemind77016'],
        'github.com/alehander42/hivemind',
    )
    reg(
        'tawa77016',
        'qjs',
        ['--std', '--script', '/tools/exp77016a_tawa77016.js'],
        tests['tawa77016'],
        'github.com/tawasprache/kompilierer',
    )
