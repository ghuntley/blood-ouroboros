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


def _escape_ice_str(s):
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


def emit(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    steps = []
    if left:
        steps.append('[] <- print("' + _escape_ice_str(left) + '")')
    steps.append('[] <- print("' + D + '")')
    if right:
        steps.append('[] <- print("' + _escape_ice_str(right) + '")')
    steps.append('[v] <- abort()')
    body = '  = ' + steps[0] + ''.join('\n  ; ' + s for s in steps[1:])
    prog = (
        'main() : #\n'
        + body + '\n'
        '  ; \\case v {}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'ice100079041': ['ice1000', 'Polarization-based functional language with ADTs, continuations (#, \\continue), pattern matching (\\case), and effects (<-) / QuickJS WASI'],
}

wrap = {'ice100079041': emit}

tests = {
    'ice100079041': [
        (
            '-- Datatypes and multi-scrutinee case\n'
            '\\data Bool { True() | False() }\n'
            '\\data List { Nil() | Cons(head : Int, tail : List) }\n\n'
            'andb(a : Bool, b : Bool) : Bool\n'
            '  = \\case a, b {\n'
            '    True(), True() => True()\n'
            '    _, _ => False()\n'
            '  }\n\n'
            'append(a : List, b : List) : List\n'
            '  = \\case a {\n'
            '    Nil() => b\n'
            '    Cons(x, xs) => Cons(x, append(xs, b))\n'
            '  }\n\n'
            'exit() : #\n'
            '  = [v] <- abort() ; \\case v {}\n\n'
            'main() : #\n'
            '  = [] <- print(show(andb(True(), False())))\n'
            '  ; [] <- print(" | ")\n'
            '  ; [] <- print(show(append(Cons(1, Nil()), Cons(2, Nil()))))\n'
            '  ; exit()\n',
            'False | Cons(1, Cons(2, Nil))',
        ),
        (
            '-- Continuations and effect chaining\n'
            'add_with_cont(x : Int, y : Int, c :~ Int) : #\n'
            '  = c # add(x, y)\n\n'
            'exit() : #\n'
            '  = [v] <- abort() ; \\case v {}\n\n'
            'main() : #\n'
            '  = add_with_cont(2, 3, \\continue {\n'
            '    5 => [] <- print(concat("five:", "ok")) ; exit()\n'
            '    _ => [] <- print("other") ; exit()\n'
            '  })\n',
            'five:ok',
        ),
        (
            '-- Polymorphism and float arithmetic\n'
            'k(x : a, y : b) : a = x\n\n'
            'radius(a : Float, b : Float) : Float\n'
            '  = sqrt(addf(mulf(a, a), mulf(b, b)))\n\n'
            'exit() : #\n'
            '  = [v] <- abort() ; \\case v {}\n\n'
            'main() : #\n'
            '  = [] <- print(k("kept", 99))\n'
            '  ; [] <- print(" r=")\n'
            '  ; [] <- print(show(radius(3, 4)))\n'
            '  ; exit()\n',
            'kept r=5',
        ),
    ],
}

bad = {
    'ice100079041': (
        'main() : #\n'
        '  = [] <- nonexistent_effect("bad")\n'
        '  ; [v] <- abort() ; \\case v {}\n'
    ),
}


def register(reg):
    reg(
        'ice100079041',
        'qjs',
        ['--std', '--script', '/tools/exp79041b_ice100079041.js'],
        tests['ice100079041'],
        'https://github.com/Trebor-Huang/ice1000',
    )
