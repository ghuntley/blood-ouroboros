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


def _esc_lavina(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\':
            out.append('\\\\')
        elif c == '"':
            out.append('\\"')
        elif c == '$':
            out.append('\\$')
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


def emit_lavina(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n')
    body = raw[:-1]
    left, right = body.split(D)
    prog = f'void fn main():\n    print("{_esc_lavina(left)}{D}{_esc_lavina(right)}")\n'
    res = Source(prog)
    res.raw = raw
    res.k = 'lavina79028'
    return res


def _esc_lizzie(s):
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


def emit_lizzie(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    assert raw.endswith('\n')
    body = raw[:-1]
    left, right = body.split(D)
    prog = f"write('{_esc_lizzie(left)}{D}{_esc_lizzie(right)}')\n"
    res = Source(prog)
    res.raw = raw
    res.k = 'lizzie79028'
    return res


labels = {
    'lavina79028': [
        'lavina',
        'Indentation-based statically typed language (fn, enum, match, vector[T], map/filter lambdas, "${}" interpolation) / CPython WASI',
    ],
    'lizzie79028': [
        'lizzie',
        'Symbolic-delegate scripting language (variadic + - * / %, nested calls, single-quoted strings, write) / CPython WASI',
    ],
}

wrap = {
    'lavina79028': emit_lavina,
    'lizzie79028': emit_lizzie,
}

tests = {
    'lavina79028': [
        (
            'void fn main():\n    print("Hello, Lavina!")\n',
            'Hello, Lavina!\n',
        ),
        (
            'enum Shape:\n'
            '    Circle(float radius)\n'
            '    Rect(float w, float h)\n'
            '    string fn describe():\n'
            '        match this:\n'
            '            Circle(r):\n'
            '                return "circle r=${r}"\n'
            '            Rect(w, h):\n'
            '                return "rect ${w}x${h}"\n'
            '        return ""\n'
            'float fn area(ref Shape s):\n'
            '    match s:\n'
            '        Circle(r):\n'
            '            return 3.14159 * r * r\n'
            '        Rect(w, h):\n'
            '            return w * h\n'
            '    return 0.0\n'
            'void fn main():\n'
            '    auto shapes = [Shape::Circle(5.0), Shape::Rect(3.0, 4.0)]\n'
            '    for ref s in shapes:\n'
            '        print("${s.describe()}: area=${area(s)}")\n',
            'circle r=5.0: area=78.53975\nrect 3.0x4.0: area=12.0\n',
        ),
        (
            'import std::fs\n'
            'import std::base64\n'
            'void fn main():\n'
            '    fs::write("greeting.txt", "hello")\n'
            '    auto msg = fs::read("greeting.txt")\n'
            '    vector[int] nums = [1, 2, 3, 4, 5]\n'
            '    auto doubled = nums.map((int x) => x * 2)\n'
            '    auto evens = nums.filter((int x) => x % 2 == 0)\n'
            '    print("${base64::encode(msg)} ${doubled} ${evens}")\n',
            'aGVsbG8= [2, 4, 6, 8, 10] [2, 4]\n',
        ),
        (
            emit_lavina('a$b"c\\d\n__INSERT_TABLE__\ne\n').replace(D, 'Z'),
            'a$b"c\\d\nZ\ne\n',
        ),
    ],
    'lizzie79028': [
        (
            "write('Hello World!!')\n",
            'Hello World!!\n',
        ),
        (
            "write(+(57, *(10, 2)))\n"
            "write(-(100, 30, 3))\n"
            "write(%(18, 4))\n",
            '77\n67\n2\n',
        ),
        (
            "// Nested arithmetic and string concatenation\n"
            "write(+('div=', /(100, 4), ',mul=', *(5, 3, 2), ',sum=', +(5, 2, 50)))\n",
            'div=25,mul=30,sum=57\n',
        ),
        (
            emit_lizzie("a'b\\c\n__INSERT_TABLE__\nd\n").replace(D, 'Z'),
            "a'b\\c\nZ\nd\n",
        ),
    ],
}

bad = {
    'lavina79028': 'void fn not_main():\n    print("missing main")\n',
    'lizzie79028': "unknown_fn('oops')\n",
}


def register(reg):
    reg(
        'lavina79028',
        'python',
        ['-B', '/tools/exp79028a.py', 'lavina79028'],
        tests['lavina79028'],
        'https://github.com/Raumberg/lavina',
    )
    reg(
        'lizzie79028',
        'python',
        ['-B', '/tools/exp79028a.py', 'lizzie79028'],
        tests['lizzie79028'],
        'https://github.com/polterguy/lizzie',
    )
