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


def emit_to(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('To wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = "print '" + _escape_py_single(left) + D + _escape_py_single(right) + "'\n"
    return _make_source(raw, prog, 'to87027')


def emit_ahrilang(raw):
    assert isinstance(raw, str) and raw.isascii() and raw.count(D) == 1
    if not raw.endswith('\n'):
        raise ValueError('ahrilang-rust wrapper requires trailing LF')
    left, right = raw[:-1].split(D)
    prog = 'print("' + _escape_c_double(left) + D + _escape_c_double(right) + '")\n'
    return _make_source(raw, prog, 'ahrilang87027')


wrap = {
    'to87027': emit_to,
    'ahrilang87027': emit_ahrilang,
}


# --- To positive controls ---
_TO_OOP = (
    '~ Classes, inheritance, shapes, operator overloading\n'
    'shape Measurable:\n'
    '  to area() -> number\n'
    '\n'
    'build Vector:\n'
    '  to init(x, y):\n'
    '    my.x = x\n'
    '    my.y = y\n'
    '  to plus(other):\n'
    '    return Vector(my.x + other.x, my.y + other.y)\n'
    '  to equals(other):\n'
    '    return my.x == other.x and my.y == other.y\n'
    '\n'
    'build Rect fits Measurable:\n'
    '  to init(w, h):\n'
    '    my.w = w\n'
    '    my.h = h\n'
    '  to area() -> number:\n'
    '    return my.w * my.h\n'
    '\n'
    'v1 = Vector(1, 2)\n'
    'v2 = Vector(3, 4)\n'
    'v3 = v1 + v2\n'
    'r = Rect(3, 5)\n'
    'assert v3 == Vector(4, 6)\n'
    'print "v=({v3.x},{v3.y}) area={r.area()}"\n'
)

_TO_MATCH = (
    "~' Sum types, given pattern matching, destructuring, optional chaining '~\n"
    'build Result as options:\n'
    '  Ok(value)\n'
    '  Err(message)\n'
    '\n'
    'to divide(a, b):\n'
    '  if b == 0:\n'
    '    return Result.Err("div0")\n'
    '  return Result.Ok(a / b)\n'
    '\n'
    'given divide(10, 2):\n'
    '  if Ok(v):\n'
    '    print "Got {v}"\n'
    '  if Err(msg):\n'
    '    print "Failed: {msg}"\n'
    '\n'
    'given divide(10, 0):\n'
    '  if Ok(v):\n'
    '    print "Got {v}"\n'
    '  if Err(msg):\n'
    '    print "Failed: {msg}"\n'
    '\n'
    '[first, ...rest] = [10, 20, 30, 40]\n'
    'user = {name = "Theo", address = none}\n'
    'print "{first}:{len(rest)}:{user?.address?.city}"\n'
)

_TO_PIPES_GEN = (
    '~ Lambdas, pipes, generators, decorators\n'
    'to cached(fn):\n'
    '  store = {}\n'
    '  to wrapped(x):\n'
    '    key = str(x)\n'
    '    if store.has(key): return store[key]\n'
    '    val = fn(x)\n'
    '    store[key] = val\n'
    '    return val\n'
    '  return wrapped\n'
    '\n'
    '@cached\n'
    'to fib(n):\n'
    '  if n <= 1: return n\n'
    '  return fib(n - 1) + fib(n - 2)\n'
    '\n'
    'to counter(start, stop):\n'
    '  i = start\n'
    '  while i < stop:\n'
    '    yield i\n'
    '    i = i + 1\n'
    '\n'
    'acc = 0\n'
    'through counter(1, 5) as n:\n'
    '  acc = acc + n\n'
    '\n'
    'piped = [1, 2, 3, 4, 5]\n'
    '  then filter((x): x > 2)\n'
    '  then map((x): x * x)\n'
    '  then sum\n'
    '\n'
    'print "fib={fib(8)} acc={acc} piped={piped}"\n'
)

_TO_WRAP = emit_to('q="x"\'y\\z\n__INSERT_TABLE__\nend\n').replace(D, 'OK')

# --- ahrilang-rust positive controls ---
_AHRI_FN_ASYNC = (
    '// Functions, async/coroutine, lists, and expression-keyed dicts\n'
    'fn add(a, b) {\n'
    '    return a + b\n'
    '}\n'
    'async fn asyncAdd(a, b) {\n'
    '    return a + b\n'
    '}\n'
    'c = true\n'
    'd = [1, 2, c]\n'
    'e = {"a": 10, c: d}\n'
    'task = asyncAdd(e["a"], add(3, 4))\n'
    'res = coroutine(task)\n'
    'print(res, len(e[true]))\n'
)

_AHRI_MATCH_IF = (
    '/* match arms and if / else if / else */\n'
    'fn classify(x) {\n'
    '    if x > 0 {\n'
    '        return "pos"\n'
    '    } else if x < 0 {\n'
    '        return "neg"\n'
    '    } else {\n'
    '        return "zero"\n'
    '    }\n'
    '}\n'
    'a = 2\n'
    'match a {\n'
    '    1 => print("first")\n'
    '    2 => print("second")\n'
    '    _ => print("other")\n'
    '}\n'
    'print(classify(-5), classify(0), classify(9))\n'
)

_AHRI_LOOPS = (
    'a = 0\n'
    'sum = 0\n'
    'loop {\n'
    '    a = a + 1\n'
    '    if a == 3 {\n'
    '        continue\n'
    '    }\n'
    '    if a > 5 {\n'
    '        break\n'
    '    }\n'
    '    sum = sum + a\n'
    '}\n'
    'w = 1\n'
    'while w < 4 {\n'
    '    sum = sum + w\n'
    '    w = w + 1\n'
    '}\n'
    'print(sum)\n'
)

_AHRI_WRAP = emit_ahrilang('q="x"\'y\\z\n__INSERT_TABLE__\nend\n').replace(D, 'OK')


SPECS = {
    'to87027': (
        'to',
        'English-like dynamic language with classes/shapes, sum types, given pattern matching, pipes, generators, decorators, and print / CPython WASI',
        'https://github.com/theomirzakhanian/to',
        [
            (_TO_OOP, 'v=(4,6) area=15\n'),
            (_TO_MATCH, 'Got 5.0\nFailed: div0\n10:3:none\n'),
            (_TO_PIPES_GEN, 'fib=21 acc=10 piped=50\n'),
            (_TO_WRAP, 'q="x"\'y\\z\nOK\nend\n'),
        ],
        [
            'const PI = 3.14\nPI = 3.0\n',
            'assert 1 == 2\n',
            'print unknown_var\n',
        ],
    ),
    'ahrilang87027': (
        'ahrilang-rust',
        'Ahrilang (Alang) dynamic language with fn/async fn/coroutine, match arms, if/else if/else, loop/while, lists, expression-keyed dicts / CPython WASI',
        'https://github.com/ahriroot/ahrilang-rust',
        [
            (_AHRI_FN_ASYNC, '17 3\n'),
            (_AHRI_MATCH_IF, 'second\nneg zero pos\n'),
            (_AHRI_LOOPS, '18\n'),
            (_AHRI_WRAP, 'q="x"\'y\\z\nOK\nend\n'),
        ],
        [
            'print(unknown_name)\n',
            'x = 1 / 0\n',
            'coroutine(42)\n',
        ],
    ),
}

labels = {k: [name, desc] for k, (name, desc, _, _, _) in SPECS.items()}
bad = {k: neg for k, (_, _, _, _, neg) in SPECS.items()}


def register(reg):
    for k, (_, _, ref, tests, _) in SPECS.items():
        reg(k, 'python', ['-B', '/tools/exp87027a.py', k], tests, ref)
