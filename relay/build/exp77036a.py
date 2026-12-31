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


def _escape_cb_double(s):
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
        elif c == '\a':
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
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit(raw):
    assert isinstance(raw, str) and raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        'fn main() -> i64:\n'
        '    print("' + _escape_cb_double(left) + '" + "' + D + '" + "' + _escape_cb_double(right) + '", end="")\n'
        '    return 0\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'cobrust77036': [
        'Cobrust',
        'Statically typed Python-inspired language in Rust (fn, let, class/where, f-strings, no implicit truthiness) / CPython WASI',
    ],
}

wrap = {'cobrust77036': emit}

tests = {
    'cobrust77036': [
        (
            'print("Hello World")\n',
            'Hello World\n',
        ),
        (
            'fn fib(n: i64) -> i64:\n'
            '    if n < 2:\n'
            '        return n\n'
            '    return fib(n - 1) + fib(n - 2)\n\n'
            'fn main() -> i64:\n'
            '    print(f"fib(10) = {fib(10)}")\n'
            '    return 0\n',
            'fib(10) = 55\n',
        ),
        (
            'class User:\n'
            '    name: str where 1 <= len(self) and len(self) <= 50\n'
            '    age: i64 where 0 <= self and self <= 150\n\n'
            'fn classify(u: User) -> str:\n'
            '    let a: i64 = u.age\n'
            '    if a >= 18:\n'
            '        return f"{u.name}:adult"\n'
            '    elif a >= 13:\n'
            '        return f"{u.name}:teen"\n'
            '    else:\n'
            '        return f"{u.name}:child"\n\n'
            'fn main() -> i64:\n'
            '    let u: User = User(name="Ada", age=20)\n'
            '    print(classify(&u))\n'
            '    return 0\n',
            'Ada:adult\n',
        ),
        (
            'fn main() -> i64:\n'
            '    let items: list[str] = "a,b,c".split(",")\n'
            '    let counts: dict[str, i64] = {"k": 7}\n'
            '    let i: i64 = 0\n'
            '    for x in items:\n'
            '        if x == "b":\n'
            '            continue\n'
            '        i = i + 1\n'
            '    let j: i64 = 0\n'
            '    while j < 10:\n'
            '        if j == 3:\n'
            '            break\n'
            '        j = j + 1\n'
            '    let total: f64 = float(i + j) + 0.5\n'
            '    let k: i64 = counts["k"]\n'
            '    print(f"{total:.2f}:{k}:" + "-".join(items))\n'
            '    return 0\n',
            '5.50:7:a-b-c\n',
        ),
    ],
}

bad = {
    'cobrust77036': (
        'fn main() -> i64:\n'
        '    if 1:\n'
        '        print("implicit truthiness forbidden")\n'
        '    return 0\n'
    ),
}


def register(reg):
    reg(
        'cobrust77036',
        'python',
        ['-B', '/tools/exp77036a.py', 'cobrust77036'],
        tests['cobrust77036'],
        'github.com/cobrust-lang/cobrust',
    )
