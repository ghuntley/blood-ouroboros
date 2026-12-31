"""Builder module for Wave 770 Lane 59: cytosol (cytosol77059)."""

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


def _escape_cytosol_str(s):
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
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'record Start\n'
        'record StartInhibitor\n'
        'extern print_string(s: string)\n'
        'gene [Start, 0 StartInhibitor] {\n'
        f'  call print_string(s: "{_escape_cytosol_str(left)}{D}{_escape_cytosol_str(right)}")\n'
        '  express StartInhibitor\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cytosol77059': [
        'cytosol',
        'tiatomee cytosol cellular-process multiset language (record, gene, rule, express, call, extern) / QuickJS WASI',
    ],
}

wrap = {'cytosol77059': emit}

tests = {
    'cytosol77059': [
        # 1. Official README Hello World
        (
            'extern print_line(s: string)\n'
            'gene [Start, 0 StartInhibitor] {\n'
            '  call print_line(s: "hello world")\n'
            '  express StartInhibitor\n'
            '}\n'
            'record Start\n'
            'record StartInhibitor\n',
            'hello world\n',
        ),
        # 2. Chemical rule reaction chain (4 Hydrogen + 2 Oxygen -> 2 Water -> Steam)
        (
            'record Start\n'
            'record Hydrogen\n'
            'record Oxygen\n'
            'record Water\n'
            'record Steam\n'
            'record Seeded\n'
            'record Done\n'
            'extern print_string(s: string)\n'
            'gene [Start, 0 Seeded] {\n'
            '  express 4 Hydrogen\n'
            '  express 2 Oxygen\n'
            '  express Seeded\n'
            '}\n'
            'rule [4 Hydrogen, 2 Oxygen] -> 2 Water\n'
            'rule [2 Water] -> Steam\n'
            'gene [Steam, 0 Done] {\n'
            '  call print_string(s: "reaction-ok")\n'
            '  express Done\n'
            '}\n',
            'reaction-ok',
        ),
        # 3. Record fields & variable binding (p: PersonInfo, p.name, p.age)
        (
            'record Start\n'
            'record Seeded\n'
            'record Done\n'
            'record PersonInfo(name: string, age: int)\n'
            'extern print_string(s: string)\n'
            'extern print_int(i: int)\n'
            'gene [Start, 0 Seeded] {\n'
            '  express PersonInfo(name: "Ada", age: 36)\n'
            '  express Seeded\n'
            '}\n'
            'gene [p: PersonInfo, 0 Done] {\n'
            '  call print_string(s: p.name)\n'
            '  call print_string(s: ":")\n'
            '  call print_int(i: p.age)\n'
            '  express Done\n'
            '}\n',
            'Ada:36',
        ),
        # 4. Multi-step inhibitory cascade with rules consuming intermediates
        (
            'record Start\n'
            'record Step1\n'
            'record Step2\n'
            'record Done\n'
            'extern print_line(s: string)\n'
            'gene [Start, 0 Step1, 0 Step2, 0 Done] {\n'
            '  express 2 Step1\n'
            '}\n'
            'rule [Step1] -> Step2\n'
            'gene [2 Step2, 0 Done] {\n'
            '  call print_line(s: "cascade")\n'
            '  express Done\n'
            '}\n',
            'cascade\n',
        ),
    ],
}

bad = {
    'cytosol77059': 'record Start\ngene [Start] {\n  call undeclared_fn(s: "nope")\n}\n',
}


def register(reg):
    reg(
        'cytosol77059',
        'qjs',
        ['--std', '--script', '/tools/exp77059c_cytosol77059.js'],
        tests['cytosol77059'],
        'https://pldb.io/concepts/cytosol.html',
    )
