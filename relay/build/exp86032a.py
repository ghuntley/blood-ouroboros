D = '__INSERT_TABLE__'


class Source(str):
    pass


def _make_source(raw, text, k):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert isinstance(text, str) and text.isascii() and text.count(D) == 1
    res = Source(text)
    res.raw = raw
    res.k = k
    return res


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


def _escape_py_single(s):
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
        tag = f'~T{i}~'
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "std.out.puts(('"
        + _escape_js_single(a)
        + tag
        + _escape_js_single(b)
        + "').split('"
        + tag
        + "').join('"
        + D
        + "'));\n"
    )
    assert '"' not in res and '\n' not in res[:-1] and res.count(D) == 1
    return res


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    res = (
        "print(('"
        + _escape_py_single(a)
        + tag
        + _escape_py_single(b)
        + "').replace('"
        + tag
        + "', '"
        + D
        + "'), end='')\n"
    )
    assert res.count(D) == 1
    return res


def emit_uglylang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('UglyLang wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '");\n'
    return _make_source(raw, prog, 'uglylang86032')


wrap = {
    'uglylang86032': emit_uglylang,
}


# Control 1: Recursive first-class functions (fastexp & factorial), if/elif/else, modulo, comments
_UGLY_REC = (
    '/* Recursion and conditionals */\n'
    '(int)(int, int) fastexp =\n'
    '(int)(int num, int pow) {\n'
    '    if pow == 1 {\n'
    '        return num;\n'
    '    }\n'
    '    elif pow % 2 == 0 {\n'
    '        return fastexp(num * num, pow / 2);\n'
    '    }\n'
    '    else {\n'
    '        return num * fastexp(num * num, (pow - 1) / 2);\n'
    '    }\n'
    '};\n'
    '(int)(int) factorial =\n'
    '(int)(int num) {\n'
    '    if num == 1 {\n'
    '        return num;\n'
    '    }\n'
    '    return num * factorial(num - 1);\n'
    '};\n'
    'print((fastexp(2, 10) + factorial(6)).str);\n'
)

# Control 2: compound_type, unpack, while loop, overloaded logical/bitwise ops
_UGLY_COMPOUND = (
    'compound_type LinkedList #Link (value:string, next:LinkedList),\n'
    '                         #Terminator;\n'
    'LinkedList myList = #Link(value:"first", next:#Link("second", #Terminator));\n'
    'LinkedList current = myList;\n'
    'int loop = 1;\n'
    'while loop == 1 {\n'
    '    unpack current as #Link n {\n'
    '        print(n.value);\n'
    '        current = n.next;\n'
    '    }\n'
    '    unpack current as #Terminator {\n'
    '        loop = 0;\n'
    '    }\n'
    '}\n'
    'int bw = (12 and 10) + (5 or 3) + (6 xor 3);\n'
    'boolean lg = (true and false) or (not false xor false);\n'
    'print(bw.str + ":" + lg.str);\n'
)

# Control 3: type aliases, prototype objects with closures over fields, structural subtyping, arrays
_UGLY_OBJ = (
    'type Greeter (name: string,\n'
    '              setName: (void)(string),\n'
    '              setAge: (void)(int),\n'
    '              greet: (void)());\n'
    '(Greeter)(string, int) createGreeter =\n'
    '(Greeter)(string name, int age) {\n'
    '    return (\n'
    '        name: name,\n'
    '        age: age,\n'
    '        extra: 99,\n'
    '        setName: (void)(string v) {\n'
    '            name = v;\n'
    '        },\n'
    '        setAge: (void)(int v) {\n'
    '            age = v;\n'
    '        },\n'
    '        greet: (void)() {\n'
    '            print("Hello " + name + "! You are " + age.str + " this year.");\n'
    '        }\n'
    '    );\n'
    '};\n'
    'Greeter emil = createGreeter("Emil", 26);\n'
    'emil.name = "Emil Hernvall";\n'
    'emil.setAge(27);\n'
    'emil.greet();\n'
    'int[] arr = [2, 3, 5, 7, 11];\n'
    'arr[0] = 7;\n'
    'int foo = arr[0] + arr[4];\n'
    'print(foo.str);\n'
)

# Control 4: Wrapper round-trip with quotes, backslashes, tabs, newlines
_UGLY_WRAP = emit_uglylang('q="x"\\y\tz\n__INSERT_TABLE__\nend\n').replace(D, 'OK')

SPECS = {
    'uglylang86032': (
        'UglyLang',
        'Statically-typed prototype-object & algebraic-union language / CPython WASI',
        'https://github.com/EmilHernvall/UglyLang',
        [
            (_UGLY_REC, '1744\n'),
            (_UGLY_COMPOUND, 'first\nsecond\n20:true\n'),
            (_UGLY_OBJ, 'Hello Emil Hernvall! You are 27 this year.\n18\n'),
            (_UGLY_WRAP, 'q="x"\\y\tz\nOK\nend\n'),
        ],
        [
            'int x = "not_an_int";\n',
            'print(unknownVar);\n',
            'int x = 1 / 0;\n',
            '/* unclosed comment\nprint("hi");\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp86032a.py', k], tests, ref)
